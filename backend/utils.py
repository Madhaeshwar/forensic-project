"""
ForenShield - Utility Functions Module
Helper functions for image processing and model inference

Includes:
- Image preprocessing
- Model loading and inference
- Image encoding/decoding
- Heatmap generation
- Risk calculation
"""

import cv2
import numpy as np
import logging
from PIL import Image
import json
import base64
import io
from config import CONFIG

logger = logging.getLogger(__name__)

# Global model (loaded once)
loaded_model = None


def compute_perceptual_hash(image_path, hash_size=8):
    """
    Compute a small average hash for exact or near-exact image matching.

    This is useful for remembering reviewed examples so the system does not
    repeat the same mistake on the same image again.
    """
    try:
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return None
        img = cv2.resize(img, (hash_size, hash_size), interpolation=cv2.INTER_AREA)
        mean_value = float(np.mean(img))
        bits = (img >= mean_value).astype(np.uint8).flatten()
        return ''.join(str(int(bit)) for bit in bits)
    except Exception as e:
        logger.warning(f"Perceptual hash generation failed: {str(e)}")
        return None


def hamming_distance(hash_a, hash_b):
    """Return bit distance between two perceptual hashes."""
    if not hash_a or not hash_b or len(hash_a) != len(hash_b):
        return None
    return sum(ch1 != ch2 for ch1, ch2 in zip(hash_a, hash_b))


def _model_input_channels(model):
    """Return the number of channels expected by the loaded CNN."""
    try:
        input_shape = model.input_shape
        if isinstance(input_shape, list):
            input_shape = input_shape[0]
        channels = input_shape[-1]
        return int(channels) if channels else 3
    except Exception:
        return 3


def _compute_ela_channel_from_rgb(rgb_float, quality=90):
    """Compute a normalized ELA channel for a RGB float image in [0, 1]."""
    rgb_uint8 = np.clip(rgb_float * 255.0, 0, 255).astype(np.uint8)
    image = Image.fromarray(rgb_uint8, "RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality)
    buffer.seek(0)
    compressed = Image.open(buffer).convert("RGB")
    diff = np.abs(rgb_uint8.astype(np.float32) - np.array(compressed, dtype=np.float32))
    ela = diff.mean(axis=2)
    max_value = float(ela.max())
    if max_value > 0:
        ela = ela / max_value
    return ela.astype(np.float32)[..., np.newaxis]


def _prepare_bgr_array(img_bgr, target_size=(224, 224), channels=3):
    """Resize and normalize a BGR image array for model inference."""
    img = cv2.resize(img_bgr, target_size, interpolation=cv2.INTER_LANCZOS4)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0
    if channels == 4:
        ela = _compute_ela_channel_from_rgb(img)
        img = np.concatenate([img, ela], axis=2)
    return np.expand_dims(img, axis=0)


def _predict_probabilities(model, img_bgr):
    """Run the model on a BGR array and return probabilities."""
    prepared = _prepare_bgr_array(img_bgr, channels=_model_input_channels(model))
    return model.predict(prepared, verbose=0)[0]

# ============================================================================
# IMAGE PREPROCESSING
# ============================================================================

def preprocess_image(image_path, target_size=(224, 224)):
    """
    Preprocess image for model inference
    
    Parameters:
    - image_path: Path to image
    - target_size: Target size (224, 224)
    
    Returns:
    - Preprocessed image array (1, 224, 224, 3)
    """
    try:
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Resize
        img = cv2.resize(img, target_size, interpolation=cv2.INTER_LANCZOS4)
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Normalize to 0-1 range
        img = img.astype(np.float32) / 255.0
        
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        
        logger.info(f"Image preprocessed. Shape: {img.shape}")
        
        return img
    
    except Exception as e:
        logger.error(f"Image preprocessing failed: {str(e)}")
        raise

# ============================================================================
# MODEL LOADING AND INFERENCE
# ============================================================================

def load_model():
    """
    Load trained TensorFlow model
    
    Returns:
    - Loaded model
    """
    global loaded_model
    
    try:
        if loaded_model is not None:
            logger.info("Using cached model")
            return loaded_model
        
        logger.info(f"Loading model from: {CONFIG.MODEL_PATH}")
        
        import tensorflow as tf
        loaded_model = tf.keras.models.load_model(CONFIG.MODEL_PATH)
        logger.info("TensorFlow model loaded successfully")
        
        return loaded_model
    
    except Exception as e:
        logger.error(f"Model loading failed: {str(e)}")
        raise

def predict_with_model(image_path):
    """
    Perform prediction using trained model
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with prediction results
    """
    try:
        logger.info(f"Performing model inference: {image_path}")
        
        # Load model
        model = load_model()
        
        # Load image once so we can run a small set of targeted passes.
        img_bgr = cv2.imread(image_path)
        if img_bgr is None:
            raise ValueError(f"Could not load image: {image_path}")

        predictions = _predict_probabilities(model, img_bgr)
        
        # Get class labels
        class_labels = ['Real', 'AI Manipulated', 'Manually Morphed']

        # Primary whole-image prediction.
        predicted_class_idx = int(np.argmax(predictions))
        confidence = float(predictions[predicted_class_idx]) * 100

        auxiliary_predictions = {}
        calibration_reason = None

        try:
            from backend.forensics import _detect_faces_for_path

            h, w = img_bgr.shape[:2]
            flip_probs = _predict_probabilities(model, cv2.flip(img_bgr, 1))
            auxiliary_predictions['flipped'] = {
                'Real': float(flip_probs[0]) * 100,
                'AI Manipulated': float(flip_probs[1]) * 100,
                'Manually Morphed': float(flip_probs[2]) * 100
            }

            cx1, cy1 = int(w * 0.10), int(h * 0.10)
            cx2, cy2 = int(w * 0.90), int(h * 0.90)
            center_crop = img_bgr[cy1:cy2, cx1:cx2]
            if center_crop.size > 0:
                center_probs = _predict_probabilities(model, center_crop)
                auxiliary_predictions['center_crop'] = {
                    'Real': float(center_probs[0]) * 100,
                    'AI Manipulated': float(center_probs[1]) * 100,
                    'Manually Morphed': float(center_probs[2]) * 100
                }
            else:
                center_probs = None

            faces = _detect_faces_for_path(image_path, img_bgr)
            if len(faces) > 0:
                x, y, fw, fh = max(faces, key=lambda rect: rect[2] * rect[3])
                face_center_x = (x + fw / 2.0) / max(w, 1)
                face_center_y = (y + fh / 2.0) / max(h, 1)
                face_area_ratio = (fw * fh) / max((w * h), 1)
                centered_face = (
                    abs(face_center_x - 0.5) <= 0.18 and
                    abs(face_center_y - 0.5) <= 0.20 and
                    0.05 <= face_area_ratio <= 0.55
                )

                margin = int(max(fw, fh) * 0.35)
                x1 = max(0, x - margin)
                y1 = max(0, y - margin)
                x2 = min(w, x + fw + margin)
                y2 = min(h, y + fh + margin)
                face_crop = img_bgr[y1:y2, x1:x2]
                if face_crop.size > 0:
                    face_probs = _predict_probabilities(model, face_crop)
                    auxiliary_predictions['face_crop'] = {
                        'Real': float(face_probs[0]) * 100,
                        'AI Manipulated': float(face_probs[1]) * 100,
                        'Manually Morphed': float(face_probs[2]) * 100,
                        'centered_face': centered_face,
                        'face_area_ratio': float(face_area_ratio)
                    }

                    face_real = float(face_probs[0]) * 100
                    face_manual = float(face_probs[2]) * 100
                    flip_real = auxiliary_predictions['flipped']['Real']
                    flip_manual = auxiliary_predictions['flipped']['Manually Morphed']
                    center_manual = auxiliary_predictions.get('center_crop', {}).get('Manually Morphed', 0.0)
                    center_real = auxiliary_predictions.get('center_crop', {}).get('Real', 0.0)

                    # Centered face morph calibration: if the face crop and its
                    # mirrored view both strongly prefer manual morphing, trust
                    # that localized signal more than the whole frame.
                    if (
                        centered_face and
                        confidence <= 60 and
                        (face_manual - face_real) >= 30 and
                        (flip_manual - flip_real) >= 20 and
                        center_manual >= center_real
                    ):
                        predicted_class_idx = 2
                        confidence = max(face_manual, flip_manual, center_manual, confidence)
                        calibration_reason = 'Centered face crop strongly matched manual morphing patterns.'
        except Exception as aux_error:
            logger.warning(f"Auxiliary face-centric prediction skipped: {str(aux_error)}")

        result = {
            'classification': class_labels[predicted_class_idx],
            'confidence': confidence,
            'predictions': {
                'Real': float(predictions[0]) * 100,
                'AI Manipulated': float(predictions[1]) * 100,
                'Manually Morphed': float(predictions[2]) * 100
            },
            'auxiliary_predictions': auxiliary_predictions
        }
        if calibration_reason:
            result['calibration_reason'] = calibration_reason
        
        logger.info(f"Prediction complete: {result['classification']} ({result['confidence']:.1f}%)")
        
        return result
    
    except Exception as e:
        logger.error(f"Model inference failed: {str(e)}")
        # Fail closed: if the CNN cannot run, do not publish automatically.
        return {
            'classification': 'AI Manipulated',
            'confidence': 100.0,
            'predictions': {
                'Real': 0.0,
                'AI Manipulated': 100.0,
                'Manually Morphed': 0.0
            },
            'error': str(e)
        }

def warmup_model():
    """Load the CNN once during server startup so first upload is faster."""
    try:
        load_model()
        logger.info("Model warmup complete")
    except Exception as e:
        logger.warning(f"Model warmup skipped: {str(e)}")

# ============================================================================
# SAFETY FALLBACK MODEL
# ============================================================================

class DummyModel:
    """
    Safety fallback that blocks publishing if the trained model is unavailable.
    """
    
    def predict(self, image_array, verbose=0):
        return np.array([[0.0, 1.0, 0.0]])

# ============================================================================
# HEATMAP GENERATION
# ============================================================================

def generate_heatmap(image_path, forensic_results):
    """
    Generate heatmap showing suspicious regions
    
    Parameters:
    - image_path: Path to image
    - forensic_results: Forensic analysis results
    
    Returns:
    - Base64 encoded heatmap image
    """
    try:
        logger.info("Generating heatmap")
        
        # Load original image
        img = cv2.imread(image_path)
        original_h, original_w = img.shape[:2]
        
        # Create heatmap from ELA results
        if forensic_results.get('ela', {}).get('detected'):
            # Create anomaly heatmap
            heatmap = np.zeros((original_h, original_w, 3), dtype=np.uint8)
            
            # Mark high-anomaly regions (simplified)
            # In real implementation, use forensic data to determine regions
            center_x, center_y = original_w // 2, original_h // 2
            radius = min(original_h, original_w) // 4
            
            # Draw ellipse on suspicious region
            cv2.ellipse(
                heatmap,
                (center_x, center_y),
                (radius, radius),
                0,
                0, 360,
                (0, 0, 255),  # Red color
                thickness=-1
            )
            
            # Blend with original image
            heatmap = cv2.addWeighted(img, 0.7, heatmap, 0.3, 0)
        else:
            heatmap = img.copy()
        
        # Encode to base64
        _, buffer = cv2.imencode('.png', heatmap)
        heatmap_base64 = base64.b64encode(buffer).decode('utf-8')
        
        logger.info("Heatmap generated successfully")
        
        return f"data:image/png;base64,{heatmap_base64}"
    
    except Exception as e:
        logger.error(f"Heatmap generation failed: {str(e)}")
        return None

# ============================================================================
# RISK CALCULATION
# ============================================================================

def calculate_risk_score(forensic_results, model_prediction):
    """
    Calculate overall risk score combining forensics and model prediction
    
    Parameters:
    - forensic_results: Results from forensic analysis
    - model_prediction: Results from model prediction
    
    Returns:
    - Risk score (0-100)
    """
    try:
        scores = []
        
        # Model confidence as a score
        model_confidence = model_prediction.get('confidence', 50)
        scores.append(model_confidence)
        
        # Forensic analysis scores
        ela_score = forensic_results.get('ela', {}).get('score', 0) * 100
        scores.append(ela_score)
        
        noise_score = forensic_results.get('noise', {}).get('score', 0) * 100
        scores.append(noise_score)
        
        color_score = forensic_results.get('color', {}).get('score', 0) * 100
        scores.append(color_score)
        
        compression_score = forensic_results.get('compression', {}).get('score', 0) * 100
        scores.append(compression_score)
        
        # Calculate weighted average
        weights = [0.4, 0.15, 0.15, 0.15, 0.15]  # Model has higher weight
        risk_score = sum(s * w for s, w in zip(scores, weights))
        
        logger.info(f"Risk score calculated: {risk_score:.1f}")
        
        return min(max(risk_score, 0), 100)  # Clamp to 0-100
    
    except Exception as e:
        logger.error(f"Risk calculation failed: {str(e)}")
        return 50.0  # Default to medium risk

# ============================================================================
# IMAGE ENCODING/DECODING
# ============================================================================

def image_to_base64(image_path):
    """
    Convert image to base64 string
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - Base64 encoded image string
    """
    try:
        with open(image_path, 'rb') as f:
            img_data = f.read()
        
        base64_str = base64.b64encode(img_data).decode('utf-8')
        return f"data:image/jpeg;base64,{base64_str}"
    
    except Exception as e:
        logger.error(f"Image encoding failed: {str(e)}")
        return None

# ============================================================================
# ANALYSIS SUMMARY GENERATION
# ============================================================================

def generate_analysis_summary(forensic_results, model_prediction):
    """
    Generate human-readable analysis summary
    
    Parameters:
    - forensic_results: Forensic analysis results
    - model_prediction: Model prediction
    
    Returns:
    - Summary text
    """
    try:
        summary_points = []
        
        # Model-based findings
        classification = model_prediction.get('classification', 'Unknown')
        confidence = model_prediction.get('confidence', 0)
        summary_points.append(f"AI Model Classification: {classification} ({confidence:.1f}% confidence)")
        if model_prediction.get('final_classification') and model_prediction.get('final_classification') != classification:
            summary_points.append(f"Final Forensic Classification: {model_prediction['final_classification']}")
        if model_prediction.get('calibration_reason'):
            summary_points.append(f"Face-Centered Calibration: {model_prediction['calibration_reason']}")
        
        # Forensic findings
        if forensic_results.get('ela', {}).get('detected'):
            ela_score = forensic_results['ela']['score']
            summary_points.append(f"Error Level Analysis: Anomalies detected (Score: {ela_score:.3f})")
        
        if forensic_results.get('noise', {}).get('inconsistency'):
            noise_score = forensic_results['noise']['score']
            summary_points.append(f"Noise Inconsistency: Detected (Score: {noise_score:.3f})")
        
        if forensic_results.get('color', {}).get('anomaly'):
            color_score = forensic_results['color']['score']
            summary_points.append(f"Color Distribution Anomaly: Detected (Score: {color_score:.3f})")
        
        if forensic_results.get('compression', {}).get('inconsistency'):
            compression_score = forensic_results['compression']['score']
            summary_points.append(f"Compression Inconsistency: Detected (Score: {compression_score:.3f})")
        
        # Face analysis
        face_count = forensic_results.get('faces', {}).get('count', 0)
        if face_count > 0:
            summary_points.append(f"Faces Detected: {face_count}")
        
        return '\n'.join(summary_points) if summary_points else "No significant anomalies detected"
    
    except Exception as e:
        logger.error(f"Summary generation failed: {str(e)}")
        return "Error generating summary"

# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================

def validate_image_file(filepath):
    """
    Validate if file is a valid image
    
    Parameters:
    - filepath: Path to file
    
    Returns:
    - Boolean indicating if file is valid
    """
    try:
        img = Image.open(filepath)
        img.verify()
        return True
    except Exception as e:
        logger.error(f"Image validation failed: {str(e)}")
        return False

def get_image_dimensions(image_path):
    """
    Get image dimensions
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - Tuple (width, height)
    """
    try:
        img = Image.open(image_path)
        return (img.width, img.height)
    except Exception as e:
        logger.error(f"Could not get image dimensions: {str(e)}")
        return None
