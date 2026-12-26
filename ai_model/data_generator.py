"""
ForenShield private dataset builder.

This script creates a new local training dataset from real images supplied by
the student/user. It does not download or use public datasets.

Input:
    ai_model/source_real/

Output:
    ai_model/dataset/
        real/
        ai_manipulated/
        manually_morphed/

Important:
    The generated manipulated samples are synthetic approximations for project
    training and demonstration. For real-world accuracy, add genuinely labeled
    manipulated evidence captured under controlled conditions.
"""

import argparse
import os
import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def ensure_dirs(output_dir: Path) -> None:
    for name in ("real", "ai_manipulated", "manually_morphed"):
        (output_dir / name).mkdir(parents=True, exist_ok=True)


def load_rgb(path: Path, size: tuple[int, int]) -> Image.Image:
    return Image.open(path).convert("RGB").resize(size, Image.Resampling.LANCZOS)


def save_image(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=94)


def ai_like_manipulation(img: Image.Image, seed: int) -> Image.Image:
    """
    Simulate AI face-edit/enhancement artifacts without generating a new image:
    smoothing, local sharpening, lighting shift, and blended elliptical patches.
    """
    rng = random.Random(seed)
    arr = np.array(img)
    h, w = arr.shape[:2]

    smooth = cv2.bilateralFilter(arr, d=11, sigmaColor=75, sigmaSpace=75)
    sharpen = cv2.addWeighted(smooth, 1.35, cv2.GaussianBlur(smooth, (0, 0), 2.0), -0.35, 4)

    mask = np.zeros((h, w), dtype=np.uint8)
    for _ in range(rng.randint(1, 3)):
        center = (rng.randint(w // 4, 3 * w // 4), rng.randint(h // 4, 3 * h // 4))
        axes = (rng.randint(max(12, w // 12), max(18, w // 4)), rng.randint(max(12, h // 12), max(18, h // 4)))
        cv2.ellipse(mask, center, axes, rng.randint(0, 180), 0, 360, 255, -1)

    mask = cv2.GaussianBlur(mask, (41, 41), 0).astype(np.float32) / 255.0
    mask3 = np.repeat(mask[:, :, None], 3, axis=2)

    shifted = sharpen.astype(np.float32)
    shifted[:, :, 0] *= rng.uniform(0.94, 1.04)
    shifted[:, :, 1] *= rng.uniform(0.96, 1.08)
    shifted[:, :, 2] *= rng.uniform(0.96, 1.10)

    out = arr.astype(np.float32) * (1 - mask3) + shifted * mask3
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def manual_morph(img: Image.Image, seed: int) -> Image.Image:
    """
    Simulate Photoshop-style manual morphing: copy-paste patches, clone-stamp
    repetition, hard/soft edges, local blur, and compression inconsistency.
    """
    rng = random.Random(seed)
    arr = np.array(img).copy()
    h, w = arr.shape[:2]

    for _ in range(rng.randint(2, 5)):
        pw = rng.randint(max(16, w // 12), max(24, w // 4))
        ph = rng.randint(max(16, h // 12), max(24, h // 4))
        sx = rng.randint(0, max(0, w - pw - 1))
        sy = rng.randint(0, max(0, h - ph - 1))
        dx = rng.randint(0, max(0, w - pw - 1))
        dy = rng.randint(0, max(0, h - ph - 1))

        patch = arr[sy:sy + ph, sx:sx + pw].copy()
        if rng.random() < 0.5:
            patch = cv2.flip(patch, 1)
        if rng.random() < 0.6:
            patch = cv2.GaussianBlur(patch, (5, 5), 0)

        alpha = np.ones((ph, pw), dtype=np.float32)
        if rng.random() < 0.65:
            alpha = cv2.GaussianBlur(alpha, (21, 21), 0)
        alpha3 = np.repeat(alpha[:, :, None], 3, axis=2)

        target = arr[dy:dy + ph, dx:dx + pw].astype(np.float32)
        arr[dy:dy + ph, dx:dx + pw] = np.clip(target * (1 - alpha3) + patch * alpha3, 0, 255)

    return Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.2, percent=120, threshold=3))


def build_dataset(source_dir: Path, output_dir: Path, image_size: int, variants: int) -> int:
    ensure_dirs(output_dir)
    files = [p for p in source_dir.rglob("*") if p.suffix.lower() in IMAGE_EXTENSIONS]
    if not files:
        raise SystemExit(f"No real images found in {source_dir}")

    count = 0
    for idx, path in enumerate(files):
        base = load_rgb(path, (image_size, image_size))
        safe_stem = path.stem.replace(" ", "_")
        save_image(base, output_dir / "real" / f"{idx:05d}_{safe_stem}.jpg")
        count += 1

        for variant in range(variants):
            seed = idx * 1000 + variant
            ai_img = ai_like_manipulation(base, seed)
            manual_img = manual_morph(base, seed + 77)
            save_image(ai_img, output_dir / "ai_manipulated" / f"{idx:05d}_{safe_stem}_ai_{variant}.jpg")
            save_image(manual_img, output_dir / "manually_morphed" / f"{idx:05d}_{safe_stem}_manual_{variant}.jpg")
            count += 2

    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a private ForenShield dataset from your own real images.")
    parser.add_argument("--source", default="ai_model/source_real", help="Folder containing your own real images")
    parser.add_argument("--output", default="ai_model/dataset", help="Output dataset folder")
    parser.add_argument("--size", type=int, default=224, help="Image size used for training")
    parser.add_argument("--variants", type=int, default=3, help="Manipulated variants per real image per class")
    args = parser.parse_args()

    total = build_dataset(Path(args.source), Path(args.output), args.size, args.variants)
    print(f"Dataset created at {args.output} with {total} images.")


if __name__ == "__main__":
    main()
