# ForenShield Project Memory And Next Steps

This file keeps track of the real issues, loopholes, and feature ideas found
while testing the image analysis pipeline. It is meant to prevent repeated
mistakes and help continue the project safely.

## Main Goal

Detect manipulated real images before posting:
- AI manipulated real images
- manually morphed / edited real images

Do not block normal photos, filters, or harmless edits unless there is strong
forensic evidence.

## Important Errors Already Encountered

1. Multiple Flask servers were running at the same time
- Result: browser sometimes hit old code, so the same image gave different
  results at different times.
- Fix: kill all `backend/app.py` Python processes before starting one fresh
  server.

2. Old saved records stayed in MongoDB after rule changes
- Result: dashboard showed outdated blocked/allowed decisions.
- Fix: re-run analysis and update saved records after major logic changes.

3. Duplicate or stale result confusion
- Result: a newer correct analysis existed, but the user sometimes opened an
  older saved result page.
- Fix: refresh dashboard data and update records by filename when needed.

4. Watermark detector was too narrow at first
- Result: some large `Pica AI` style watermark cases were not blocked.
- Fix: broadened the strong watermark rule for large editor marks.

5. Watermark detector can still fire falsely on bright indoor backgrounds
- Result: real webcam/classroom photos may be flagged because bright ceiling
  lights or background edges resemble watermark zones.
- Status: still needs improvement.

6. Face-region mismatch can be too sensitive on webcam photos
- Result: real indoor photos with strong lighting, blur, or low-quality camera
  noise may be labeled as morphed.
- Status: still needs improvement.

7. Raw CNN class and final safety decision were confusing
- Result: model label said `Real` or `Manually Morphed`, while final action did
  something else, which confused the user.
- Fix: store both `model_classification` and final `classification`.

## Current Known Loopholes

1. Real webcam or classroom photo false positives
- Example type: laptop/webcam style face photo with harsh indoor light.
- Risk: system may wrongly label a real image as manually morphed.

2. AI-edited photo can still look real to the base CNN
- Example type: face swap with body mismatch, but whole-image model votes
  `Real`.
- Current protection: risk engine + watermark + face/body mismatch.

3. Large bright regions can look like fake watermark evidence
- Example type: white light, bright wall, bright window edge.

4. Multiple people in the background can confuse face-region checks
- Example type: real group/classroom photos.

5. Metadata absence alone is not enough
- Missing EXIF should not block by itself.
- But it should still increase suspicion when forensic signs are strong.

## Good Fixes Already Added

1. Face-focused second-pass prediction
- full image
- mirrored image
- center crop
- face crop

2. Final forensic override
- strong forensic evidence can override weak whole-image `Real` label

3. AI editor watermark support
- detects watermark-like editor marks near image edge

4. Face-to-body consistency
- helps catch face-swap or pasted-face cases

5. PNG/XMP editor provenance support
- helps detect editing traces even when EXIF is empty

6. Signup/login authentication
- password hashing
- user login requirement before posting

## Features To Add Next

### High Priority

1. Webcam-safe real photo rule
- reduce false positives for real indoor webcam/classroom photos
- require stronger evidence before blocking these photos

2. Better watermark verification
- separate true editor watermark from bright background objects
- use shape, position, and text-like structure more carefully

3. Review-set training support
- user-provided custom images should be given higher importance in retraining

4. Re-analysis button in admin dashboard
- admin can force re-run analysis for a saved record after model updates

5. Record versioning
- save model version / rule version used for each result
- helps explain why an old result differs from a new one

### Useful Product Features

6. Queue page for blocked posts
- show blocked history with reasons

7. Manual review override
- admin can mark blocked image as allowed after human review

8. Compare panel
- show model label vs final safety decision vs forensic reasons

9. Dataset review page
- upload and label new training examples from the UI

10. Better explanation output
- show top 3 strongest reasons only
- avoid duplicate warning text

## Training Strategy To Prefer

Best path for this machine:
- use custom review images
- keep full retraining available
- prioritize targeted review examples

Because the machine is CPU-only, full retraining is slower. A better approach
is:

1. add custom real webcam/classroom photos
2. add custom edited/morphed examples
3. label them clearly
4. give them extra weight during retraining

## Important Testing Cases To Keep

1. Real webcam indoor photo
- should be allowed

2. Pica AI face-swap image
- should be blocked

3. Adobe Express edited PNG with provenance
- should be blocked or high risk

4. Real multi-person classroom photo
- should not be blocked only because many faces exist

5. Simple filter/beauty/photo color edit
- should usually be allowed

## Safe Demo Story

Do not claim:
- perfect model
- 100 percent accuracy

Say instead:
- hybrid forensic pre-upload detection
- combines CNN prediction, metadata, face analysis, pixel-level forensics, and
  decision rules
- optimized for tested project cases

