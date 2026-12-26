# ForenShield Dataset and Training Guide

## Dataset Policy

This project must not use external detection APIs or pre-trained detector models. You can either build a private dataset from your own images or use open-source datasets and train your own model.

For open-source dataset commands, see `docs/OPEN_SOURCE_DATASET_GUIDE.md`.

The model detects manipulation of real images only:

- `real`: unedited camera or phone images
- `ai_manipulated`: real images altered with AI-like smoothing, enhancement, blending, face-region edits, or actual AI edit tools you can label yourself
- `manually_morphed`: real images altered with Photoshop/GIMP/manual copy-paste, clone stamp, blur, object insertion, or morphing

## Folder Structure

Place your own original real images here:

```text
ai_model/source_real/
```

Generate a private dataset:

```powershell
cd C:\forensic
.\tfenv\Scripts\python.exe ai_model\data_generator.py --source ai_model\source_real --output ai_model\dataset --variants 3
```

Output:

```text
ai_model/dataset/
  real/
  ai_manipulated/
  manually_morphed/
```

The generator creates new local manipulated samples from your own real images. This is acceptable for an academic prototype, but real accuracy requires adding more genuinely labeled examples created under controlled conditions.

## Training

Use the Python 3.11 environment, not system Python 3.14:

```powershell
cd C:\forensic
.\tfenv\Scripts\python.exe -m pip install -r requirements.txt
.\tfenv\Scripts\python.exe -m pip install tensorflow
.\tfenv\Scripts\python.exe ai_model\train_model.py
```

Optional shorter exam/demo training:

```powershell
$env:FORENSHIELD_EPOCHS="5"
$env:FORENSHIELD_BATCH_SIZE="8"
.\tfenv\Scripts\python.exe ai_model\train_model.py
```

The trained model is saved to:

```text
ai_model/model/forenshield_model.h5
```

## Accuracy Note

Do not claim production accuracy from a small synthetic dataset. Report accuracy only from the saved validation/test metrics after training. For strong results, collect balanced class data, avoid duplicate near-identical images across train/test splits, and test on images not used to create the synthetic dataset.
