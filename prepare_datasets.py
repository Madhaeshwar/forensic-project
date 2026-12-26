"""
ForenShield dataset preparation helper.

Use this to inspect or import downloaded datasets into:
    ai_model/dataset/real
    ai_model/dataset/ai_manipulated
    ai_model/dataset/manually_morphed

Examples:
    C:\\forensic\\tfenv\\Scripts\\python.exe prepare_datasets.py --check
    C:\\forensic\\tfenv\\Scripts\\python.exe prepare_datasets.py --all
    C:\\forensic\\tfenv\\Scripts\\python.exe prepare_datasets.py --dataset casia
"""

import argparse
import hashlib
import json
from pathlib import Path

import cv2


IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv", ".mpeg", ".mpg"}
LABELS = ("real", "ai_manipulated", "manually_morphed")
IMAGE_SIZE = 224
EVERY_N_FRAME = 15
MAX_FRAMES_PER_VIDEO = 60


def is_image(path):
    return path.suffix.lower() in IMAGE_EXT


def is_video(path):
    return path.suffix.lower() in VIDEO_EXT


def stable_name(path, prefix, suffix=".jpg"):
    digest = hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{path.stem}_{digest}{suffix}"


def ensure_output_dirs(output_root):
    for label in LABELS:
        (output_root / label).mkdir(parents=True, exist_ok=True)


def save_resized_bgr(image_bgr, destination):
    image_bgr = cv2.resize(image_bgr, (IMAGE_SIZE, IMAGE_SIZE), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(destination), image_bgr)


def copy_images(source_dir, output_root, label, prefix):
    count = 0
    destination_dir = output_root / label
    for path in source_dir.rglob("*"):
        if not path.is_file() or not is_image(path):
            continue
        image = cv2.imread(str(path))
        if image is None:
            continue
        save_resized_bgr(image, destination_dir / stable_name(path, prefix))
        count += 1
    return count


def extract_video_frames(source_dir, output_root, label, prefix):
    count = 0
    destination_dir = output_root / label
    for video_path in source_dir.rglob("*"):
        if not video_path.is_file() or not is_video(video_path):
            continue
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            continue
        frame_index = 0
        saved = 0
        while saved < MAX_FRAMES_PER_VIDEO:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % EVERY_N_FRAME == 0:
                out = destination_dir / f"{prefix}_{video_path.stem}_{frame_index:06d}.jpg"
                save_resized_bgr(frame, out)
                saved += 1
                count += 1
            frame_index += 1
        cap.release()
    return count


def import_casia(source_root, output_root):
    totals = {"real": 0, "manually_morphed": 0}
    for folder in source_root.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if name == "au" or "authentic" in name:
            totals["real"] += copy_images(folder, output_root, "real", "casia_real")
        elif name == "tp" or "tamper" in name or "forg" in name or "spliced" in name:
            totals["manually_morphed"] += copy_images(folder, output_root, "manually_morphed", "casia_manual")
    return totals


def import_coverage(source_root, output_root):
    totals = {"real": 0, "manually_morphed": 0}
    for folder in source_root.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if "mask" in name:
            continue
        if "original" in name or "genuine" in name:
            totals["real"] += copy_images(folder, output_root, "real", "coverage_real")
        elif "forg" in name or "tamper" in name or "temper" in name:
            totals["manually_morphed"] += copy_images(folder, output_root, "manually_morphed", "coverage_manual")
    return totals


def import_faceforensics(source_root, output_root):
    totals = {"real": 0, "ai_manipulated": 0}
    for folder in source_root.rglob("*"):
        if not folder.is_dir():
            continue
        path_text = str(folder).lower()
        if "original_sequences" in path_text:
            totals["real"] += copy_images(folder, output_root, "real", "ff_real")
            totals["real"] += extract_video_frames(folder, output_root, "real", "ff_real")
        elif "manipulated_sequences" in path_text:
            totals["ai_manipulated"] += copy_images(folder, output_root, "ai_manipulated", "ff_fake")
            totals["ai_manipulated"] += extract_video_frames(folder, output_root, "ai_manipulated", "ff_fake")
    return totals


def import_celebdf(source_root, output_root):
    totals = {"real": 0, "ai_manipulated": 0}
    for folder in source_root.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if "real" in name and "synthesis" not in name:
            totals["real"] += copy_images(folder, output_root, "real", "celeb_real")
            totals["real"] += extract_video_frames(folder, output_root, "real", "celeb_real")
        elif "synthesis" in name or "fake" in name or "swap" in name:
            totals["ai_manipulated"] += copy_images(folder, output_root, "ai_manipulated", "celeb_fake")
            totals["ai_manipulated"] += extract_video_frames(folder, output_root, "ai_manipulated", "celeb_fake")
    return totals


def extract_one_video(video_path, output_root, label, prefix):
    count = 0
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return 0
    frame_index = 0
    saved = 0
    while saved < MAX_FRAMES_PER_VIDEO:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_index % EVERY_N_FRAME == 0:
            out = output_root / label / f"{prefix}_{video_path.stem}_{frame_index:06d}.jpg"
            save_resized_bgr(frame, out)
            saved += 1
            count += 1
        frame_index += 1
    cap.release()
    return count


def import_dfdc(source_root, output_root):
    totals = {"real": 0, "ai_manipulated": 0}
    found_metadata = False
    for metadata_path in source_root.rglob("metadata.json"):
        found_metadata = True
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        parent = metadata_path.parent
        for file_name, info in metadata.items():
            label_text = str(info.get("label", "")).upper()
            video_path = parent / file_name
            if not video_path.exists():
                continue
            if label_text == "REAL":
                totals["real"] += extract_one_video(video_path, output_root, "real", "dfdc_real")
            elif label_text == "FAKE":
                totals["ai_manipulated"] += extract_one_video(video_path, output_root, "ai_manipulated", "dfdc_fake")

    if found_metadata:
        return totals

    for folder in source_root.rglob("*"):
        if not folder.is_dir():
            continue
        name = folder.name.lower()
        if name == "real" or "original" in name:
            totals["real"] += copy_images(folder, output_root, "real", "dfdc_real")
            totals["real"] += extract_video_frames(folder, output_root, "real", "dfdc_real")
        elif name == "fake" or "deepfake" in name or "manipulated" in name:
            totals["ai_manipulated"] += copy_images(folder, output_root, "ai_manipulated", "dfdc_fake")
            totals["ai_manipulated"] += extract_video_frames(folder, output_root, "ai_manipulated", "dfdc_fake")
    return totals


IMPORTERS = {
    "casia": import_casia,
    "coverage": import_coverage,
    "faceforensics": import_faceforensics,
    "celebdf": import_celebdf,
    "dfdc": import_dfdc,
}


def count_files(root):
    if not root.exists():
        return 0
    return sum(1 for path in root.rglob("*") if path.is_file())


def print_counts(raw_root, output_root):
    print("\n=== CURRENT DATASET COUNTS ===")
    for label in LABELS:
        print(f"  {label:25s}: {count_files(output_root / label):6d} images")
    print("\n=== RAW DATASET SIZES ===")
    for dataset_name in IMPORTERS:
        dataset_path = raw_root / dataset_name
        status = "FOUND" if dataset_path.exists() else "MISSING"
        print(f"  {dataset_name:15s} [{status:7s}]: {count_files(dataset_path):6d} files in {dataset_path}")


def main():
    parser = argparse.ArgumentParser(description="Prepare ForenShield datasets")
    parser.add_argument("--check", action="store_true", help="Show counts only")
    parser.add_argument("--all", action="store_true", help="Import all known datasets")
    parser.add_argument("--dataset", choices=sorted(IMPORTERS), help="Import one dataset")
    parser.add_argument("--raw-root", default="raw_datasets", help="Raw dataset folder")
    parser.add_argument("--output", default="ai_model/dataset", help="Prepared dataset output folder")
    args = parser.parse_args()

    raw_root = Path(args.raw_root)
    output_root = Path(args.output)

    print_counts(raw_root, output_root)
    if args.check:
        return

    ensure_output_dirs(output_root)
    selected = sorted(IMPORTERS) if args.all else ([args.dataset] if args.dataset else [])
    if not selected:
        parser.print_help()
        return

    for dataset_name in selected:
        source_root = raw_root / dataset_name
        if not source_root.exists():
            print(f"\n[SKIP] {source_root} not found")
            continue
        print(f"\n=== Importing {dataset_name} ===")
        totals = IMPORTERS[dataset_name](source_root, output_root)
        print(f"  Done: {totals}")

    print_counts(raw_root, output_root)


if __name__ == "__main__":
    main()
