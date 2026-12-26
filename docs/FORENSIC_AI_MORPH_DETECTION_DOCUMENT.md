# ForenShield: Forensic Detection of AI-Morphed and Manually Manipulated Images

## 1. Project Title

ForenShield: Pre-Upload Detection of AI-Manipulated and Manually Morphed Images for Social Media Safety

## 2. Introduction

Social media platforms allow users to upload images instantly. Because of this, manipulated images can spread quickly before any safety check is completed. These images may be edited using AI tools, face morphing tools, photo enhancement apps, Photoshop, clone tools, or copy-paste editing.

ForenShield is a pre-upload image forensic screening system. It checks an image before it is posted on a social media platform. If the image appears safe, the post is allowed. If the image appears manipulated in a harmful way, the system blocks the post and shows the reason to the user.

This project does not focus on detecting fully AI-generated images. It focuses only on real images that have been changed or manipulated.

## 3. Problem Statement

Manipulated face images can be used for identity misuse, misinformation, harassment, impersonation, and reputation damage. Many systems detect harmful content only after the image is already posted. This is late because users may already view, download, or share the image.

This project solves the problem by checking the image before upload. The system analyzes metadata, face regions, pixel patterns, forensic signals, and a custom-trained CNN model. Based on the result, the system either allows or blocks the image before it enters the feed.

## 4. Main Objective

The main objective is to build a social-media-style web application that detects AI-morphed and manually manipulated images before posting.

The system should:

- Allow normal real images.
- Allow normal filters, color correction, and light retouching.
- Block harmful AI-morphed or manually morphed face images.
- Show clear reasons for blocking.
- Store analysis results in MongoDB or local fallback storage.
- Display only allowed posts in the feed.

## 5. Scope of the Project

This project detects manipulation of real images.

It detects:

- AI manipulated images
- Face morphing
- Face editing
- Face swap artifacts
- AI enhancement artifacts
- Photoshop-style edits
- Copy-paste edits
- Clone or stamp manipulation
- Abnormal face pixel changes
- Jaw/lower-face color and texture mismatch

It does not detect:

- Fully AI-generated images
- Text-based misinformation
- Video deepfakes
- Audio deepfakes

## 6. System Workflow

The workflow is:

1. User signs in to the social media website.
2. User selects an image for posting.
3. The image is uploaded to the backend before publishing.
4. The backend extracts metadata.
5. The backend performs forensic analysis.
6. The trained CNN model predicts image class.
7. The risk decision engine combines model and forensic results.
8. If risk is low, the image is allowed and appears in the feed.
9. If risk is high, the image is blocked before posting.
10. The system shows the reason for blocking.
11. The result is stored in the database.

## 7. System Architecture

The system contains four main parts:

- Frontend
- Backend API
- AI/ML model
- Database

Frontend pages:

- Sign-in page
- Feed page
- Upload page
- Result page
- Settings page
- Profile page
- Admin login
- Admin dashboard

Backend modules:

- Flask application
- Upload API
- Analysis API
- Metadata analyzer
- Forensic analyzer
- Model prediction utility
- Risk decision engine
- Result storage module

AI/ML module:

- Custom CNN model
- Trained on three classes:
  - Real
  - AI Manipulated
  - Manually Morphed

Database:

- MongoDB stores uploaded image analysis records.
- If MongoDB is unavailable, local JSON fallback is used.

## 8. Dataset Classes

The model uses three classes.

Class 1: Real Images

These are original or normal social media images. They may include natural lighting, normal camera blur, normal compression, and normal background.

Class 2: AI Manipulated Images

These are real images changed using AI tools. Examples include AI face editing, face swap, face enhancement, skin smoothing, identity blending, or AI morphing.

Class 3: Manually Morphed Images

These are real images changed using manual editing tools. Examples include Photoshop edits, clone tool edits, copy-paste face changes, local recoloring, and manual morphing.

## 9. Model Development

The project uses a custom CNN model. No external detection API or ready-made detection model is used.

Basic CNN architecture:

1. Input image resized to 224 x 224.
2. Convolution layer extracts visual features.
3. ReLU activation adds non-linearity.
4. Pooling layer reduces feature size.
5. More convolution and pooling layers extract deeper patterns.
6. Flatten layer converts feature maps into a vector.
7. Dense layer learns class separation.
8. Softmax layer outputs probabilities for three classes.

Output classes:

- Real
- AI Manipulated
- Manually Morphed

The trained model is saved as:

`ai_model/model/forenshield_model.h5`

## 10. Image Preprocessing

Before training and prediction, images are preprocessed.

Preprocessing steps:

- Load image.
- Convert to RGB.
- Resize to 224 x 224.
- Normalize pixel values between 0 and 1.
- Optionally crop face region.
- Apply data augmentation during training.

Data augmentation:

- Rotation
- Brightness change
- Noise
- Blur
- Horizontal flip
- Zoom

Data augmentation helps the model learn real-world variations and reduces overfitting.

## 11. Metadata Analysis

Metadata analysis extracts EXIF information from the image.

Extracted metadata:

- File format
- Width and height
- File size
- Camera model
- Timestamp
- GPS data
- Software used

Metadata checks:

- Whether EXIF data exists
- Whether editing software is mentioned
- Whether GPS data exists
- Whether metadata is missing or incomplete

Important point:

Metadata is only supporting evidence. The system must work even when metadata is removed because many social media images do not contain EXIF data.

## 12. Pixel-Level Forensic Analysis

Pixel-level forensic analysis checks whether the image contains abnormal visual patterns that may indicate editing.

The system performs:

- Error Level Analysis
- Noise inconsistency analysis
- Color distribution analysis
- Compression consistency analysis
- Face-region pixel analysis
- Abnormal face-pixel analysis

## 13. Error Level Analysis

Error Level Analysis, also called ELA, detects differences in JPEG compression error.

Working:

1. The original image is loaded.
2. The image is recompressed at a fixed quality.
3. The recompressed image is compared with the original.
4. Edited areas may show different compression behavior.

If a part of the image has different ELA intensity, it may indicate editing, splicing, or pasted content.

## 14. Noise Inconsistency Analysis

Real camera images usually contain similar noise patterns across regions. Edited or pasted parts may have different noise.

The system checks:

- Local variance
- Laplacian edge response
- Noise distribution
- Region-level inconsistency

If one region has a very different noise pattern, it may be edited.

## 15. Color Distribution Analysis

Color analysis checks whether the image has abnormal RGB channel behavior.

The system calculates:

- Channel mean
- Standard deviation
- Entropy
- Minimum and maximum values

Large color distribution differences may indicate artificial editing, recoloring, or enhancement.

## 16. Compression Consistency Analysis

Compression analysis checks whether all regions have similar compression patterns.

The system uses block-level DCT energy. If some image regions have different compression energy, it may mean that region was inserted or edited separately.

This is useful for detecting:

- Copy-paste edits
- Spliced face regions
- Recompressed edited parts

## 17. Face Detection

The system uses OpenCV Haar Cascade face detection.

It detects:

- Number of faces
- Face bounding box
- Face area
- Face position

This is important because AI morphing usually affects the face region.

## 18. Face-Region Consistency Analysis

The face is divided into regions:

- Upper face
- Middle face
- Jaw region
- Lower face

For each region, the system calculates:

- LAB color values
- Texture score
- Noise score

The system compares the jaw and lower face with the upper and middle face.

This helps detect:

- Jaw morphing
- Lower-face replacement
- Skin color mismatch
- Face blending artifacts
- AI beautification artifacts
- Manual face recoloring

Normal lighting differences should not directly block the image. Face-region mismatch is used as supporting evidence.

## 19. Abnormal Face-Pixel Analysis

This is an important custom algorithm added to the project.

The system detects abnormal pixel behavior only inside the face region.

Steps:

1. Detect face.
2. Crop the inner face region.
3. Divide the face into small blocks.
4. Calculate dark pixel ratio.
5. Calculate bright pixel ratio.
6. Calculate block color mean.
7. Calculate block texture standard deviation.
8. Detect abnormal flat patches.
9. Detect color outlier blocks.
10. Generate abnormal pixel score.

This detects:

- Artificial smoothing
- Flat edited skin patches
- Local retouching artifacts
- AI face enhancement
- Jaw/lower-face pixel changes
- Unusual color blocks

## 20. Multi-Face Morph Detection

Some images contain more than one face. In face-swap or morph comparison images, the model may classify the full image as real because the image contains real faces.

To solve this, the system uses a multi-face rule.

If:

- Two or more faces are detected
- Face-region mismatch is strong
- Color mismatch is high
- Texture, compression, or abnormal-pixel score is suspicious

Then:

- The image is marked High Risk
- The post is blocked

This helps detect images where one face is morphed with another person.

## 21. Single-Face AI Morph Detection

Some AI-morphed images contain only one face. The model may sometimes classify them as Real with low confidence.

To handle this, the system uses a single-face morph rule.

If:

- One face is detected
- Model confidence is low
- Abnormal face-pixel score is suspicious
- Face color mismatch is suspicious
- ELA or face-region score is near threshold

Then:

- The image is blocked

This catches AI-morphed portrait images that look realistic but contain subtle manipulation artifacts.

## 22. Risk Decision Engine

The project uses only two final decisions:

- Low Risk
- High Risk

Low Risk:

- Image is allowed.
- Post appears in feed.

High Risk:

- Image is blocked before posting.
- User sees reasons for blocking.

The system does not use Medium Risk because manual review takes time.

Decision logic uses:

- CNN model classification
- CNN confidence score
- Metadata evidence
- ELA score
- Noise inconsistency
- Compression inconsistency
- Face-region mismatch
- Abnormal face-pixel score
- Number of faces

## 23. Classification Output

The output contains:

- Image status
- Confidence score
- Risk level
- Action taken
- Reasons
- Metadata
- Forensic details
- Heatmap path

Example:

Image Status: AI Manipulated

Confidence: 92%

Risk Level: High

Action: Blocked

Reasons:

- Abnormal face-pixel analysis found unusual pixel values.
- Face-region analysis found jaw/lower-face mismatch.
- Metadata is missing, so pixel-level evidence was used.

## 24. User Message After Blocking

When a post is blocked, the system explains why.

Example message:

Your post was blocked before publishing because it appears harmful or manipulated.

Reasons:

- Face-pixel analysis found abnormal pixels inside the face region.
- Face-region analysis found mismatch between upper face and jaw/lower face.
- The model classified the image as manually morphed.

This improves transparency for the user.

## 25. Database Storage

Each analysis result is stored.

Stored fields:

- Image filename
- File path
- Upload timestamp
- Classification
- Confidence score
- Risk score
- Risk level
- Action taken
- Metadata
- Forensic analysis result
- Reasons
- Heatmap

Database:

- MongoDB collection: image analysis records
- Local fallback: JSON file

## 26. Admin Dashboard

The admin dashboard shows:

- Total uploads
- Real image count
- AI manipulated count
- Manually morphed count
- Low-risk count
- High-risk count
- Recent uploads
- Charts using Chart.js

This helps the admin understand how many posts were allowed and blocked.

## 27. Heatmap and Visualization

The system can generate a heatmap to highlight suspicious regions.

Visualization helps explain:

- Which region looks suspicious
- Whether the issue is in the face
- Whether the jaw or lower face is abnormal
- Whether the suspicious region matches forensic evidence

## 28. Advantages

Advantages of the project:

- Detects manipulation before posting.
- Uses own trained model.
- Does not depend on external detection APIs.
- Works even when metadata is missing.
- Gives reasons for block decision.
- Supports social-media-style workflow.
- Detects both AI manipulation and manual morphing.
- Uses multiple forensic signals, not only one model prediction.

## 29. Limitations

Limitations:

- Accuracy depends on dataset quality.
- Haar face detection may miss side faces or small faces.
- Strong lighting changes may look suspicious.
- Very high-quality morphs may be difficult to detect.
- The model needs more training data for better accuracy.
- It currently focuses on images, not videos.

## 30. Future Enhancements

Future improvements:

- Use better face detector such as RetinaFace or MediaPipe.
- Analyze every face separately in detail.
- Add landmark-based facial symmetry analysis.
- Add deep feature comparison between face regions.
- Improve heatmap accuracy.
- Train with larger balanced datasets.
- Add harmfulness category detection.
- Add video frame analysis.
- Add explainable AI visualization.
- Add admin feedback loop to improve model over time.

## 31. Viva Explanation Points

Important points for viva:

- The project is a pre-upload screening system.
- It does not detect fully AI-generated images.
- It detects manipulation of real images.
- It uses a custom CNN model, not an external API.
- It combines AI model prediction with forensic analysis.
- Metadata is optional and only supporting evidence.
- The system works even if EXIF metadata is removed.
- Face-region analysis compares upper, middle, jaw, and lower-face regions.
- Abnormal face-pixel analysis detects unusual pixel patterns inside the face.
- Multi-face rule blocks morph comparison or face-swap images.
- Final decision is only Low or High risk.
- Low risk means upload allowed.
- High risk means upload blocked before posting.

## 32. Conclusion

ForenShield provides a practical pre-upload safety system for social media platforms. Instead of waiting until harmful manipulated images are posted, it checks the image before publishing. The system combines a custom CNN classifier, metadata analysis, face detection, and pixel-level forensic algorithms.

The project focuses on AI-morphed and manually manipulated real images. It allows normal real images and normal social media edits, but blocks images that show strong evidence of harmful manipulation. This makes the platform safer and reduces the spread of identity misuse, harassment, and misinformation.
