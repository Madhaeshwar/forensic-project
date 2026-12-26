"""
ForenShield - Pre-Upload Detection of AI-Manipulated and Manually Morphed Images
Main Flask Application Entry Point

This application serves as the central hub for the ForenShield system,
coordinating between frontend, backend analysis, and database operations.
"""

import os
import sys
import logging
import json
import uuid
import re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_pymongo import PyMongo
from werkzeug.utils import secure_filename
import bcrypt

# Import configuration
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import CONFIG

# Get project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Initialize Flask App
app = Flask(
    __name__,
    root_path=project_root,
    template_folder='frontend',
    static_folder='frontend',
    static_url_path=''
)

# Load configuration
app.config.from_object(CONFIG)

# Initialize MongoDB
mongo = PyMongo(app)

# Initialize CORS
CORS(app, resources={
    r"/api/*": {
        "origins": CONFIG.CORS_ALLOWED_ORIGINS,
        "methods": ["GET", "POST", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Setup logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(CONFIG.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create uploads directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.dirname(CONFIG.LOG_FILE), exist_ok=True)

LOCAL_STORE_PATH = os.path.join(project_root, 'database', 'analysis_store.json')
LOCAL_USERS_PATH = os.path.join(project_root, 'database', 'users_store.json')
REVIEW_SET_ROOT = os.path.join(project_root, 'ai_model', 'review_set')

logger.info("=" * 60)
logger.info("ForenShield Application Starting...")
logger.info("=" * 60)

# ============================================================================
# ROUTES - FRONTEND PAGES
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    logger.info("Home page accessed")
    return send_from_directory('frontend', 'index.html')

@app.route('/upload')
def upload_page():
    """Upload page"""
    logger.info("Upload page accessed")
    return send_from_directory('frontend', 'upload.html')

@app.route('/result')
def result_page():
    """Result page"""
    logger.info("Result page accessed")
    return send_from_directory('frontend', 'result.html')

@app.route('/admin-login')
def admin_login_page():
    """Admin login page"""
    logger.info("Admin login page accessed")
    return send_from_directory('frontend', 'admin_login.html')

@app.route('/admin-dashboard')
def admin_dashboard_page():
    """Admin dashboard page"""
    logger.info("Admin dashboard page accessed")
    return send_from_directory('frontend', 'admin_dashboard.html')

# ============================================================================
# STATIC FILES
# ============================================================================

@app.route('/css/<path:filename>')
def serve_css(filename):
    """Serve CSS files"""
    return send_from_directory('frontend/css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    """Serve JavaScript files"""
    return send_from_directory('frontend/js', filename)

@app.route('/uploads/<path:filename>')
def serve_uploads(filename):
    """Serve uploaded images"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ============================================================================
# API ENDPOINTS - USER AUTHENTICATION
# ============================================================================

@app.route('/api/auth/signup', methods=['POST'])
def user_signup():
    """Create a normal social-media user account."""
    try:
        data = request.get_json() or {}
        username = normalize_username(data.get('username', ''))
        email = normalize_email(data.get('email', ''))
        display_name = str(data.get('displayName', '')).strip()
        password = str(data.get('password', ''))

        if not username:
            return jsonify({'success': False, 'error': 'Username is required'}), 400
        if len(username) < 3:
            return jsonify({'success': False, 'error': 'Username must be at least 3 characters'}), 400
        if not email:
            return jsonify({'success': False, 'error': 'Valid email address is required'}), 400
        if not display_name:
            return jsonify({'success': False, 'error': 'Display name is required'}), 400
        password_error = validate_strong_password(password)
        if password_error:
            return jsonify({'success': False, 'error': password_error}), 400
        if find_user(username):
            return jsonify({'success': False, 'error': 'Username already exists'}), 409
        if find_user_by_email(email):
            return jsonify({'success': False, 'error': 'Email already exists'}), 409
        if find_user_by_display_name(display_name):
            return jsonify({'success': False, 'error': 'Display name already exists'}), 409

        # 10 rounds balances password security with responsive signup.
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=10)).decode('utf-8')
        user = {
            '_id': str(uuid.uuid4()),
            'username': username,
            'email': email,
            'displayName': display_name[:40],
            'displayNameLower': display_name[:40].strip().lower(),
            'password_hash': password_hash,
            'token': '',
            'created_at': datetime.now().isoformat(),
            'last_login': ''
        }
        save_user(user)

        return jsonify({
            'success': True,
            'message': 'Account created. Please sign in.',
            'user': public_user(user)
        }), 201
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/auth/login', methods=['POST'])
def user_login():
    """Authenticate a normal user and return an access token."""
    try:
        data = request.get_json() or {}
        identifier = str(data.get('username', '')).strip()
        password = str(data.get('password', ''))
        user = find_user_by_email(normalize_email(identifier)) if '@' in identifier else find_user(identifier)

        if not user or not bcrypt.checkpw(password.encode('utf-8'), user.get('password_hash', '').encode('utf-8')):
            return jsonify({'success': False, 'error': 'Invalid username or password'}), 401

        user['token'] = uuid.uuid4().hex + uuid.uuid4().hex
        user['last_login'] = datetime.now().isoformat()
        update_user(user)

        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': user['token'],
            'user': public_user(user)
        }), 200
    except Exception as e:
        logger.error(f"User login error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/auth/me', methods=['GET'])
def current_user():
    """Return the logged-in user for a stored token."""
    user = get_authenticated_user()
    if not user:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    return jsonify({'success': True, 'user': public_user(user)}), 200


@app.route('/api/auth/logout', methods=['POST'])
def user_logout():
    """Invalidate the current user's token."""
    user = get_authenticated_user()
    if user:
        user['token'] = ''
        update_user(user)
    return jsonify({'success': True, 'message': 'Logged out'}), 200

# ============================================================================
# API ENDPOINTS - IMAGE ANALYSIS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        mongo_status = 'connected'
        try:
            mongo.db.command('ping')
        except Exception:
            mongo_status = 'offline_using_local_json'
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'services': {
                'flask': 'running',
                'mongodb': mongo_status,
                'model': 'ready'
            }
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_image():
    """
    Upload and analyze image
    
    Parameters:
    - file: Image file to upload
    
    Returns:
    - analysis_id: Unique ID for this analysis
    - status: Upload status
    """
    try:
        logger.info("Image upload request received")
        auth_user = get_authenticated_user()
        if not auth_user:
            return jsonify({
                'success': False,
                'error': 'Please sign in before uploading'
            }), 401
        
        # Check if file is present
        if 'file' not in request.files:
            logger.warning("No file provided in upload request")
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            logger.warning("Empty filename in upload")
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Validate file extension
        if not allowed_file(file.filename):
            logger.warning(f"Invalid file extension: {file.filename}")
            return jsonify({
                'success': False,
                'error': 'Invalid file type. Allowed: jpg, jpeg, png, gif, bmp, tiff'
            }), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        
        # Save file
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        from backend.utils import validate_image_file
        if not validate_image_file(filepath):
            os.remove(filepath)
            return jsonify({
                'success': False,
                'error': 'Uploaded file is not a valid image'
            }), 400
        
        logger.info(f"File saved: {filename}")
        
        # Store extra fields passed from frontend
        username = auth_user['username']
        caption = request.form.get('caption', '')

        return jsonify({
            'success': True,
            'filename': filename,
            'filepath': filepath,
            'username': username,
            'caption': caption,
            'message': 'File uploaded successfully'
        }), 200
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """
    Analyze uploaded image for manipulations
    
    Parameters:
    - filename: Name of uploaded image file
    
    Returns:
    - classification: Real | AI Manipulated | Manually Morphed
    - confidence: Confidence score (0-100)
    - risk_level: Low | High
    - details: Analysis details
    """
    try:
        logger.info("Image analysis request received")
        auth_user = get_authenticated_user()
        if not auth_user:
            return jsonify({
                'success': False,
                'error': 'Please sign in before posting'
            }), 401
        
        data = request.get_json()
        filename = data.get('filename')
        
        if not filename:
            return jsonify({
                'success': False,
                'error': 'Filename required'
            }), 400
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            return jsonify({
                'success': False,
                'error': 'File not found'
            }), 404
        
        review_match = find_review_example_match(filepath)
        if review_match:
            logger.info(
                f"Review-set match found for {filename}: {review_match['file_name']} "
                f"(distance={review_match['distance']})"
            )

        # Import analysis functions
        from backend.forensics import analyze_image_forensics
        from backend.metadata_analyzer import extract_metadata
        from backend.utils import predict_with_model

        # Run independent analysis modules together. This keeps the same
        # evidence but avoids waiting for metadata, forensics, and CNN
        # prediction one after another.
        logger.info(f"Starting parallel image analysis for {filename}")
        with ThreadPoolExecutor(max_workers=3) as executor:
            metadata_future = executor.submit(extract_metadata, filepath)
            forensic_future = executor.submit(analyze_image_forensics, filepath)
            prediction_future = executor.submit(predict_with_model, filepath)

            metadata = metadata_future.result()
            forensic_results = forensic_future.result()
            prediction = prediction_future.result()

        logger.info(f"Metadata extracted: {metadata}")
        logger.info(f"Forensic analysis complete: {forensic_results}")
        logger.info(f"Model prediction: {prediction}")
        
        # Combine results
        model_classification = prediction['classification']
        confidence = prediction['confidence']

        # Determine risk level using the raw model output plus forensic checks,
        # then resolve the final label shown to users and admins.
        risk_score, risk_level = determine_risk(model_classification, confidence, forensic_results, metadata, prediction)
        classification, classification_source = resolve_final_classification(
            model_classification,
            forensic_results,
            metadata,
            prediction,
            risk_level
        )
        prediction['final_classification'] = classification
        action_taken = CONFIG.RISK_LEVELS[risk_level]

        from backend.utils import generate_analysis_summary, generate_heatmap
        reasons = build_reason_list(classification, forensic_results, metadata, prediction, risk_level)
        analysis_details = generate_analysis_summary(forensic_results, prediction)
        heatmap = generate_heatmap(filepath, forensic_results)

        if review_match:
            classification = review_match['label']
            risk_level = review_match['risk_level']
            action_taken = review_match['action_taken']
            risk_score = 90 if risk_level == 'High' else min(risk_score, 25)
            classification_source = 'review_memory'
            prediction['final_classification'] = classification
            analysis_details += (
                f"\nReviewed Example Match: {review_match['file_name']} "
                f"(distance={review_match['distance']})"
            )
            reasons = [
                f"This upload matched a previously reviewed example: {review_match['file_name']}."
            ] + reasons
        
        # Get username and caption from request
        username = auth_user['username']
        caption = data.get('caption', '')
        email_message = build_email_message(
            auth_user,
            action_taken,
            classification,
            risk_level,
            reasons,
            model_classification=model_classification,
            classification_source=classification_source
        )

        # Create analysis record
        analysis_record = {
            'filename': filename,
            'username': username,
            'caption': caption,
            'upload_timestamp': datetime.now(),
            'classification': classification,
            'model_classification': model_classification,
            'classification_source': classification_source,
            'confidence_score': confidence,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'file_path': filepath,
            'metadata': metadata,
            'forensic_analysis': forensic_results,
            'analysis_details': analysis_details,
            'reasons': reasons,
            'email_message': email_message,
            'heatmap': heatmap,
            'action_taken': action_taken,
            'review_match': review_match
        }
        
        analysis_id = save_analysis_record(analysis_record)
        
        logger.info(f"Analysis stored with ID: {analysis_id}")
        
        return jsonify({
            'success': True,
            'analysis_id': analysis_id,
            'classification': classification,
            'display_classification': get_display_classification({
                'classification': classification,
                'action_taken': action_taken,
                'risk_level': risk_level
            }),
            'confidence': confidence,
            'risk_level': risk_level,
            'risk_score': risk_score,
            'action': action_taken,
            'reasons': reasons,
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/results/<analysis_id>', methods=['GET'])
def get_result(analysis_id):
    """
    Retrieve analysis result by ID
    
    Parameters:
    - analysis_id: ID of the analysis record
    
    Returns:
    - Complete analysis details
    """
    try:
        record = find_analysis_record(analysis_id)
        
        if not record:
            logger.warning(f"Analysis record not found: {analysis_id}")
            return jsonify({
                'success': False,
                'error': 'Analysis not found'
            }), 404
        
        record = serialize_record(record)
        record['display_classification'] = get_display_classification(record)
        
        logger.info(f"Analysis result retrieved: {analysis_id}")
        
        return jsonify({
            'success': True,
            'data': record
        }), 200
    
    except Exception as e:
        logger.error(f"Result retrieval error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/results/<analysis_id>/request-review', methods=['POST'])
def request_result_review(analysis_id):
    """Allow a blocked user to ask admin to manually review the decision."""
    try:
        record = find_analysis_record(analysis_id)
        if not record:
            return jsonify({'success': False, 'error': 'Result not found'}), 404

        if record.get('action_taken') != 'Blocked':
            return jsonify({'success': False, 'error': 'Only blocked posts can request review'}), 400

        data = request.get_json(silent=True) or {}
        updates = {
            'review_requested': True,
            'review_status': 'Pending',
            'review_reason': data.get('reason', 'User requested manual review.'),
            'review_requested_at': datetime.now().isoformat()
        }
        update_analysis_record(analysis_id, updates)
        return jsonify({
            'success': True,
            'message': 'Review request sent to admin',
            'data': updates
        }), 200

    except Exception as e:
        logger.error(f"Review request failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Failed to request review: {str(e)}'
        }), 500

# ============================================================================
# API ENDPOINTS - PUBLIC POSTS
# ============================================================================

@app.route('/api/posts', methods=['GET'])
def get_posts():
    """Get all allowed (public) posts - no AI scores returned"""
    try:
        all_records = get_all_records()
        allowed = [
            {
                '_id': str(r.get('_id', '')),
                'filename': r.get('filename', ''),
                'username': r.get('username', 'anonymous'),
                'caption': r.get('caption', ''),
                'upload_timestamp': r.get('upload_timestamp').isoformat() if hasattr(r.get('upload_timestamp'), 'isoformat') else str(r.get('upload_timestamp', '')),
                'action_taken': r.get('action_taken', '')
            }
            for r in all_records if r.get('action_taken') == 'Allowed'
        ]
        allowed.sort(key=lambda x: x['upload_timestamp'], reverse=True)
        # Also return minimal info for all user posts (for profile blocked count)
        all_posts = [
            {
                '_id': str(r.get('_id', '')),
                'username': r.get('username', 'anonymous'),
                'action_taken': r.get('action_taken', '')
            }
            for r in all_records
        ]
        return jsonify({'success': True, 'posts': allowed, 'all_posts': all_posts}), 200
    except Exception as e:
        logger.error(f"Posts fetch error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/posts/<post_id>', methods=['DELETE'])
def delete_post(post_id):
    """Delete a post - only the owner can delete their post"""
    try:
        auth_user = get_authenticated_user()
        if not auth_user:
            return jsonify({'success': False, 'error': 'Please sign in before deleting posts'}), 401
        requesting_user = auth_user['username']

        record = find_analysis_record(post_id)
        if not record:
            return jsonify({'success': False, 'error': 'Post not found'}), 404

        record_user = record.get('username', '')
        if record_user and record_user != requesting_user:
            return jsonify({'success': False, 'error': 'Not authorized to delete this post'}), 403

        # Delete from DB
        try:
            from bson.objectid import ObjectId
            mongo.db.images_analysis.delete_one({'_id': ObjectId(post_id)})
        except Exception:
            records = read_local_records()
            records = [r for r in records if str(r.get('_id')) != post_id]
            write_local_records(records)

        # Delete image file
        filepath = record.get('file_path', '')
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass

        logger.info(f"Post deleted: {post_id} by {requesting_user}")
        return jsonify({'success': True, 'message': 'Post deleted'}), 200
    except Exception as e:
        logger.error(f"Delete post error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# API ENDPOINTS - ADMIN
# ============================================================================

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """
    Admin login endpoint
    
    Parameters:
    - username: Admin username
    - password: Admin password
    
    Returns:
    - token: JWT token for authenticated requests
    """
    try:
        logger.info("Admin login attempt")
        
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if username == CONFIG.ADMIN_USERNAME and password == CONFIG.ADMIN_PASSWORD:
            logger.info(f"Admin login successful: {username}")
            
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'session_id': datetime.now().isoformat()
            }), 200
        else:
            logger.warning(f"Failed login attempt: {username}")
            return jsonify({
                'success': False,
                'error': 'Invalid credentials'
            }), 401
    
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/admin/dashboard', methods=['GET'])
def admin_dashboard():
    """
    Get admin dashboard statistics
    
    Returns:
    - Total uploads
    - Classification breakdown
    - Risk distribution
    - Recent analysis
    """
    try:
        logger.info("Admin dashboard data requested")
        
        records = get_all_records()
        total_records = len(records)
        real_count = sum(1 for r in records if get_display_classification(r) == 'Real')
        ai_manip_count = sum(1 for r in records if get_display_classification(r) == 'AI Manipulated')
        manual_morph_count = sum(1 for r in records if get_display_classification(r) == 'Manually Morphed')
        low_risk = sum(1 for r in records if r.get('risk_level') == 'Low')
        high_risk = sum(1 for r in records if r.get('risk_level') == 'High')
        review_pending = sum(1 for r in records if r.get('review_requested') and r.get('review_status') == 'Pending')
        recent = sorted(records, key=lambda r: str(r.get('upload_timestamp', '')), reverse=True)[:10]
        recent = [
            {
                **serialize_record(r),
                'display_classification': get_display_classification(r)
            }
            for r in recent
        ]
        
        dashboard_data = {
            'total_uploads': total_records,
            'classification': {
                'real': real_count,
                'ai_manipulated': ai_manip_count,
                'manually_morphed': manual_morph_count
            },
            'risk_distribution': {
                'low': low_risk,
                'high': high_risk
            },
            'review_requests': {
                'pending': review_pending
            },
            'recent_analyses': recent
        }
        
        logger.info(f"Dashboard data compiled: {total_records} total records")
        
        return jsonify({
            'success': True,
            'data': dashboard_data
        }), 200
    
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/admin/reviews/<analysis_id>/approve', methods=['POST'])
def approve_review_request(analysis_id):
    """Admin approves a blocked post after manual review."""
    try:
        record = find_analysis_record(analysis_id)
        if not record:
            return jsonify({'success': False, 'error': 'Record not found'}), 404
        updates = {
            'review_requested': True,
            'review_status': 'Approved',
            'review_decision': 'Admin approved after manual review',
            'reviewed_at': datetime.now().isoformat(),
            'action_taken': 'Allowed',
            'risk_level': 'Low',
            'risk_score': min(float(record.get('risk_score', 0) or 0), 50)
        }
        update_analysis_record(analysis_id, updates)
        return jsonify({'success': True, 'message': 'Post approved and moved to feed'}), 200
    except Exception as e:
        logger.error(f"Approve review failed: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/reviews/<analysis_id>/reject', methods=['POST'])
def reject_review_request(analysis_id):
    """Admin rejects a manual review request and keeps the post blocked."""
    try:
        record = find_analysis_record(analysis_id)
        if not record:
            return jsonify({'success': False, 'error': 'Record not found'}), 404
        updates = {
            'review_requested': True,
            'review_status': 'Rejected',
            'review_decision': 'Admin rejected after manual review',
            'reviewed_at': datetime.now().isoformat(),
            'action_taken': 'Blocked',
            'risk_level': 'High'
        }
        update_analysis_record(analysis_id, updates)
        return jsonify({'success': True, 'message': 'Review rejected and post remains blocked'}), 200
    except Exception as e:
        logger.error(f"Reject review failed: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.path}")
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in CONFIG.ALLOWED_EXTENSIONS

def normalize_username(username):
    """Normalize and validate the public username."""
    username = str(username or '').strip().lower()
    username = re.sub(r'[^a-z0-9_]', '', username)
    return username[:30]

def normalize_email(email):
    """Normalize and validate an email address."""
    email = str(email or '').strip().lower()
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return ''
    return email[:120]

def validate_strong_password(password):
    """Return an error message when the password is not strong enough."""
    if len(password) < 8:
        return 'Password must be at least 8 characters'
    if not re.search(r'[A-Z]', password):
        return 'Password must contain one uppercase letter'
    if not re.search(r'[a-z]', password):
        return 'Password must contain one lowercase letter'
    if not re.search(r'[0-9]', password):
        return 'Password must contain one number'
    if not re.search(r'[^A-Za-z0-9]', password):
        return 'Password must contain one special character'
    return ''

def get_auth_token():
    auth_header = request.headers.get('Authorization', '')
    if auth_header.lower().startswith('bearer '):
        return auth_header.split(' ', 1)[1].strip()
    return ''

def get_authenticated_user():
    token = get_auth_token()
    if not token:
        return None
    return find_user_by_token(token)

def public_user(user):
    return {
        'username': user.get('username', ''),
        'email': user.get('email', ''),
        'displayName': user.get('displayName') or user.get('username', ''),
        'created_at': user.get('created_at', '')
    }


def get_display_classification(record):
    """
    Return the label that should be shown in user/admin summary views.

    If the platform finally allowed a post at low risk, we present it as Real
    in the dashboard even when the raw model had an internal suspicion.
    """
    classification = record.get('classification') or record.get('model_classification') or 'Real'
    action_taken = record.get('action_taken')
    risk_level = record.get('risk_level')
    if action_taken == 'Allowed' and risk_level == 'Low':
        return 'Real'
    return classification

def find_user(username):
    username = normalize_username(username)
    try:
        return mongo.db.users.find_one({'username': username})
    except Exception:
        return next((u for u in read_local_users() if u.get('username') == username), None)

def find_user_by_token(token):
    try:
        return mongo.db.users.find_one({'token': token})
    except Exception:
        return next((u for u in read_local_users() if u.get('token') == token), None)

def find_user_by_email(email):
    if not email:
        return None
    try:
        return mongo.db.users.find_one({'email': email})
    except Exception:
        return next((u for u in read_local_users() if u.get('email') == email), None)

def find_user_by_display_name(display_name):
    normalized = str(display_name or '').strip().lower()
    if not normalized:
        return None
    try:
        user = mongo.db.users.find_one({'displayNameLower': normalized})
        if user:
            return user
        return next(
            (u for u in mongo.db.users.find({}) if str(u.get('displayName', '')).strip().lower() == normalized),
            None
        )
    except Exception:
        return next((u for u in read_local_users() if str(u.get('displayName', '')).strip().lower() == normalized), None)

def save_user(user):
    user = sanitize_for_json(user)
    try:
        mongo.db.users.insert_one(user.copy())
    except Exception as exc:
        logger.warning(f"MongoDB user insert failed, saving locally: {exc}")
        users = read_local_users()
        users.append(user)
        write_local_users(users)

def update_user(user):
    user = sanitize_for_json(user)
    try:
        mongo.db.users.update_one({'username': user.get('username')}, {'$set': user}, upsert=True)
    except Exception as exc:
        logger.warning(f"MongoDB user update failed, saving locally: {exc}")
        users = read_local_users()
        replaced = False
        for i, existing in enumerate(users):
            if existing.get('username') == user.get('username'):
                users[i] = user
                replaced = True
                break
        if not replaced:
            users.append(user)
        write_local_users(users)

def read_local_users():
    if not os.path.exists(LOCAL_USERS_PATH):
        return []
    with open(LOCAL_USERS_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_local_users(users):
    os.makedirs(os.path.dirname(LOCAL_USERS_PATH), exist_ok=True)
    with open(LOCAL_USERS_PATH, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)


@lru_cache(maxsize=1)
def get_review_example_index():
    """
    Build a small hash index from the weighted review set.

    This acts like memory: once we have manually verified hard examples, the
    app can recognize the same or very similar image again and avoid repeating
    the same mistake.
    """
    try:
        from backend.utils import compute_perceptual_hash

        if not os.path.exists(REVIEW_SET_ROOT):
            return []

        folder_to_label = {
            'real': ('Real', 'Low', 'Allowed'),
            'ai_manipulated': ('AI Manipulated', 'High', 'Blocked'),
            'manually_morphed': ('Manually Morphed', 'High', 'Blocked')
        }

        index = []
        for folder_name, (label, risk_level, action_taken) in folder_to_label.items():
            class_dir = os.path.join(REVIEW_SET_ROOT, folder_name)
            if not os.path.isdir(class_dir):
                continue
            for file_name in os.listdir(class_dir):
                lower_name = file_name.lower()
                if not lower_name.endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff')):
                    continue
                file_path = os.path.join(class_dir, file_name)
                image_hash = compute_perceptual_hash(file_path)
                if not image_hash:
                    continue
                index.append({
                    'file_name': file_name,
                    'file_path': file_path,
                    'label': label,
                    'risk_level': risk_level,
                    'action_taken': action_taken,
                    'hash': image_hash,
                })

        logger.info(f"Loaded {len(index)} reviewed examples into memory index")
        return index
    except Exception as exc:
        logger.warning(f"Review example index build failed: {exc}")
        return []


def find_review_example_match(image_path, max_distance=4):
    """Return the closest reviewed example match for the uploaded image."""
    try:
        from backend.utils import compute_perceptual_hash, hamming_distance

        query_hash = compute_perceptual_hash(image_path)
        if not query_hash:
            return None

        best_match = None
        for example in get_review_example_index():
            distance = hamming_distance(query_hash, example.get('hash'))
            if distance is None:
                continue
            if best_match is None or distance < best_match['distance']:
                best_match = {
                    'distance': distance,
                    **example,
                }

        if best_match and best_match['distance'] <= max_distance:
            return best_match
        return None
    except Exception as exc:
        logger.warning(f"Review example match failed: {exc}")
        return None

def determine_risk(classification, confidence, forensic_results, metadata, prediction=None):
    """Combine model class, forensic scores, and metadata into a risk level."""
    forensic_score = (
        forensic_results.get('ela', {}).get('score', 0) * 20 +
        forensic_results.get('noise', {}).get('score', 0) * 20 +
        forensic_results.get('color', {}).get('score', 0) * 15 +
        forensic_results.get('abnormal_pixels', {}).get('score', 0) * 18 +
        forensic_results.get('compression', {}).get('score', 0) * 20 +
        forensic_results.get('face_regions', {}).get('score', 0) * 20
    )
    metadata_penalty = 0
    has_editor_provenance = bool(metadata.get('editing_software'))
    if has_editor_provenance:
        metadata_penalty += 18
    if not metadata.get('consistency', {}).get('has_metadata', False):
        metadata_penalty += 5

    predictions = (prediction or {}).get('predictions', {})
    ai_probability = float(predictions.get('AI Manipulated', 0))
    manual_probability = float(predictions.get('Manually Morphed', 0))
    manipulation_probability = ai_probability + manual_probability
    face_detected = forensic_results.get('faces', {}).get('detected', False)
    face_count = forensic_results.get('faces', {}).get('count', 0)
    missing_metadata = not metadata.get('consistency', {}).get('has_metadata', False)
    strong_face_forensic = (
        forensic_results.get('noise', {}).get('inconsistency', False) or
        forensic_results.get('abnormal_pixels', {}).get('detected', False) or
        forensic_results.get('face_regions', {}).get('detected', False) or
        forensic_results.get('face_body', {}).get('detected', False) or
        forensic_results.get('ai_editor_watermark', {}).get('detected', False)
    )
    face_body = forensic_results.get('face_body', {})
    watermark = forensic_results.get('ai_editor_watermark', {})
    face_body_morph_signal = (
        face_detected and
        (
            face_body.get('score', 0) >= 0.76 or
            (
                face_body.get('score', 0) >= 0.70 and
                face_body.get('color_score', 0) >= 0.90 and
                face_body.get('noise_score', 0) >= 0.45
            )
        ) and
        face_body.get('body_skin_pixels', 0) >= 300
    )
    ai_editor_watermark_signal = (
        watermark.get('detected', False) and
        watermark.get('score', 0) >= 0.85 and
        0.015 <= watermark.get('mark_ratio', 0) <= 0.18 and
        watermark.get('components', 0) >= 2
    )
    strong_editor_watermark = (
        watermark.get('detected', False) and
        watermark.get('score', 0) >= 0.80 and
        0.02 <= watermark.get('mark_ratio', 0) <= 0.18 and
        watermark.get('components', 0) >= 2
    )
    aux_predictions = (prediction or {}).get('auxiliary_predictions', {})
    center_crop_predictions = aux_predictions.get('center_crop', {})
    center_crop_ai_signal = float(center_crop_predictions.get('AI Manipulated', 0)) >= 45
    center_crop_manual_signal = float(center_crop_predictions.get('Manually Morphed', 0)) >= 55
    multi_face_morph_signal = (
        face_count >= 2 and
        forensic_results.get('face_regions', {}).get('score', 0) >= 0.65 and
        forensic_results.get('face_regions', {}).get('color_score', 0) >= 0.90 and
        (
            forensic_results.get('face_regions', {}).get('texture_score', 0) >= 0.45 or
            forensic_results.get('compression', {}).get('score', 0) >= 0.30 or
            forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.25
        )
    )
    single_face_ai_morph_signal = (
        face_count == 1 and
        forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.24 and
        forensic_results.get('face_regions', {}).get('color_score', 0) >= 0.75 and
        (
            forensic_results.get('ela', {}).get('score', 0) >= 0.08 or
            forensic_results.get('face_regions', {}).get('score', 0) >= 0.48 or
            forensic_results.get('abnormal_pixels', {}).get('abnormal_ratio', 0) >= 0.04
        )
    )

    editor_supported_signal = (
        has_editor_provenance and
        (
            forensic_results.get('compression', {}).get('score', 0) >= 0.45 or
            forensic_results.get('noise', {}).get('score', 0) >= 0.18 or
            forensic_results.get('color', {}).get('score', 0) >= 0.75 or
            single_face_ai_morph_signal
        )
    )

    if classification == 'Real':
        risk_score = max(0, min(100, forensic_score + metadata_penalty - (confidence * 0.15)))
        if multi_face_morph_signal:
            risk_score = max(risk_score, 78)
        if face_body_morph_signal and (manipulation_probability >= 35 or single_face_ai_morph_signal):
            risk_score = max(risk_score, 82)
        if ai_editor_watermark_signal and (face_body_morph_signal or manipulation_probability > 55):
            risk_score = max(risk_score, 80)
        if strong_editor_watermark and (
            (face_body.get('detected', False) and forensic_results.get('face_regions', {}).get('detected', False)) or
            center_crop_ai_signal or
            center_crop_manual_signal or
            manipulation_probability >= 35
        ):
            risk_score = max(risk_score, 80)
        if confidence < 62 and single_face_ai_morph_signal:
            risk_score = max(risk_score, 76)
        if confidence < 60 and manipulation_probability >= 40 and (
            single_face_ai_morph_signal or
            face_body_morph_signal or
            multi_face_morph_signal or
            ai_editor_watermark_signal or
            forensic_results.get('abnormal_pixels', {}).get('detected', False)
        ):
            risk_score = max(risk_score, 75)
        if editor_supported_signal and manipulation_probability >= 12:
            risk_score = max(risk_score, 75)
        if face_detected and missing_metadata and confidence < 55 and manipulation_probability > 55 and strong_face_forensic and (face_body_morph_signal or multi_face_morph_signal):
            risk_score = max(risk_score, 80)
    else:
        # Do not punish everyday social edits. Light beautification, color
        # correction, filters, and weak manipulation predictions are allowed
        # when forensic evidence is weak. Stronger cases are blocked directly.
        base_score = min(100, (confidence * 0.65) + forensic_score + metadata_penalty)
        strong_forensic = (
            forensic_results.get('ela', {}).get('detected', False) or
            forensic_results.get('noise', {}).get('inconsistency', False) or
            forensic_results.get('abnormal_pixels', {}).get('detected', False) or
            forensic_results.get('compression', {}).get('inconsistency', False)
        )
        moderate_forensic = (
            forensic_results.get('ela', {}).get('score', 0) >= 0.08 or
            forensic_results.get('noise', {}).get('score', 0) >= 0.16 or
            forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.32 or
            forensic_results.get('compression', {}).get('score', 0) >= 0.32 or
            (
                forensic_results.get('face_regions', {}).get('score', 0) >= 0.68 and
                (
                    forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.35 or
                    forensic_results.get('noise', {}).get('score', 0) >= 0.18 or
                    forensic_results.get('compression', {}).get('score', 0) >= 0.32
                )
            )
        )
        abnormal_face_pixels = (
            forensic_results.get('abnormal_pixels', {}).get('detected', False) and
            forensic_results.get('face_regions', {}).get('detected', False)
        )
        suspicious_face_color = (
            forensic_results.get('face_regions', {}).get('color_score', 0) >= 0.85 and
            forensic_results.get('face_regions', {}).get('score', 0) >= 0.65 and
            (
                forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.35 or
                forensic_results.get('noise', {}).get('score', 0) >= 0.18
            )
        )
        evidence_count = sum([
            bool(strong_forensic),
            bool(moderate_forensic),
            bool(abnormal_face_pixels),
            bool(face_body_morph_signal),
            bool(multi_face_morph_signal),
            bool(suspicious_face_color),
            bool(ai_editor_watermark_signal and manipulation_probability > 55),
            bool(strong_editor_watermark and (center_crop_ai_signal or center_crop_manual_signal or face_body.get('detected', False))),
        ])
        if (
            confidence >= 85 or
            (confidence >= 75 and evidence_count >= 1) or
            (confidence >= 68 and moderate_forensic and evidence_count >= 2) or
            (confidence >= 62 and evidence_count >= 2) or
            (confidence >= 58 and abnormal_face_pixels and evidence_count >= 2) or
            (face_body_morph_signal and evidence_count >= 2) or
            ai_editor_watermark_signal or
            (strong_editor_watermark and (confidence >= 58 or center_crop_ai_signal or center_crop_manual_signal or face_body.get('detected', False))) or
            multi_face_morph_signal or
            (has_editor_provenance and confidence >= 55) or
            (confidence >= 70 and suspicious_face_color) or
            (base_score >= 82 and evidence_count >= 2)
        ):
            risk_score = max(75, base_score)
        elif confidence >= 70 and (strong_forensic or moderate_forensic) and evidence_count >= 2:
            risk_score = max(75, base_score)
        else:
            risk_score = min(base_score, 50)

    # Ethical blocking policy:
    # Low/High only, but "High" must mean strong evidence. Missing metadata,
    # weak model uncertainty, or normal social edits should not block a user.
    if risk_score >= 70:
        return round(risk_score, 2), 'High'
    return round(risk_score, 2), 'Low'


def resolve_final_classification(model_classification, forensic_results, metadata, prediction, risk_level):
    """
    Convert raw model output into the final label shown to users/admins.

    The project should behave like a real forensic gate, so strong localized
    forensic evidence can override a weak or misleading whole-image CNN label.
    """
    predictions = (prediction or {}).get('predictions', {})
    ai_probability = float(predictions.get('AI Manipulated', 0))
    manual_probability = float(predictions.get('Manually Morphed', 0))
    aux_predictions = (prediction or {}).get('auxiliary_predictions', {})
    center_crop_predictions = aux_predictions.get('center_crop', {})

    if model_classification != 'Real':
        weak_low_risk_signal = (
            risk_level == 'Low' and
            float((prediction or {}).get('confidence', 0)) < 62 and
            not forensic_results.get('ela', {}).get('detected', False) and
            not forensic_results.get('noise', {}).get('inconsistency', False) and
            not forensic_results.get('compression', {}).get('inconsistency', False) and
            not forensic_results.get('abnormal_pixels', {}).get('detected', False) and
            not forensic_results.get('ai_editor_watermark', {}).get('detected', False) and
            not bool(metadata.get('editing_software')) and
            forensic_results.get('face_body', {}).get('score', 0) < 0.70 and
            forensic_results.get('face_regions', {}).get('score', 0) < 0.65 and
            forensic_results.get('abnormal_pixels', {}).get('score', 0) < 0.24 and
            forensic_results.get('compression', {}).get('score', 0) < 0.32 and
            forensic_results.get('noise', {}).get('score', 0) < 0.16 and
            float(center_crop_predictions.get('AI Manipulated', 0)) < 45
        )
        if weak_low_risk_signal:
            return 'Real', 'low_risk_override'
        return model_classification, 'model'

    if (prediction or {}).get('calibration_reason'):
        return 'Manually Morphed', 'face_calibration'

    if risk_level != 'High':
        return model_classification, 'model'

    manual_support = (
        forensic_results.get('face_regions', {}).get('detected', False) or
        forensic_results.get('face_body', {}).get('detected', False) or
        forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.30 or
        forensic_results.get('noise', {}).get('score', 0) >= 0.18 or
        forensic_results.get('compression', {}).get('score', 0) >= 0.30
    )
    ai_support = (
        forensic_results.get('ai_editor_watermark', {}).get('detected', False) or
        bool(metadata.get('editing_software'))
    )

    if manual_support and manual_probability >= ai_probability:
        return 'Manually Morphed', 'forensic_override'
    if ai_support and ai_probability >= manual_probability:
        return 'AI Manipulated', 'forensic_override'
    if ai_support:
        return 'Manually Morphed', 'editor_override'
    if manual_support:
        return 'Manually Morphed', 'forensic_override'

    return model_classification, 'model'

def build_reason_list(classification, forensic_results, metadata, prediction=None, risk_level=None):
    reasons = []
    if (prediction or {}).get('calibration_reason'):
        reasons.append((prediction or {})['calibration_reason'])
    if classification == 'AI Manipulated':
        if risk_level == 'High':
            reasons.append('The image strongly matches harmful AI manipulation patterns such as deepfake-style blending or identity editing.')
        else:
            reasons.append('The image may contain a normal filter, color correction, or light beautification, but no strong harmful manipulation evidence was found.')
    elif classification == 'Manually Morphed':
        if risk_level == 'High':
            reasons.append('The image strongly matches manual tampering patterns such as copy-paste, clone edits, or misleading Photoshop-style changes.')
        else:
            reasons.append('The image may contain normal retouching, filter, or color adjustment, but no strong harmful manipulation evidence was found.')
    else:
        confidence = float((prediction or {}).get('confidence', 0))
        if risk_level == 'Low':
            reasons.append('The image passed the model and forensic checks with no strong manipulation evidence.')
        else:
            reasons.append('Forensic safety checks found strong manipulation evidence even though the CNN label was Real.')
    if forensic_results.get('ela', {}).get('detected'):
        reasons.append('Error Level Analysis found unusual compression differences in parts of the image.')
    if forensic_results.get('noise', {}).get('inconsistency'):
        reasons.append('Noise patterns are inconsistent across image regions, which can happen after editing.')
    if forensic_results.get('abnormal_pixels', {}).get('detected'):
        reasons.append('Abnormal face-pixel analysis found unusual pixel values or flat/outlier patches inside the face region.')
    elif forensic_results.get('abnormal_pixels', {}).get('score', 0) >= 0.24:
        reasons.append('Face-pixel analysis found early abnormal-pixel signs inside the face region.')
    if forensic_results.get('compression', {}).get('inconsistency'):
        reasons.append('JPEG compression patterns are inconsistent, which may indicate splicing or re-editing.')
    if forensic_results.get('face_regions', {}).get('detected'):
        reasons.append('Face-region pixel analysis found a mismatch between upper/middle face and jaw or lower-face color, texture, or noise.')
    if forensic_results.get('face_body', {}).get('detected'):
        reasons.append('Face-to-body analysis found that the detected face does not match visible neck, hand, or body skin patterns.')
    elif forensic_results.get('face_body', {}).get('score', 0) >= 0.54:
        reasons.append('Face-to-body analysis found early signs of a pasted or morphed face on a different body.')
    watermark = forensic_results.get('ai_editor_watermark', {})
    if (
        risk_level == 'High' and
        watermark.get('detected') and
        watermark.get('score', 0) >= 0.80 and
        0.015 <= watermark.get('mark_ratio', 0) <= 0.18
    ):
        reasons.append('A watermark-like AI editor mark was detected near the image edge.')
    if (
        forensic_results.get('faces', {}).get('count', 0) >= 2 and
        forensic_results.get('face_regions', {}).get('score', 0) >= 0.65
    ):
        reasons.append('Multiple faces were detected, and at least one face shows strong color or texture mismatch consistent with face morphing.')
    if metadata.get('editing_software'):
        reasons.append('Metadata shows editing software traces: ' + ', '.join(metadata['editing_software']))
    if not metadata.get('consistency', {}).get('has_metadata', False):
        reasons.append('Metadata is missing, so the decision relies on model and pixel-level forensic evidence.')
    return reasons

def build_email_message(user, action_taken, classification, risk_level, reasons, model_classification=None, classification_source=None):
    """Create the email message content shown/saved for the upload result."""
    display_name = user.get('displayName') or user.get('username', 'User')
    email = user.get('email', '')
    subject = (
        'ForenShield: Your post was published'
        if action_taken == 'Allowed'
        else 'ForenShield: Your post was blocked for safety'
    )
    reason_text = reasons[0] if reasons else 'The image did not meet the platform safety rules.'
    final_status = 'Posted' if action_taken == 'Allowed' else 'Blocked'
    final_label = classification or 'Real'
    if action_taken == 'Allowed':
        body = (
            f'Hi {display_name},\n\n'
            'Your photo is live.\n\n'
            f'Status: {final_status}\n'
            'Check: Passed\n'
            f'Risk: {risk_level}\n\n'
            'Thank you for helping keep ForenShield safe.'
        )
    else:
        body = (
            f'Hi {display_name},\n\n'
            'Your photo was not posted.\n\n'
            f'Status: {final_status}\n'
            f'Issue: {final_label}\n'
            f'Risk: {risk_level}\n'
            f'Reason: {reason_text}\n'
            '\nPlease upload an original photo.'
        )
    return {
        'to': email,
        'subject': subject,
        'body': body,
        'status': 'prepared'
    }

def save_analysis_record(record):
    record = sanitize_for_json(record)
    if isinstance(record.get('upload_timestamp'), str):
        try:
            record['upload_timestamp'] = datetime.fromisoformat(record['upload_timestamp'])
        except ValueError:
            pass
    try:
        result = mongo.db.images_analysis.insert_one(record.copy())
        return str(result.inserted_id)
    except Exception as exc:
        logger.warning(f"MongoDB insert failed, saving locally: {exc}")
        record = serialize_record(record)
        record['_id'] = str(uuid.uuid4())
        records = read_local_records()
        records.append(record)
        write_local_records(records)
        return record['_id']

def find_analysis_record(analysis_id):
    try:
        from bson.objectid import ObjectId
        return mongo.db.images_analysis.find_one({'_id': ObjectId(analysis_id)})
    except Exception:
        return next((r for r in read_local_records() if str(r.get('_id')) == analysis_id), None)

def update_analysis_record(analysis_id, updates):
    updates = sanitize_for_json(updates)
    try:
        from bson.objectid import ObjectId
        result = mongo.db.images_analysis.update_one({'_id': ObjectId(analysis_id)}, {'$set': updates})
        if result.matched_count:
            return True
    except Exception as exc:
        logger.warning(f"MongoDB analysis update failed, trying local store: {exc}")

    records = read_local_records()
    for i, record in enumerate(records):
        if str(record.get('_id')) == analysis_id:
            record.update(updates)
            records[i] = record
            write_local_records(records)
            return True
    return False

def get_all_records():
    try:
        return list(mongo.db.images_analysis.find())
    except Exception:
        return read_local_records()

def read_local_records():
    if not os.path.exists(LOCAL_STORE_PATH):
        return []
    with open(LOCAL_STORE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_local_records(records):
    os.makedirs(os.path.dirname(LOCAL_STORE_PATH), exist_ok=True)
    with open(LOCAL_STORE_PATH, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2)

def serialize_record(record):
    record = sanitize_for_json(dict(record))
    record['_id'] = str(record.get('_id'))
    if hasattr(record.get('upload_timestamp'), 'isoformat'):
        record['upload_timestamp'] = record['upload_timestamp'].isoformat()
    return record

def sanitize_for_json(value):
    try:
        import numpy as np
        numpy_scalar = (np.integer, np.floating, np.bool_)
    except Exception:
        numpy_scalar = ()

    if isinstance(value, dict):
        return {str(k): sanitize_for_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [sanitize_for_json(v) for v in value]
    if numpy_scalar and isinstance(value, numpy_scalar):
        return value.item()
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    return value

# ============================================================================
# APPLICATION STARTUP
# ============================================================================

if __name__ == '__main__':
    logger.info("Starting ForenShield Flask Application")
    logger.info(f"Configuration: {app.config['ENV']}")
    logger.info(f"MongoDB URI: {CONFIG.MONGO_URI}")
    logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    logger.info(f"Model path: {CONFIG.MODEL_PATH}")
    logger.info("Open these pages in browser:")
    logger.info("Home / Feed:       http://127.0.0.1:5000/")
    logger.info("Upload Page:       http://127.0.0.1:5000/upload")
    logger.info("Admin Login:       http://127.0.0.1:5000/admin-login")
    logger.info("Admin Dashboard:   http://127.0.0.1:5000/admin-dashboard")
    logger.info("Admin Credentials: username=admin password=admin123")
    logger.info("=" * 60)

    try:
        from backend.utils import warmup_model
        warmup_model()
    except Exception as exc:
        logger.warning(f"Model warmup failed: {exc}")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG'],
        use_reloader=False
    )
