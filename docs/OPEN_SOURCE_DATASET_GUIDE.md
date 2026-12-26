# Open-Source Dataset Guide for ForenShield

You may use open-source datasets as long as you train your own model and do not use an external detection API or downloaded detector model.

## Recommended Datasets

### AI Manipulated Images

Use these for the `ai_manipulated` class and their original/real samples for the `real` class.

1. FaceForensics++
   - Link: https://arxiv.org/abs/1901.08971
   - Best for: DeepFakes, Face2Face, FaceSwap, NeuralTextures
   - Notes: Access/download normally follows the official dataset instructions.

2. Celeb-DF v2
   - Link: https://cse.buffalo.edu/~siweilyu/celeb-deepfakeforensics
   - Best for: Higher-quality celebrity deepfake videos
   - Notes: Requires dataset terms/access process.

3. DFDC
   - Link: https://www.kaggle.com/c/deepfake-detection-challenge
   - Best for: Large deepfake video training
   - Notes: Very large. Use only a small subset for your project demo.

### Manually Morphed / Photoshop / Copy-Paste Images

Use forged/tampered samples for `manually_morphed` and authentic/original samples for `real`.

1. CASIA Image Tampering Dataset v1/v2
   - Best for: Splicing, copy-move, image tampering
   - Common folders: `Au` authentic images and `Tp` tampered images

2. Columbia Image Splicing Dataset
   - Link: https://www.ee.columbia.edu/ln/dvmm/downloads/AuthSplicedDataSet/AuthSplicedDataSet.htm
   - Best for: Splicing/copy-paste
   - Notes: Columbia requires a download request form and research-only terms.

3. COVERAGE Copy-Move Forgery Dataset
   - Link: https://github.com/wenbihan/coverage
   - Best for: Copy-move/clone-style manipulation
   - Notes: Download link is hosted through the dataset authors.

4. NIST/OpenMFC
   - Link: https://mfc.nist.gov/
   - Best for: Professional media forensics challenge data
   - Notes: Larger and more formal access; useful if you want a stronger project.

## Final Folder Layout

All datasets must be converted into:

```text
C:\forensic\ai_model\dataset\
  real\
  ai_manipulated\
  manually_morphed\
```

## Import Commands

Run from the project root:

```powershell
cd C:\forensic
```

### Generic Image Dataset

```powershell
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py import-images --source "C:\path\to\real_images" --label real --prefix realset
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py import-images --source "C:\path\to\ai_manipulated_images" --label ai_manipulated --prefix deepfake
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py import-images --source "C:\path\to\manual_forgery_images" --label manually_morphed --prefix manual
```

### Generic Video Dataset

Use this for Celeb-DF, DFDC, or any downloaded videos:

```powershell
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py extract-video-frames --source "C:\path\to\real_videos" --label real --prefix real_video --every-n 30 --max-per-video 50
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py extract-video-frames --source "C:\path\to\fake_videos" --label ai_manipulated --prefix fake_video --every-n 30 --max-per-video 50
```

### CASIA

If your CASIA folder contains `Au` and `Tp`:

```powershell
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py prepare-casia --source "C:\path\to\CASIA2"
```

### COVERAGE

```powershell
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py prepare-coverage --source "C:\path\to\COVERAGE"
```

### FaceForensics++

If your folder has `original_sequences` and `manipulated_sequences`:

```powershell
.\tfenv\Scripts\python.exe ai_model\prepare_open_source_dataset.py prepare-faceforensics --source "C:\path\to\FaceForensics++" --every-n 30 --max-per-video 50
```

## Suggested Balanced Dataset Size

For exam demo:

```text
real:              300 to 1000 images
ai_manipulated:    300 to 1000 images
manually_morphed:  300 to 1000 images
```

Keep the classes balanced. If one class has 500 images, try to keep the others near 500 too.

## Train

After importing:

```powershell
.\tfenv\Scripts\python.exe ai_model\train_model.py
```

The model will be saved at:

```text
C:\forensic\ai_model\model\forenshield_model.h5
```

