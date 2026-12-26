from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

SRC = Path(r"C:\Users\sanka\OneDrive\Documents\final46_UPDATED.docx")
OUT = Path(r"C:\Users\sanka\OneDrive\Documents\final46_IMPLEMENTATION_EXPANDED.docx")


def fmt_run(run):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if run.font.size is None:
        run.font.size = Pt(12)


def insert_after(paragraph, text, bold=False):
    new_p = deepcopy(paragraph._p)
    paragraph._p.addnext(new_p)
    parent = paragraph._parent
    target = None
    for p in parent.paragraphs:
        if p._p is new_p:
            target = p
            break
    if target is None:
        return paragraph
    target.clear()
    target.style = paragraph.style
    target.alignment = paragraph.alignment or WD_ALIGN_PARAGRAPH.JUSTIFY
    target.paragraph_format.line_spacing = paragraph.paragraph_format.line_spacing or 1.5
    target.paragraph_format.line_spacing_rule = paragraph.paragraph_format.line_spacing_rule or WD_LINE_SPACING.ONE_POINT_FIVE
    r = target.add_run(text)
    r.bold = bold
    fmt_run(r)
    return target


doc = Document(SRC)

insertions = {
    "The implementation begins with the frontend.": [
        "The frontend implementation is organized as a set of pages that together create the social media workflow. The sign-in page is loaded first, and after entering the user name the application opens the feed page. The feed page displays only images that have passed the safety check. This design is important because it proves that the platform does not publish a post until backend analysis is completed.",
        "The upload page is implemented with image selection, preview, and API communication. When the user selects an image, the browser previews it locally. After submission, JavaScript sends the image to the upload API. Once the backend returns the saved filename, the frontend calls the analysis API. This two-step process separates file storage from forensic decision-making and makes the workflow easier to debug.",
        "The result page receives the analysis ID and calls the result API to display the complete decision. It shows the uploaded image, classification, confidence score, risk score, action taken, heatmap, and reasons. If the action is Allowed, the image can appear in the feed. If the action is Blocked, the image is stopped before publishing and the user can read the reason.",
    ],
    "The backend implementation is centered around the Flask application.": [
        "The backend starts by configuring Flask, upload folders, CORS, logging, MongoDB connection, and static file routes. Separate routes are used for frontend pages and API endpoints. This makes the backend both a web server and an API server. The API design is simple enough for local demonstration but still follows REST-style request and response behavior.",
        "The upload endpoint validates the incoming file. It checks whether the file exists, whether the file name is empty, whether the extension is allowed, and whether the saved content is a valid image. A timestamp is added to the filename to avoid overwriting previous uploads. This implementation makes the upload process safer and more reliable.",
        "The analysis endpoint performs the main project logic. It extracts metadata, runs forensic analysis, loads the CNN model, predicts the class, calculates risk, generates reasons, creates heatmap output, stores the analysis record, and returns the final JSON response. This endpoint is the core integration point of the entire project.",
    ],
    "The CNN model is trained using three categories.": [
        "The CNN implementation uses image resizing, normalization, convolution layers, activation functions, pooling layers, dense layers, and a softmax output layer. The softmax layer produces three probabilities corresponding to Real, AI Manipulated, and Manually Morphed classes. The highest probability becomes the predicted class, and the value is converted into confidence percentage.",
        "The saved model file is loaded during prediction from the local model path. If the trained model exists, the backend uses it for inference. The prediction utility preprocesses the uploaded image exactly like the training input, ensuring that the image shape and pixel range are compatible with the model. The model output is then passed to the decision engine.",
        "The model is not used alone for blocking decisions. This is important because some normal images may look suspicious due to lighting, while some morphed images may look realistic. Therefore, the CNN prediction is combined with forensic scores before the final allow or block decision is generated.",
    ],
    "During preprocessing, every image is resized": [
        "The preprocessing pipeline is used both during training and during real-time upload analysis. It standardizes all images so that they have the same input size and value range. This prevents errors caused by different image dimensions, file formats, or color modes. Normalization also helps the CNN process pixel values more effectively.",
        "Data augmentation improves the robustness of the model. Rotation, brightness change, blur, noise, and flip operations simulate real-world upload conditions. These transformations help the model avoid memorizing only one type of image and improve its ability to handle social media images with different lighting and quality.",
    ],
    "Metadata analysis extracts information": [
        "The metadata module extracts image format, width, height, file size, EXIF fields, GPS information, and editing software traces. If editing software is found, it becomes supporting evidence. If metadata is missing, the system does not automatically block the image because screenshots and social media images often remove EXIF data.",
        "This implementation decision reduces false positives. Metadata is useful, but it is not reliable enough to become the only decision factor. ForenShield therefore combines metadata with pixel-level forensics and model prediction.",
    ],
    "Face-region analysis is important": [
        "The face-region implementation uses the detected face bounding box and divides the face into meaningful parts. The upper face, middle face, jaw region, and lower face are compared using LAB color values, texture score, and noise score. The jaw and lower face are especially important because morphing and beautification often affect these areas.",
        "The system does not block an image only because the lower face has different color. Natural lighting can create such differences. Instead, face-region mismatch is treated as supporting evidence and becomes stronger when abnormal face pixels, compression inconsistency, low model confidence, or multi-face morph signals are also present.",
    ],
    "Abnormal face-pixel analysis is a custom": [
        "The abnormal face-pixel module first detects the face and crops the inner face area to reduce background and hair influence. The cropped face is divided into fixed-size blocks. Each block is analyzed for grayscale standard deviation, saturation, dark pixel ratio, bright pixel ratio, and color deviation from the face average.",
        "A block can be considered suspicious if it is unusually flat, overly saturated, or a color outlier. Flat patches can indicate AI smoothing or manual retouching. Color outliers can indicate local face editing or blending. The final abnormal pixel score is calculated from these block-level observations and used by the risk engine.",
    ],
    "The system also includes single-face": [
        "The single-face rule is used for realistic AI-morphed portraits. If the CNN predicts Real but confidence is low, and forensic evidence such as abnormal face pixels and face color mismatch is present, the system increases the risk score and blocks the post. This rule helps catch subtle AI morphing cases that may pass through model prediction alone.",
        "The multi-face rule is used when an image contains two or more faces. Some morph comparison images or face-swap examples contain multiple real-looking faces. If the system detects multiple faces and one face shows strong mismatch, compression, texture, or abnormal pixel evidence, the image is blocked as a possible face morph or identity manipulation case.",
    ],
    "The Database Storage Module stores": [
        "When MongoDB is connected, every analysis record is inserted into the images_analysis collection. If MongoDB is unavailable during local testing, the project uses local JSON fallback storage. This makes the application more reliable during demonstrations because analysis results can still be saved even without an active database service.",
        "Stored analysis records are reused by the result page and admin dashboard. The result page fetches a single record using the analysis ID, while the admin dashboard summarizes all records. This avoids re-running expensive analysis for already uploaded images and keeps the workflow efficient.",
    ],
    "The complete application is executed": [
        "The application can be executed locally from the project folder. The Python virtual environment is activated, and the Flask server is started using python backend/app.py. After the server starts, the user opens http://127.0.0.1:5000 in the browser. The health API can be used to confirm whether Flask, MongoDB, and the model are available.",
        "During integration testing, the frontend, backend, model, forensic modules, database storage, and dashboard are verified together. A normal image should be allowed and displayed in the feed. A suspicious AI-morphed or manually morphed image should be blocked, stored in the database, and shown in the dashboard statistics. This confirms that the system works as an end-to-end pre-upload prevention platform.",
    ],
}

for key, paras in insertions.items():
    for p in doc.paragraphs:
        if p.text.strip().startswith(key):
            current = p
            for text in paras:
                current = insert_after(current, text)
            break

doc.save(OUT)
print(OUT)
