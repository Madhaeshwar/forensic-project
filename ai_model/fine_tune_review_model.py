"""
Quick review-set fine-tuning for ForenShield.

Purpose:
    Improve the existing trained CNN on a small balanced subset plus
    user-confirmed review examples without running a full multi-hour retrain.

Usage:
    C:\\forensic\\tfenv\\Scripts\\python ai_model\\fine_tune_review_model.py
"""

import os
import random
import shutil
import io
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.preprocessing.image import ImageDataGenerator


DATASET_DIR = Path("ai_model/dataset")
REVIEWSET_DIR = Path("ai_model/review_set")
MODEL_PATH = Path("ai_model/model/forenshield_model.h5")
OUTPUT_PATH = Path("ai_model/model/forenshield_model.h5")
IMAGE_SIZE = (224, 224)
CLASS_DIRS = [
    ("real", 0),
    ("ai_manipulated", 1),
    ("manually_morphed", 2),
]
SEED = 42
SAMPLES_PER_CLASS = int(os.getenv("FORENSHIELD_REVIEW_SAMPLES_PER_CLASS", "220"))
EPOCHS = int(os.getenv("FORENSHIELD_REVIEW_EPOCHS", "4"))
BATCH_SIZE = int(os.getenv("FORENSHIELD_REVIEW_BATCH_SIZE", "16"))
REVIEW_WEIGHT = float(os.getenv("FORENSHIELD_REVIEW_SAMPLE_WEIGHT", "3.0"))
MIN_ACCEPTED_VAL_ACCURACY = float(os.getenv("FORENSHIELD_REVIEW_MIN_VAL_ACCURACY", "0.45"))


def is_image_file(path: Path) -> bool:
    return path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def model_input_channels(model) -> int:
    input_shape = model.input_shape[0] if isinstance(model.input_shape, list) else model.input_shape
    channels = input_shape[-1]
    return int(channels) if channels else 3


def compute_ela_channel(img: Image.Image) -> np.ndarray:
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


def load_image(path: Path, channels: int) -> np.ndarray:
    img = Image.open(path).convert("RGB").resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
    rgb = np.array(img, dtype=np.float32) / 255.0
    if channels == 4:
        return np.concatenate([rgb, compute_ela_channel(img)], axis=2)
    return rgb


def collect_subset(channels: int):
    rng = random.Random(SEED)
    selected_by_class = []

    for class_dir, class_idx in CLASS_DIRS:
        base_dir = DATASET_DIR / class_dir
        review_dir = REVIEWSET_DIR / class_dir
        files = [p for p in base_dir.iterdir() if p.is_file() and is_image_file(p)] if base_dir.exists() else []
        review_files = [p for p in files if p.stem.startswith("review_")]
        if review_dir.exists():
            review_files.extend([p for p in review_dir.iterdir() if p.is_file() and is_image_file(p)])
        review_files = sorted(set(review_files))
        normal_files = [p for p in files if p not in review_files]
        selected_by_class.append((class_idx, review_files, normal_files))

    target_per_class = min(
        SAMPLES_PER_CLASS,
        min(len(review_files) + len(normal_files) for _, review_files, normal_files in selected_by_class)
    )
    if target_per_class <= 0:
        raise SystemExit("No fine-tune images found. Check ai_model/dataset and ai_model/review_set.")

    images = []
    labels = []
    weights = []
    for class_idx, review_files, normal_files in selected_by_class:
        rng.shuffle(normal_files)
        chosen_review = review_files[:target_per_class]
        normal_needed = max(0, target_per_class - len(chosen_review))
        chosen = [(p, REVIEW_WEIGHT) for p in chosen_review] + [(p, 1.0) for p in normal_files[:normal_needed]]

        for path, weight in chosen:
            try:
                images.append(load_image(path, channels))
                labels.append(class_idx)
                weights.append(weight)
            except Exception as exc:
                print(f"Skipped {path}: {exc}")

    x = np.array(images, dtype=np.float32)
    label_ids = np.array(labels, dtype=np.int32)
    y = tf.keras.utils.to_categorical(label_ids, num_classes=3)
    return x, y, label_ids, np.array(weights, dtype=np.float32)


def main():
    tf.keras.utils.set_random_seed(SEED)
    random.seed(SEED)
    np.random.seed(SEED)

    if not MODEL_PATH.exists():
        raise SystemExit(f"Model not found: {MODEL_PATH}")

    model = tf.keras.models.load_model(MODEL_PATH)
    channels = model_input_channels(model)
    x, y, label_ids, sample_weights = collect_subset(channels)
    x_train, x_val, y_train, y_val, sw_train, sw_val, label_train, _ = train_test_split(
        x,
        y,
        sample_weights,
        label_ids,
        test_size=0.2,
        random_state=SEED,
        stratify=label_ids,
    )

    class_weights = compute_class_weight(
        class_weight="balanced",
        classes=np.unique(label_train),
        y=label_train,
    )
    class_weight_dict = {int(idx): float(weight) for idx, weight in enumerate(class_weights)}
    sw_train = sw_train * np.array([class_weight_dict[int(label)] for label in label_train], dtype=np.float32)

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss=tf.keras.losses.CategoricalCrossentropy(),
        metrics=["accuracy"],
    )

    augmentation = ImageDataGenerator(
        rotation_range=12,
        width_shift_range=0.08,
        height_shift_range=0.08,
        zoom_range=0.08,
        brightness_range=[0.9, 1.1],
        horizontal_flip=True,
        fill_mode="nearest",
    )
    train_generator = augmentation.flow(
        x_train,
        y_train,
        sample_weight=sw_train,
        batch_size=BATCH_SIZE,
        shuffle=True,
        seed=SEED,
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=2,
            restore_best_weights=True,
            verbose=1,
        )
    ]

    history = model.fit(
        train_generator,
        steps_per_epoch=max(1, int(np.ceil(len(x_train) / BATCH_SIZE))),
        epochs=EPOCHS,
        validation_data=(x_val, y_val),
        callbacks=callbacks,
        verbose=1,
    )

    val_loss, val_acc = model.evaluate(x_val, y_val, sample_weight=sw_val, verbose=0)
    if val_acc >= MIN_ACCEPTED_VAL_ACCURACY:
        backup = OUTPUT_PATH.with_name(f"{OUTPUT_PATH.stem}_pre_finetune_backup.h5")
        if OUTPUT_PATH.exists():
            shutil.copy2(OUTPUT_PATH, backup)
        model.save(OUTPUT_PATH)
        status = "accepted and saved"
    else:
        rejected = OUTPUT_PATH.with_name(f"{OUTPUT_PATH.stem}_rejected_finetune_candidate.h5")
        model.save(rejected)
        status = f"rejected, saved for inspection at {rejected}"
    print(
        f"Fine-tune complete. Samples={len(x)} Epochs={len(history.history.get('loss', []))} "
        f"ValAccuracy={val_acc:.4f} ValLoss={val_loss:.4f} Status={status}"
    )


if __name__ == "__main__":
    main()
