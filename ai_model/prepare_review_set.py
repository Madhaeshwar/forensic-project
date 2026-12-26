"""
Prepare a weighted custom review set for full retraining.

This script creates:
    ai_model/review_set/
        real/
        ai_manipulated/
        manually_morphed/

It can also copy known project edge cases into the review set so the next
full retrain pays extra attention to them.
"""

from pathlib import Path
import shutil


REPO_ROOT = Path("C:/forensic")
REVIEW_ROOT = REPO_ROOT / "ai_model" / "review_set"


def ensure_dirs():
    for folder in ("real", "ai_manipulated", "manually_morphed"):
        (REVIEW_ROOT / folder).mkdir(parents=True, exist_ok=True)


def copy_if_exists(src, dst_dir, dst_name):
    src_path = Path(src)
    if not src_path.exists():
        print(f"SKIP missing: {src_path}")
        return False
    dst_path = REVIEW_ROOT / dst_dir / dst_name
    shutil.copy2(src_path, dst_path)
    print(f"COPIED {src_path} -> {dst_path}")
    return True


def main():
    ensure_dirs()

    copied = 0

    review_map = [
        (
            r"C:\Users\sanka\OneDrive\Pictures\Camera Roll\WIN_20260511_09_07_51_Pro.jpg",
            "real",
            "review_real_webcam_classroom_01.jpg",
        ),
        (
            r"C:\forensic\uploads\20260531_141625_13.jpeg",
            "real",
            "review_real_indoor_face_13.jpeg",
        ),
        (
            r"C:\Users\sanka\Downloads\Pica-picfaceswap-20260511122535.png",
            "manually_morphed",
            "review_manual_pica_faceswap_01.png",
        ),
        (
            r"C:\forensic\uploads\20260531_141541_aimorphed.png",
            "manually_morphed",
            "review_manual_aimorphed_01.png",
        ),
        (
            r"C:\forensic\uploads\20260531_141603_ai_edited.png",
            "ai_manipulated",
            "review_ai_editor_face_edit_01.png",
        ),
        (
            r"C:\forensic\uploads\20260531_141511_12.png",
            "ai_manipulated",
            "review_ai_editor_face_edit_02.png",
        ),
        (
            r"C:\Users\sanka\AppData\Local\Packages\AdobeSystemsIncorporated.AdobePhotoshopExpress_mtcwf2zmmt10c\LocalState\Share\Images\AdobeExpressPhotos_704e61b0e87047808042e97ef67684aa_CopyEdited.png",
            "ai_manipulated",
            "review_ai_adobe_express_01.png",
        ),
        (
            r"C:\Users\sanka\AppData\Local\Packages\AdobeSystemsIncorporated.AdobePhotoshopExpress_mtcwf2zmmt10c\LocalState\Share\Images\AdobeExpressPhotos_239e44c416eb4c5f9a1a803cf05a88ae_CopyEdited.png",
            "ai_manipulated",
            "review_ai_adobe_express_02.png",
        ),
    ]

    for src, dst_dir, dst_name in review_map:
        if copy_if_exists(src, dst_dir, dst_name):
            copied += 1

    print(f"Prepared review set. Files copied: {copied}")


if __name__ == "__main__":
    main()
