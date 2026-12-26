import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class CONFIG:
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'forenshield_secret_key_123')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    ENV = os.getenv('FLASK_ENV', 'development')
    
    # MongoDB settings
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/forenshield')
    
    # File upload settings
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Analysis settings
    CONFIDENCE_THRESHOLD_HIGH = 80.0
    CONFIDENCE_THRESHOLD_LOW = 40.0
    
    # Model settings
    MODEL_PATH = os.getenv('MODEL_PATH', 'ai_model/model/forenshield_model.h5')
    
    # Risk Levels Actions
    RISK_LEVELS = {
        'Low': 'Allowed',
        'High': 'Blocked'
    }
    
    # Admin settings
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Logging settings
    LOG_FILE = os.getenv('LOG_FILE', 'logs/forenshield.log')
    
    # CORS settings
    CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', '*').split(',')
