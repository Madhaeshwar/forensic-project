"""
ForenShield - Full training pipeline

This script trains the image-manipulation model on the main dataset and can
optionally include a weighted custom review set.

Recommended usage:
    C:\\forensic\\tfenv\\Scripts\\python.exe ai_model\\train_model.py

Optional environment variables:
    FORENSHIELD_DATASET=ai_model/dataset
    FORENSHIELD_REVIEWSET=ai_model/review_set
    FORENSHIELD_REVIEW_SAMPLE_WEIGHT=3.0
    FORENSHIELD_MODEL_TYPE=lightweight
    FORENSHIELD_BATCH_SIZE=16
    FORENSHIELD_EPOCHS=16
"""

import json
import logging
import os
import random
import shutil
import sys
import io
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ai_model.model_builder import (  # noqa: E402
    build_forenshield_model,
    build_lightweight_model,
    get_training_callbacks,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/training.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class TrainingConfig:
    DATASET_PATH = os.getenv("FORENSHIELD_DATASET", "ai_model/dataset")
    REVIEWSET_PATH = os.getenv("FORENSHIELD_REVIEWSET", "ai_model/review_set")

    MODEL_INPUT_SIZE = (224, 224)
    NUM_CLASSES = 3
    CLASS_NAMES = ["Real", "AI Manipulated", "Manually Morphed"]

    BATCH_SIZE = int(os.getenv("FORENSHIELD_BATCH_SIZE", "16"))
    EPOCHS = int(os.getenv("FORENSHIELD_EPOCHS", "16"))
    MODEL_TYPE = os.getenv("FORENSHIELD_MODEL_TYPE", "full")
    USE_ELA_CHANNEL = os.getenv("FORENSHIELD_USE_ELA", "false").lower() == "true"
    VALIDATION_SPLIT = 0.2
    TEST_SPLIT = 0.1
    RANDOM_SEED = int(os.getenv("FORENSHIELD_RANDOM_SEED", "42"))
    REVIEW_SAMPLE_WEIGHT = float(os.getenv("FORENSHIELD_REVIEW_SAMPLE_WEIGHT", "3.0"))
    MIN_ACCEPTED_ACCURACY = float(os.getenv("FORENSHIELD_MIN_ACCEPTED_ACCURACY", "0.55"))

    MODEL_SAVE_PATH = "ai_model/model/forenshield_model.h5"
    WEIGHTS_SAVE_PATH = "ai_model/model/model_weights.h5"
    HISTORY_SAVE_PATH = "ai_model/model/training_history.json"

    AUGMENTATION_PARAMS = {
        "rotation_range": 18,
        "width_shift_range": 0.12,
        "height_shift_range": 0.12,
        "horizontal_flip": True,
        "vertical_flip": False,
        "zoom_range": 0.12,
        "brightness_range": [0.88, 1.12],
        "fill_mode": "nearest",
    }


def is_image_file(path_like):
    return str(path_like).lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"))


def compute_ela_channel(img):
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=90)
    buffer.seek(0)
    compressed = Image.open(buffer).convert("RGB")
    diff = np.abs(np.array(img, dtype=np.float32) - np.array(compressed, dtype=np.float32))
    ela = diff.mean(axis=2)
    max_value = float(ela.max())
    if max_value > 0:
        ela = ela / max_value
    return ela.astype(np.float32)[..., np.newaxis]


def load_rgb_image(image_path, img_size):
    img = Image.open(image_path).convert("RGB")
    img = img.resize(img_size, Image.Resampling.LANCZOS)
    rgb = np.array(img, dtype=np.float32) / 255.0
    if TrainingConfig.USE_ELA_CHANNEL:
        return np.concatenate([rgb, compute_ela_channel(img)], axis=2)
    return rgb


def class_folder_name(class_name):
    return class_name.lower().replace(" ", "_")


def gather_class_files(root_dir, class_name):
    class_dir = Path(root_dir) / class_folder_name(class_name)
    if not class_dir.exists():
        return []
    return sorted([path for path in class_dir.iterdir() if path.is_file() and is_image_file(path)])


def load_dataset_from_folder(dataset_path, img_size=(224, 224), reviewset_path=None):
    """
    Load the base dataset and optional review set.

    Review-set samples receive a higher sample weight so that user-verified
    edge cases matter more during full retraining.
    """
    dataset_path = Path(dataset_path)
    reviewset_path = Path(reviewset_path) if reviewset_path else None

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset path not found: {dataset_path}. Add images under "
            "real/, ai_manipulated/, manually_morphed/."
        )

    x_images = []
    y_labels = []
    sample_weights = []
    source_summary = {}

    logger.info(f"Loading base dataset from {dataset_path}")
    if reviewset_path and reviewset_path.exists():
        logger.info(
            f"Loading weighted review examples from {reviewset_path} "
            f"(weight={TrainingConfig.REVIEW_SAMPLE_WEIGHT})"
        )
    else:
        logger.info("No extra review set found. Training will use only the main dataset.")

    for class_idx, class_name in enumerate(TrainingConfig.CLASS_NAMES):
        base_files = gather_class_files(dataset_path, class_name)
        review_files = gather_class_files(reviewset_path, class_name) if reviewset_path and reviewset_path.exists() else []

        source_summary[class_name] = {
            "base_count": len(base_files),
            "review_count": len(review_files),
        }

        logger.info(
            f"Loading {class_name}: base={len(base_files)} review={len(review_files)}"
        )

        for image_path in base_files:
            try:
                x_images.append(load_rgb_image(image_path, img_size))
                y_labels.append(class_idx)
                sample_weights.append(
                    TrainingConfig.REVIEW_SAMPLE_WEIGHT
                    if image_path.stem.startswith("review_")
                    else 1.0
                )
            except Exception as exc:
                logger.warning(f"Could not load {image_path}: {exc}")

        for image_path in review_files:
            try:
                x_images.append(load_rgb_image(image_path, img_size))
                y_labels.append(class_idx)
                sample_weights.append(TrainingConfig.REVIEW_SAMPLE_WEIGHT)
            except Exception as exc:
                logger.warning(f"Could not load review sample {image_path}: {exc}")

    if not x_images:
        raise ValueError("No training images were loaded.")

    x_array = np.array(x_images, dtype=np.float32)
    y_label_ids = np.array(y_labels, dtype=np.int32)
    y_array = to_categorical(y_label_ids, num_classes=TrainingConfig.NUM_CLASSES)
    sample_weights = np.array(sample_weights, dtype=np.float32)

    logger.info(f"Dataset loaded: {x_array.shape[0]} images, shape={x_array.shape}")
    logger.info(f"Class distribution: {Counter(y_label_ids.tolist())}")
    logger.info(f"Source summary: {source_summary}")

    return x_array, y_array, sample_weights, y_label_ids, source_summary


def create_dummy_dataset(num_samples=100):
    logger.info("Creating dummy dataset")
    x_images = []
    y_labels = []

    for class_idx in range(TrainingConfig.NUM_CLASSES):
        for _ in range(num_samples):
            img = np.random.rand(224, 224, 3).astype(np.float32)
            if class_idx == 0:
                img = np.ones_like(img) * 0.5 + np.random.rand(224, 224, 3).astype(np.float32) * 0.2
            elif class_idx == 1:
                img = np.ones_like(img) * 0.6 + np.random.rand(224, 224, 3).astype(np.float32) * 0.2
            else:
                img = np.ones_like(img) * 0.4 + np.random.rand(224, 224, 3).astype(np.float32) * 0.2
            x_images.append(img)
            y_labels.append(class_idx)

    x_array = np.array(x_images, dtype=np.float32)
    y_array = to_categorical(np.array(y_labels), num_classes=TrainingConfig.NUM_CLASSES)
    sample_weights = np.ones((x_array.shape[0],), dtype=np.float32)
    return x_array, y_array, sample_weights, np.array(y_labels), {}


def get_data_augmentation():
    augmentation = ImageDataGenerator(
        rotation_range=TrainingConfig.AUGMENTATION_PARAMS["rotation_range"],
        width_shift_range=TrainingConfig.AUGMENTATION_PARAMS["width_shift_range"],
        height_shift_range=TrainingConfig.AUGMENTATION_PARAMS["height_shift_range"],
        horizontal_flip=TrainingConfig.AUGMENTATION_PARAMS["horizontal_flip"],
        vertical_flip=TrainingConfig.AUGMENTATION_PARAMS["vertical_flip"],
        zoom_range=TrainingConfig.AUGMENTATION_PARAMS["zoom_range"],
        brightness_range=TrainingConfig.AUGMENTATION_PARAMS["brightness_range"],
        fill_mode=TrainingConfig.AUGMENTATION_PARAMS["fill_mode"],
    )
    logger.info("Data augmentation pipeline created")
    return augmentation


def build_model():
    logger.info(f"Building model type: {TrainingConfig.MODEL_TYPE}")
    channels = 4 if TrainingConfig.USE_ELA_CHANNEL else 3
    if TrainingConfig.MODEL_TYPE == "full":
        model = build_forenshield_model(
            input_shape=TrainingConfig.MODEL_INPUT_SIZE + (channels,),
            num_classes=TrainingConfig.NUM_CLASSES,
        )
    else:
        model = build_lightweight_model(
            input_shape=TrainingConfig.MODEL_INPUT_SIZE + (channels,),
            num_classes=TrainingConfig.NUM_CLASSES,
        )
    logger.info(f"Model built with {model.count_params():,} parameters")
    return model


def train_model():
    logger.info("=" * 80)
    logger.info(f"ELA input channel: {'ON' if TrainingConfig.USE_ELA_CHANNEL else 'OFF'}")
    logger.info("ForenShield Model Training Pipeline")
    logger.info("=" * 80)

    tf.keras.utils.set_random_seed(TrainingConfig.RANDOM_SEED)
    random.seed(TrainingConfig.RANDOM_SEED)
    np.random.seed(TrainingConfig.RANDOM_SEED)

    os.makedirs(os.path.dirname(TrainingConfig.MODEL_SAVE_PATH), exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    logger.info("\n[STEP 1] Loading dataset...")
    x_data, y_data, sample_weights, y_indices, source_summary = load_dataset_from_folder(
        TrainingConfig.DATASET_PATH,
        TrainingConfig.MODEL_INPUT_SIZE,
        TrainingConfig.REVIEWSET_PATH,
    )

    logger.info("\n[STEP 2] Splitting dataset...")
    (
        x_train,
        x_test,
        y_train,
        y_test,
        sw_train,
        sw_test,
        y_train_idx,
        _,
    ) = train_test_split(
        x_data,
        y_data,
        sample_weights,
        y_indices,
        test_size=TrainingConfig.TEST_SPLIT,
        random_state=TrainingConfig.RANDOM_SEED,
        stratify=y_indices,
    )

    (
        x_train,
        x_val,
        y_train,
        y_val,
        sw_train,
        sw_val,
        y_train_idx,
        _,
    ) = train_test_split(
        x_train,
        y_train,
        sw_train,
        y_train_idx,
        test_size=TrainingConfig.VALIDATION_SPLIT,
        random_state=TrainingConfig.RANDOM_SEED,
        stratify=y_train_idx,
    )

    logger.info(f"Training set:   {x_train.shape[0]} images")
    logger.info(f"Validation set: {x_val.shape[0]} images")
    logger.info(f"Test set:       {x_test.shape[0]} images")

    logger.info("\n[STEP 3] Applying class balance weights...")
    class_weight_values = compute_class_weight(
        class_weight="balanced",
        classes=np.unique(y_train_idx),
        y=y_train_idx,
    )
    class_weight_dict = {int(idx): float(weight) for idx, weight in enumerate(class_weight_values)}
    logger.info(f"Class weights: {class_weight_dict}")

    # Keep the review-set emphasis, but also correct class imbalance.
    # This prevents the CNN from learning a bias toward whichever class has
    # more usable images after import.
    sw_train = sw_train * np.array([class_weight_dict[int(label)] for label in y_train_idx], dtype=np.float32)

    logger.info("\n[STEP 4] Building model...")
    model = build_model()

    logger.info("\n[STEP 5] Preparing callbacks...")
    candidate_model_path = TrainingConfig.MODEL_SAVE_PATH.replace(".h5", ".candidate.h5")
    candidate_weights_path = TrainingConfig.WEIGHTS_SAVE_PATH.replace(".h5", ".candidate.h5")
    callbacks = get_training_callbacks(candidate_model_path)

    logger.info("\n[STEP 6] Training model...")
    logger.info(f"Epochs: {TrainingConfig.EPOCHS}")
    logger.info(f"Batch size: {TrainingConfig.BATCH_SIZE}")
    augmentation = get_data_augmentation()
    train_generator = augmentation.flow(
        x_train,
        y_train,
        sample_weight=sw_train,
        batch_size=TrainingConfig.BATCH_SIZE,
        shuffle=True,
        seed=TrainingConfig.RANDOM_SEED,
    )

    history = model.fit(
        train_generator,
        steps_per_epoch=max(1, int(np.ceil(len(x_train) / TrainingConfig.BATCH_SIZE))),
        epochs=TrainingConfig.EPOCHS,
        validation_data=(x_val, y_val, sw_val),
        callbacks=callbacks,
        verbose=1,
    )

    logger.info("\n[STEP 7] Evaluating model...")
    train_metrics = model.evaluate(x_train, y_train, sample_weight=sw_train, verbose=0)
    val_metrics = model.evaluate(x_val, y_val, sample_weight=sw_val, verbose=0)
    test_metrics = model.evaluate(x_test, y_test, sample_weight=sw_test, verbose=0)

    train_loss, train_acc = float(train_metrics[0]), float(train_metrics[1])
    val_loss, val_acc = float(val_metrics[0]), float(val_metrics[1])
    test_loss, test_acc = float(test_metrics[0]), float(test_metrics[1])

    logger.info(f"Training   - Loss: {train_loss:.4f}, Accuracy: {train_acc:.4f}")
    logger.info(f"Validation - Loss: {val_loss:.4f}, Accuracy: {val_acc:.4f}")
    logger.info(f"Test       - Loss: {test_loss:.4f}, Accuracy: {test_acc:.4f}")

    accepted = test_acc >= TrainingConfig.MIN_ACCEPTED_ACCURACY

    logger.info("\n[STEP 8] Saving model...")
    if accepted:
        if os.path.exists(candidate_model_path):
            shutil.copy2(candidate_model_path, TrainingConfig.MODEL_SAVE_PATH)
        else:
            model.save(TrainingConfig.MODEL_SAVE_PATH)
        model.save_weights(TrainingConfig.WEIGHTS_SAVE_PATH)
        logger.info(f"Accepted model saved to {TrainingConfig.MODEL_SAVE_PATH}")
        logger.info(f"Weights saved to {TrainingConfig.WEIGHTS_SAVE_PATH}")
    else:
        logger.error(
            "Rejected trained model because test accuracy %.2f%% is below minimum %.2f%%. "
            "The existing production model was not overwritten.",
            test_acc * 100,
            TrainingConfig.MIN_ACCEPTED_ACCURACY * 100,
        )
        try:
            model.save(candidate_model_path)
            model.save_weights(candidate_weights_path)
            logger.info(f"Rejected candidate saved for inspection: {candidate_model_path}")
        except Exception as exc:
            logger.warning(f"Could not save rejected candidate: {exc}")

    logger.info("\n[STEP 9] Saving training history...")
    history_dict = {
        "accuracy": [float(x) for x in history.history.get("accuracy", [])],
        "loss": [float(x) for x in history.history.get("loss", [])],
        "val_accuracy": [float(x) for x in history.history.get("val_accuracy", [])],
        "val_loss": [float(x) for x in history.history.get("val_loss", [])],
        "review_sample_weight": TrainingConfig.REVIEW_SAMPLE_WEIGHT,
        "class_weights": class_weight_dict,
        "source_summary": source_summary,
        "test_accuracy": float(test_acc),
        "test_loss": float(test_loss),
        "accepted_for_production": bool(accepted),
        "minimum_accepted_accuracy": float(TrainingConfig.MIN_ACCEPTED_ACCURACY),
        "model_type": TrainingConfig.MODEL_TYPE,
        "ela_channel": bool(TrainingConfig.USE_ELA_CHANNEL),
    }

    with open(TrainingConfig.HISTORY_SAVE_PATH, "w", encoding="utf-8") as handle:
        json.dump(history_dict, handle, indent=4)

    logger.info(f"History saved to {TrainingConfig.HISTORY_SAVE_PATH}")
    logger.info("=" * 80)
    logger.info("TRAINING COMPLETE")
    logger.info(f"Final Test Accuracy: {test_acc:.2%}")
    logger.info("=" * 80)


if __name__ == "__main__":
    train_model()
