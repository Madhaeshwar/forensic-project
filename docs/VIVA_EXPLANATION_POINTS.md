# Viva Explanation Points

- The project is a pre-upload safety system, so detection happens before the image is posted.
- The system does not detect fully AI-generated images; it detects manipulation of real images.
- The three target classes are Real, AI Manipulated, and Manually Morphed.
- Metadata analysis is optional support because attackers can remove EXIF data.
- Pixel forensics include Error Level Analysis, noise inconsistency, color anomaly, and compression consistency.
- The CNN learns image-level manipulation features after resizing and normalization.
- The risk engine avoids a common mistake: high confidence Real means low risk, not high risk.
- Low risk is allowed, medium risk is warned/reviewed, and high risk is blocked.
- MongoDB stores filename/path, classification, confidence, risk score, metadata, timestamp, and action.
- Heatmaps are used to show suspicious regions for explanation, not as the only decision source.
- No external detection API is used; all analysis runs locally in the backend.
- Real-world accuracy depends on dataset quality, class balance, and independent testing.

