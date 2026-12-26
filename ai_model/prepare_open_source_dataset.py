"""
ForenShield open-source dataset preparation utility.

This script does not use any pre-trained AI detection model. It only imports
open-source dataset files into the local ForenShield training layout:

    ai_model/dataset/
        real/
        ai_manipulated/
        manually_morphed/

Supported workflows:
    1. Generic image import
    2. Generic video frame extraction
    3. CASIA-style import: Au -> real, Tp -> manually_morphed
    4. FaceForensics++-style import:
       original_sequences -> real, manipulated_sequences -> ai_manipulated
    5. COVERAGE-style import:
       original folders -> real, forged/tempered folders -> manually_morphed
"""

import argparse
import hashlib
import shutil
from pathlib import Path

import cv2
from PIL import Image


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".mpeg", ".mpg"}
LABELS = {"real", "ai_manipulated", "manually_morphed"}


def stable_name(path: Path, prefix: str, suffix: str = ".jpg") -> str:
    digest = hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{path.stem}_{digest}{suffix}"


def ensure_dataset_dirs(dataset_dir: Path) -> None:
    for label in LABELS:
        (dataset_dir / label).mkdir(parents=True, exist_ok=True)


def copy_image(src: Path, dst_dir: Path, prefix: str, image_size: int | None) -> bool:
    try:
        dst = dst_dir / stable_name(src, prefix)
        if image_size:
            img = Image.open(src).convert("RGB")
            img = img.resize((image_size, image_size), Image.Resampling.LANCZOS)
            img.save(dst, quality=94)
        else:
            shutil.copy2(src, dst.with_suffix(src.suffix.lower()))
        return True
    except Exception as exc:
        print(f"Skipped image {src}: {exc}")
        return False


def import_images(source: Path, dataset_dir: Path, label: str, prefix: str, image_size: int | None) -> int:
    if label not in LABELS:
        raise SystemExit(f"Invalid label {label}. Use one of: {', '.join(sorted(LABELS))}")
    ensure_dataset_dirs(dataset_dir)
    out_dir = dataset_dir / label
    count = 0
    for path in source.rglob("*"):
        if path.suffix.lower() in IMAGE_EXTENSIONS:
            count += int(copy_image(path, out_dir, prefix, image_size))
    return count


def extract_video_frames(
    source: Path,
    dataset_dir: Path,
    label: str,
    prefix: str,
    every_n: int,
    max_per_video: int,
    image_size: int,
) -> int:
    if label not in LABELS:
        raise SystemExit(f"Invalid label {label}. Use one of: {', '.join(sorted(LABELS))}")
    ensure_dataset_dirs(dataset_dir)
    out_dir = dataset_dir / label
    count = 0

    for video in source.rglob("*"):
        if video.suffix.lower() not in VIDEO_EXTENSIONS:
            continue

        cap = cv2.VideoCapture(str(video))
        if not cap.isOpened():
            print(f"Skipped video {video}: could not open")
            continue

        frame_index = 0
        saved_for_video = 0
        while saved_for_video < max_per_video:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % every_n == 0:
                frame = cv2.resize(frame, (image_size, image_size), interpolation=cv2.INTER_AREA)
                dst = out_dir / f"{prefix}_{video.stem}_{frame_index:06d}.jpg"
                cv2.imwrite(str(dst), frame)
                saved_for_video += 1
                count += 1
            frame_index += 1
        cap.release()
    return count


def prepare_casia(source: Path, dataset_dir: Path, image_size: int | None) -> int:
    total = 0
    for folder in source.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if name == "au" or "authentic" in name or "original" in name:
            total += import_images(folder, dataset_dir, "real", "casia_real", image_size)
        elif name == "tp" or "tamper" in name or "forg" in name:
            total += import_images(folder, dataset_dir, "manually_morphed", "casia_manual", image_size)
    return total


def prepare_coverage(source: Path, dataset_dir: Path, image_size: int | None) -> int:
    total = 0
    for folder in source.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if "mask" in name:
            continue
        if "original" in name or "genuine" in name:
            total += import_images(folder, dataset_dir, "real", "coverage_real", image_size)
        elif "forg" in name or "temper" in name or "tamper" in name:
            total += import_images(folder, dataset_dir, "manually_morphed", "coverage_manual", image_size)
    return total


def prepare_faceforensics(source: Path, dataset_dir: Path, every_n: int, max_per_video: int, image_size: int) -> int:
    total = 0
    for folder in source.rglob("*"):
        if not folder.is_dir():
            continue
        folder_text = str(folder).lower()
        if "original_sequences" in folder_text:
            total += import_images(folder, dataset_dir, "real", "ff_real", image_size)
            total += extract_video_frames(folder, dataset_dir, "real", "ff_real", every_n, max_per_video, image_size)
        elif "manipulated_sequences" in folder_text:
            total += import_images(folder, dataset_dir, "ai_manipulated", "ff_ai", image_size)
            total += extract_video_frames(folder, dataset_dir, "ai_manipulated", "ff_ai", every_n, max_per_video, image_size)
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare open-source datasets for ForenShield training.")
    parser.add_argument("--dataset-dir", default="ai_model/dataset", help="ForenShield dataset output folder")
    parser.add_argument("--image-size", type=int, default=224, help="Saved training image size")

    sub = parser.add_subparsers(dest="command", required=True)

    generic = sub.add_parser("import-images", help="Copy image files into one class folder")
    generic.add_argument("--source", required=True)
    generic.add_argument("--label", required=True, choices=sorted(LABELS))
    generic.add_argument("--prefix", default="generic")
    generic.add_argument("--keep-size", action="store_true")

    frames = sub.add_parser("extract-video-frames", help="Extract frames from videos into one class folder")
    frames.add_argument("--source", required=True)
    frames.add_argument("--label", required=True, choices=sorted(LABELS))
    frames.add_argument("--prefix", default="video")
    frames.add_argument("--every-n", type=int, default=30)
    frames.add_argument("--max-per-video", type=int, default=50)

    casia = sub.add_parser("prepare-casia", help="Import CASIA-style Au/Tp folders")
    casia.add_argument("--source", required=True)
    casia.add_argument("--keep-size", action="store_true")

    coverage = sub.add_parser("prepare-coverage", help="Import COVERAGE-style folders")
    coverage.add_argument("--source", required=True)
    coverage.add_argument("--keep-size", action="store_true")

    ff = sub.add_parser("prepare-faceforensics", help="Import FaceForensics++ style folders")
    ff.add_argument("--source", required=True)
    ff.add_argument("--every-n", type=int, default=30)
    ff.add_argument("--max-per-video", type=int, default=50)

    args = parser.parse_args()
    dataset_dir = Path(args.dataset_dir)

    if args.command == "import-images":
        size = None if args.keep_size else args.image_size
        total = import_images(Path(args.source), dataset_dir, args.label, args.prefix, size)
    elif args.command == "extract-video-frames":
        total = extract_video_frames(
            Path(args.source), dataset_dir, args.label, args.prefix,
            args.every_n, args.max_per_video, args.image_size
        )
    elif args.command == "prepare-casia":
        total = prepare_casia(Path(args.source), dataset_dir, None if args.keep_size else args.image_size)
    elif args.command == "prepare-coverage":
        total = prepare_coverage(Path(args.source), dataset_dir, None if args.keep_size else args.image_size)
    elif args.command == "prepare-faceforensics":
        total = prepare_faceforensics(
            Path(args.source), dataset_dir, args.every_n, args.max_per_video, args.image_size
        )
    else:
        raise SystemExit("Unsupported command")

    print(f"Imported {total} files/frames into {dataset_dir}")


if __name__ == "__main__":
    main()
