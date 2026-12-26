# ForenShield Workflow Diagram

```mermaid
flowchart LR
    A["User selects image"] --> B["Pre-upload API receives image"]
    B --> C["Image validation"]
    C --> D["Metadata analysis"]
    C --> E["Pixel forensic analysis"]
    C --> F["CNN manipulation classifier"]
    D --> G["Risk decision engine"]
    E --> G
    F --> G
    G --> H{"Risk level"}
    H -->|"Low"| I["Allow upload"]
    H -->|"Medium"| J["Warn and send to review"]
    H -->|"High"| K["Block upload"]
    G --> L["Store result in MongoDB"]
```

## Exam Explanation

ForenShield works before posting. The image is uploaded to the backend first, then the backend validates the file and performs three types of checks: metadata analysis, pixel-level forensic analysis, and CNN-based classification.

Metadata is only supporting evidence. If EXIF data is missing, the system still works using image pixels and model output.

The CNN outputs one of three classes: Real, AI Manipulated, or Manually Morphed. The risk engine combines class confidence, forensic anomalies, and metadata traces. Low risk is allowed, medium risk is sent for warning/review, and high risk is blocked before entering the social media platform.

