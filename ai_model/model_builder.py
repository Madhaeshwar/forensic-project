"""
ForenShield - AI Model Architecture
Defines the CNN architecture for image classification

Model: Convolutional Neural Network
Input: 224x224x3 RGB images
Output: 3 classes (Real, AI Manipulated, Manually Morphed)
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# CNN MODEL ARCHITECTURE
# ============================================================================

def build_forenshield_model(input_shape=(224, 224, 3), num_classes=3):
    """
    Build ForenShield CNN model for image manipulation detection
    
    Architecture:
    - Convolutional blocks with ReLU activation
    - Max pooling for dimensionality reduction
    - Batch normalization for stability
    - Dropout for regularization
    - Fully connected layers
    - Softmax output for 3-class classification
    
    Parameters:
    - input_shape: Input image shape (224, 224, 3)
    - num_classes: Number of output classes (3)
    
    Returns:
    - Compiled Keras model
    """
    
    try:
        logger.info("Building ForenShield CNN model")
        
        model = models.Sequential([
            # ============================================================
            # BLOCK 1: Feature extraction (basic features)
            # ============================================================
            layers.Input(shape=input_shape),
            
            # Convolutional layer 1
            layers.Conv2D(32, (3, 3), padding='same', name='conv_1'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(32, (3, 3), padding='same', name='conv_1b'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # ============================================================
            # BLOCK 2: Feature refinement
            # ============================================================
            layers.Conv2D(64, (3, 3), padding='same', name='conv_2'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(64, (3, 3), padding='same', name='conv_2b'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # ============================================================
            # BLOCK 3: Complex pattern recognition
            # ============================================================
            layers.Conv2D(128, (3, 3), padding='same', name='conv_3'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(128, (3, 3), padding='same', name='conv_3b'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # ============================================================
            # BLOCK 4: Deep feature extraction
            # ============================================================
            layers.Conv2D(256, (3, 3), padding='same', name='conv_4'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(256, (3, 3), padding='same', name='conv_4b'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # ============================================================
            # BLOCK 5: Fine-grained details
            # ============================================================
            layers.Conv2D(512, (3, 3), padding='same', name='conv_5'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(512, (3, 3), padding='same', name='conv_5b'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # ============================================================
            # FLATTENING & DENSE LAYERS
            # ============================================================
            layers.Flatten(),
            
            # Dense layer 1
            layers.Dense(1024, name='dense_1'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Dropout(0.5),
            
            # Dense layer 2
            layers.Dense(512, name='dense_2'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Dropout(0.5),
            
            # Dense layer 3
            layers.Dense(256, name='dense_3'),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Dropout(0.5),
            
            # Output layer
            layers.Dense(num_classes, activation='softmax', name='output')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', keras.metrics.Precision(), keras.metrics.Recall()]
        )
        
        logger.info("Model built successfully")
        logger.info(f"Total parameters: {model.count_params():,}")
        
        return model
    
    except Exception as e:
        logger.error(f"Model building failed: {str(e)}")
        raise

# ============================================================================
# LIGHTWEIGHT MODEL (Alternative)
# ============================================================================

def build_lightweight_model(input_shape=(224, 224, 3), num_classes=3):
    """
    Build lightweight CNN model for faster inference
    
    Useful for deployment with limited resources
    
    Parameters:
    - input_shape: Input image shape
    - num_classes: Number of output classes
    
    Returns:
    - Compiled Keras model
    """
    
    try:
        logger.info("Building lightweight CNN model")
        
        model = models.Sequential([
            layers.Input(shape=input_shape),
            layers.GaussianNoise(0.02),

            # Block 1
            layers.Conv2D(24, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Conv2D(24, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.15),

            # Block 2
            layers.SeparableConv2D(48, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.SeparableConv2D(48, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.2),

            # Block 3
            layers.SeparableConv2D(96, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.SeparableConv2D(96, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),

            # Block 4
            layers.SeparableConv2D(160, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.SeparableConv2D(160, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.3),

            layers.SeparableConv2D(224, (3, 3), padding='same', use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.GlobalAveragePooling2D(),

            layers.Dense(192, use_bias=False),
            layers.BatchNormalization(),
            layers.Activation('relu'),
            layers.Dropout(0.4),

            layers.Dense(96, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.03),
            metrics=['accuracy', keras.metrics.Precision(name='precision'), keras.metrics.Recall(name='recall')]
        )
        
        logger.info("Lightweight model built successfully")
        logger.info(f"Total parameters: {model.count_params():,}")
        
        return model
    
    except Exception as e:
        logger.error(f"Lightweight model building failed: {str(e)}")
        raise

# ============================================================================
# TRANSFER LEARNING MODEL (Advanced)
# ============================================================================

def build_transfer_learning_model(input_shape=(224, 224, 3), num_classes=3):
    """
    Build transfer learning model using pre-trained VGG16
    
    Useful for better performance with limited training data
    
    Parameters:
    - input_shape: Input image shape
    - num_classes: Number of output classes
    
    Returns:
    - Compiled Keras model
    """
    
    try:
        logger.info("Building transfer learning model with VGG16")
        
        # Load pre-trained VGG16 (without top layers)
        base_model = keras.applications.VGG16(
            input_shape=input_shape,
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Add custom top layers
        model = models.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.Dense(512, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        logger.info("Transfer learning model built successfully")
        logger.info(f"Total parameters: {model.count_params():,}")
        
        return model
    
    except Exception as e:
        logger.error(f"Transfer learning model building failed: {str(e)}")
        raise

# ============================================================================
# MODEL CALLBACKS
# ============================================================================

def get_training_callbacks(model_save_path='ai_model/model/forenshield_model.h5'):
    """
    Get callbacks for model training
    
    Includes:
    - Early stopping
    - Model checkpoint
    - Learning rate reduction
    - TensorBoard logging
    
    Parameters:
    - model_save_path: Path to save best model
    
    Returns:
    - List of callbacks
    """
    
    callbacks = [
        # Early stopping
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        
        # Model checkpoint (save best model)
        keras.callbacks.ModelCheckpoint(
            model_save_path,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        ),
        
        # Learning rate reduction
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    return callbacks

# ============================================================================
# MODEL SUMMARY
# ============================================================================

def print_model_summary(model):
    """
    Print detailed model architecture summary
    
    Parameters:
    - model: Keras model
    """
    
    logger.info("=" * 80)
    logger.info("MODEL ARCHITECTURE SUMMARY")
    logger.info("=" * 80)
    model.summary()
    logger.info("=" * 80)
