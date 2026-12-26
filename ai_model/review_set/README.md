Custom review images go here.

Folder structure:

- `ai_model/review_set/real`
- `ai_model/review_set/ai_manipulated`
- `ai_model/review_set/manually_morphed`

Purpose:
- these images are user-reviewed hard cases
- full retraining gives them extra weight
- use them for webcam false positives, watermark false positives, and strong
  edited/morphed examples

Naming:
- use clear names such as `review_real_webcam_01.jpg`
- keep only correctly labeled examples here

Suggested content:
- real classroom/webcam/indoor photos
- true AI face edits or face swaps
- true manual morphing / pasted face cases
