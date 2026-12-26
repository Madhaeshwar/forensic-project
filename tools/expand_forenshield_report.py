from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from copy import deepcopy

SRC = Path(r"C:\Users\sanka\Downloads\ForenShield_TEMPLATE_FORMAT_REPORT_CLEAN_WORKFLOW.docx")
OUT = Path(r"C:\Users\sanka\Downloads\ForenShield_40_PAGE_FILLED_REPORT_CLEAN_WORKFLOW.docx")


def format_para(p):
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for r in p.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(12)


def insert_after(paragraph, text, style=None):
    new_p = deepcopy(paragraph._p)
    paragraph._p.addnext(new_p)
    p = paragraph._parent.paragraphs[
        list(paragraph._parent._element).index(new_p)
        if False else -1
    ]
    # python-docx has no direct wrapper for the copied element, so re-open via XML order.
    doc = paragraph._parent
    all_paras = doc.paragraphs
    for candidate in all_paras:
        if candidate._p is new_p:
            p = candidate
            break
    p.clear()
    if style:
        p.style = style
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    r.font.size = Pt(12)
    format_para(p)
    return p


def insert_before(paragraph, text, style=None):
    new_p = deepcopy(paragraph._p)
    paragraph._p.addprevious(new_p)
    doc = paragraph._parent
    for candidate in doc.paragraphs:
        if candidate._p is new_p:
            p = candidate
            break
    else:
        return paragraph
    p.clear()
    if style:
        p.style = style
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    r.font.size = Pt(12)
    format_para(p)
    return p


def find_para(doc, startswith):
    for p in doc.paragraphs:
        if p.text.strip().startswith(startswith):
            return p
    return None


def add_block_after(doc, heading, paragraphs):
    anchor = find_para(doc, heading)
    if anchor is None:
        return
    current = anchor
    for text in paragraphs:
        current = insert_after(current, text)


intro_extra = [
    "The major reason for selecting this project is the increasing availability of editing tools that can change the appearance of a real person within seconds. A photo may be brightened, smoothed, face-swapped, jaw-edited, or blended with another person while still looking like a normal photograph. When such content is uploaded to social media, it can damage trust and create harm before anyone reports it. Therefore, the project is designed to work before publishing instead of waiting for users to complain after the damage is already done.",
    "ForenShield treats the upload process as a security checkpoint. The user can use the website like a normal social media platform, but the image is intercepted by the backend before it is added to the feed. This gives the system time to inspect the image using a custom trained model and supporting forensic checks. The image is not judged only by metadata because metadata can be removed. It is also not judged only by one AI prediction because a model may sometimes be uncertain. The final decision is based on combined evidence.",
    "The project concentrates only on manipulated real images. This is different from detecting fully AI-generated images. A fully AI-generated picture may not have a real original camera source, but a morphed image starts from a real image and changes parts of it. This project is therefore useful for detecting face swaps, face edits, manual morphs, abnormal skin smoothing, copy-paste edits, and suspicious face-region changes. The design is suitable for demonstrating how computer vision and forensic analysis can be used in a practical social media safety workflow.",
    "Normal social media behavior is also considered in the project. Many users apply brightness correction, filters, cropping, compression, or light retouching. The goal is not to block every edited image. The goal is to block harmful manipulation that changes identity, face structure, or facial evidence. For this reason, ForenShield uses several rules to avoid false blocking, such as allowing normal color edits when abnormal face pixels or other strong evidence are not present.",
]

preupload_extra = [
    "Pre-upload detection is important because it changes the moderation process from reactive to preventive. In a reactive system, an image is published first and checked later. Even if the platform removes the image later, the content may already have been seen or shared. In a preventive system, harmful content is stopped before it reaches other users. This is the central idea of the proposed project.",
    "The proposed workflow begins when a user selects an image. The frontend sends the file to the Flask backend using an upload API. After the file is saved, the analysis API extracts metadata, runs image forensics, predicts the class using the trained CNN model, and calculates a risk score. If the risk is low, the image is allowed into the feed. If the risk is high, the post is blocked and the result page explains why. This gives both safety and transparency.",
    "In social media applications, speed is also important. Users expect quick results. ForenShield avoids a manual review stage because review takes time and may not be suitable for an academic demonstration. Instead, the system uses two clear outcomes: Low Risk and High Risk. Low Risk means the post is allowed. High Risk means the post is blocked before publishing. This makes the decision process simple and easy to explain during project demonstration.",
]

problem_extra = [
    "The main challenge is that manipulated images do not always show obvious visible errors. A face may be changed subtly by modifying skin texture, smoothing pixels, altering the jaw region, changing the mouth area, or blending features from another person. These changes can be difficult for a human viewer to identify, especially when the image is compressed or resized. Therefore, the system must inspect both visual appearance and statistical pixel evidence.",
    "Another challenge is missing metadata. Many PNG screenshots and social media images do not contain EXIF data. If a system depends only on camera model, timestamp, or editing software tags, it will fail when metadata is absent. ForenShield treats missing metadata as supporting information only. The image can still be analyzed using face detection, pixel-level analysis, compression behavior, and CNN prediction.",
    "A third challenge is avoiding unnecessary blocking. If a user changes face color slightly, improves brightness, or applies a harmless filter, the system should not block the post. Because of this, the decision engine does not block only because metadata is missing or face-region color differs. It blocks when multiple signs combine, such as low model confidence with abnormal face pixels, strong face-region mismatch, compression inconsistency, or multi-face morph evidence.",
]

analysis_extra = [
    "The existing approach in many platforms depends on user reporting or moderation after upload. This can be useful for large platforms, but it is not enough for preventing immediate harm. If a manipulated face image is published, it can be copied, forwarded, or used as evidence before moderation is completed. The proposed system is designed to stop this by screening the image before the feed is updated.",
    "The system analysis identifies three main actors. The user interacts with sign-in, upload, feed, result, profile, and settings pages. The admin interacts with the dashboard and views upload statistics, risk distribution, and recent analysis results. The system actor performs validation, metadata extraction, forensic analysis, CNN prediction, decision generation, heatmap creation, and database storage.",
    "The proposed system uses internal Flask REST APIs. This is important because no external image detection website or paid detection API is used. The project uses its own backend logic, its own trained CNN model, and local forensic algorithms. This satisfies the project constraint that the system must not use external detection APIs or ready-made detection services.",
    "For feasibility, the project is suitable for a mini project because it can run on a local machine using Python, Flask, TensorFlow, OpenCV, Pillow, ExifRead, MongoDB, HTML, CSS, JavaScript, and Chart.js. The user interface is easy to demonstrate, and the backend analysis can be tested with real, edited, and morphed sample images.",
]

design_extra = [
    "The architecture is divided into independent layers to make the project easier to understand and maintain. The frontend layer handles user interaction. The API layer receives requests and returns results. The AI and forensic layer performs the actual detection work. The database layer stores the evidence and final decision. This separation helps demonstrate how a real-world web application can integrate machine learning with backend services.",
    "The frontend layer contains the visual pages of the social media platform. The sign-in page opens first. After sign-in, the user can view the feed, upload an image, open the menu, change settings, enable dark mode, and view profile details. The feed page displays only allowed images. This directly supports the main project objective because blocked images never become public posts.",
    "The backend API layer is implemented using Flask. The upload endpoint receives the file and saves it securely. The analysis endpoint performs the main detection process. The result endpoint retrieves stored analysis records. The admin login and dashboard endpoints support administrative monitoring. The health endpoint checks whether Flask, MongoDB, and the model are available.",
    "The AI and forensic layer contains the most important project logic. The CNN model classifies the image as Real, AI Manipulated, or Manually Morphed. The forensic modules calculate evidence from metadata, compression, color, noise, face regions, and abnormal pixels. The risk engine then combines all this information instead of trusting only one signal.",
    "The database design stores every analysis as a document. This is suitable for MongoDB because each image result contains nested information such as metadata, forensic score objects, face boxes, reasons, and heatmap paths. If MongoDB is not available, the project can fall back to local JSON storage, which helps during local testing and demonstration.",
]

implementation_extra = [
    "The implementation begins with the frontend. The sign-in page gives a simple entry point. The upload page lets the user select an image, preview it, and submit it. The result page shows whether the image was allowed or blocked. The feed page shows only images that passed the pre-upload check. The admin dashboard uses charts to show total uploads, classification counts, and risk distribution.",
    "The backend implementation is centered around the Flask application. Flask is used because it is lightweight and easy to integrate with Python image processing and machine learning libraries. The backend validates uploaded image files, stores them in the uploads folder, calls the forensic modules, loads the trained TensorFlow model, calculates risk, stores records, and returns JSON responses to the frontend.",
    "The CNN model is trained using three categories. The Real class contains normal photos. The AI Manipulated class contains real images modified using AI tools such as face enhancement, face editing, face swap, and morphing. The Manually Morphed class contains real images edited using Photoshop, copy-paste, clone tools, or manual recoloring. This classification structure matches the project scope.",
    "During preprocessing, every image is resized to 224 by 224 pixels and normalized so that pixel values are suitable for CNN input. Data augmentation improves model robustness by generating variations such as rotation, brightness change, blur, noise, and horizontal flip. These transformations help the model understand that normal camera conditions should not always mean manipulation.",
    "Metadata analysis extracts information such as image format, dimensions, file size, EXIF tags, GPS data, and editing software traces. However, metadata is not used as final proof. Many uploaded images, especially screenshots and compressed images, may not contain EXIF data. Therefore, metadata is only supporting evidence in the decision engine.",
    "Error Level Analysis compares the original image with a recompressed version. Edited areas may have different compression error patterns. Although ELA is not perfect for every image type, it is useful as one of several forensic signals. In ForenShield, ELA score contributes to the final risk score and can support other suspicious evidence.",
    "Noise inconsistency analysis checks whether different image regions have different noise behavior. In authentic images, the camera sensor and compression usually produce relatively consistent noise patterns. If a face or object is pasted from another source, the noise may differ. The project uses this idea as supporting evidence for manipulation.",
    "Compression consistency analysis checks block-level compression behavior using DCT-related energy. Copy-paste or spliced image regions may have different compression histories. This is especially useful for manually morphed images where one part of the image was edited and recompressed differently from the rest.",
    "Face-region analysis is important because the project focuses strongly on face manipulation. The detected face is divided into upper face, middle face, jaw region, and lower face. The system compares LAB color, texture, and noise across these regions. A large mismatch may indicate face blending, jaw editing, or lower-face replacement.",
    "Abnormal face-pixel analysis is a custom project algorithm. It crops the inner face, divides it into small blocks, and checks dark pixels, bright pixels, flat patches, color outliers, and abnormal texture. This helps detect AI smoothing, unnatural skin areas, and subtle face edits that may not trigger ordinary metadata or compression checks.",
    "The system also includes single-face and multi-face rules. In a single-face image, a low-confidence Real prediction combined with abnormal face pixels and face color mismatch can trigger blocking. In a multi-face image, if several faces are present and one face has strong mismatch evidence, the image can be blocked as a possible face morph or face-swap comparison.",
]

testing_extra = [
    "Testing was performed by uploading different image types through the website rather than only calling backend functions. This ensures that the complete flow works from the user's point of view. The tests include sign-in, upload, analysis, result display, allowed feed posting, blocked post prevention, and admin dashboard update.",
    "Normal real images were tested to confirm that the system does not block ordinary photos. Images with lighting differences, mild blur, missing metadata, and normal social media compression were also tested. This is important because many real social media images do not contain complete EXIF information and may have uneven lighting.",
    "AI-morphed and face-edited images were tested to confirm that the system blocks harmful manipulation. Some AI-morphed images were initially classified as Real by the model, so additional forensic rules were added. This shows the value of combining CNN prediction with abnormal face-pixel analysis and face-region consistency checks.",
    "Manual morphing test cases include edited face regions, copy-paste style images, comparison images with multiple faces, and images with suspicious jaw or lower-face changes. The final rule set blocks high-risk cases while still allowing normal color edits and harmless filters.",
    "The result page was tested to make sure the user receives an understandable reason. Instead of only showing Blocked, the page explains whether the decision was influenced by abnormal face pixels, face-region mismatch, metadata absence, compression inconsistency, or model prediction confidence. This makes the project more transparent.",
    "The admin dashboard was tested by reviewing total uploads, real image count, AI manipulated count, manually morphed count, low-risk count, high-risk count, recent records, and chart display. The dashboard confirms that analysis records are stored and can be summarized for monitoring.",
]

conclusion_extra = [
    "The completed project demonstrates that pre-upload detection is a practical approach for social media safety. By analyzing images before they are posted, ForenShield reduces the chance that harmful manipulated images will spread through the feed. This is more preventive than systems that depend only on user reporting or post-upload moderation.",
    "The project also shows that a custom CNN model can be strengthened using forensic analysis. The model provides class prediction and confidence, while the forensic algorithms provide explainable evidence. When the model is uncertain, abnormal face pixels, face-region mismatch, compression behavior, and metadata information help the decision engine make a safer choice.",
    "The system meets the core objective by allowing normal images and blocking high-risk manipulated images. It also explains the reason for blocking and stores the complete analysis result. This makes the project suitable for academic demonstration, viva explanation, and future enhancement into a more advanced safety tool.",
]

doc = Document(SRC)

blocks = {
    "With the rapid proliferation": intro_extra,
    "Traditional content moderation": preupload_extra,
    "The problem is to detect": problem_extra,
    "ForenShield is a multi-module": analysis_extra,
    "The system architecture diagram": design_extra,
    "The system implementation phase": implementation_extra,
    "System testing validates": testing_extra,
    "ForenShield represents": conclusion_extra,
}

for key, paras in blocks.items():
    for p in doc.paragraphs:
        if p.text.strip().startswith(key):
            current = p
            for text in paras:
                current = insert_after(current, text)
            break

# Add a detailed appendix-style viva and algorithm explanation before references.
ref = None
for p in doc.paragraphs:
    if p.text.strip() == "REFERENCES":
        ref = p
        break

if ref is not None:
    details = [
        "VIVA EXPLANATION – PROJECT FLOW",
        "The user first opens the web application and signs in. The user then selects an image for upload. The frontend sends the image to the Flask backend before publishing. The backend saves the file, validates it, extracts metadata, performs forensic analysis, runs CNN prediction, calculates risk, stores the result, and sends the decision to the frontend.",
        "VIVA EXPLANATION – API USED",
        "The project uses internal Flask REST APIs. The main APIs are POST /api/upload for image upload, POST /api/analyze for forensic analysis and model prediction, GET /api/results/<analysis_id> for result display, POST /api/admin/login for admin login, GET /api/admin/dashboard for dashboard statistics, and GET /api/health for service checking. No external detection API is used.",
        "VIVA EXPLANATION – MODEL USED",
        "The model is a custom CNN classifier trained for three classes: Real, AI Manipulated, and Manually Morphed. The CNN uses convolution, activation, pooling, dense, and softmax layers. It outputs class probabilities, and the highest probability becomes the predicted class. The confidence score is then passed to the risk decision engine.",
        "VIVA EXPLANATION – FORENSIC METHODS",
        "The forensic methods include metadata analysis, ELA, noise analysis, color distribution analysis, compression analysis, face detection, face-region consistency, and abnormal face-pixel analysis. These methods help the system detect manipulation even when metadata is missing or model confidence is not enough.",
        "VIVA EXPLANATION – BLOCK AND ALLOW CONDITION",
        "The final decision uses only Low Risk and High Risk. If the final risk score is below 35, the post is allowed. If the final risk score is 35 or above, or if a strong morph rule is triggered, the post is blocked before publishing. This avoids the delay of manual review.",
        "ALGORITHM – ABNORMAL FACE PIXEL DETECTION",
        "Step 1: Detect face using OpenCV Haar Cascade. Step 2: Crop the inner face region. Step 3: Divide the face into small blocks. Step 4: Calculate dark pixel ratio, bright pixel ratio, block color mean, and texture standard deviation. Step 5: Detect flat patches, saturated patches, and color outliers. Step 6: Combine scores into an abnormal pixel score. Step 7: Use the score as evidence in the decision engine.",
        "ALGORITHM – FACE REGION CONSISTENCY",
        "Step 1: Detect the face region. Step 2: Divide the face into upper face, middle face, jaw region, and lower face. Step 3: Convert the face to LAB color space. Step 4: Calculate color mean, texture, and noise for each region. Step 5: Compare jaw and lower-face regions with upper and middle regions. Step 6: Generate face-region score. Step 7: Use this score as supporting evidence for morph detection.",
        "ALGORITHM – MULTI-FACE MORPH RULE",
        "If two or more faces are detected, the system checks whether one face has strong mismatch evidence. If face-region score, color score, compression score, texture score, or abnormal pixel score are suspicious together, the image is blocked as a possible face morph or comparison image.",
        "ALGORITHM – SINGLE-FACE MORPH RULE",
        "If only one face is detected and the CNN model predicts Real with low confidence, the system checks abnormal face-pixel score and face color mismatch. If both are suspicious and ELA or face-region score is near the threshold, the system blocks the image as a possible AI-morphed portrait.",
        "DETAILED DATASET PREPARATION",
        "The dataset preparation stage is very important because the quality of the trained model depends directly on the quality of images used for training. The dataset is divided into three main folders: Real, AI Manipulated, and Manually Morphed. The Real folder contains normal human images, ordinary social media photos, and images with natural lighting or compression. The AI Manipulated folder contains real images changed by AI-based face editing, enhancement, morphing, or face swap tools. The Manually Morphed folder contains images edited using manual tools such as Photoshop, clone stamp, copy-paste editing, local recoloring, and region blending.",
        "The project allows the use of open-source datasets for training images, but it does not use an open-source detection model. This means the dataset may be collected and organized from allowed sources, but the classifier itself is trained by the project. This satisfies the requirement that no ready-made AI detection model or external detection API is used. The trained model belongs to the project pipeline and is saved locally as a TensorFlow H5 file.",
        "Before training, all images are checked for valid formats such as PNG, JPG, JPEG, BMP, and TIFF. Invalid files are removed to prevent training errors. Images are resized to 224 x 224 pixels because the CNN model expects a fixed input size. Pixel values are normalized between 0 and 1 so that training becomes stable. Data augmentation is applied to improve the model's ability to handle real-world images with different brightness, blur, and camera conditions.",
        "The dataset split is normally divided into training, validation, and testing sets. Training data is used to learn model parameters. Validation data is used during training to monitor overfitting. Testing data is used after training to estimate final performance. This separation is important because testing on the same images used for training would give an unrealistic accuracy result.",
        "DETAILED FRONTEND MODULE",
        "The frontend module is designed like a simple social media platform. It begins with a sign-in page so that the user experience starts like a real platform. After sign-in, the user sees the feed page. The feed page does not show every uploaded image. It shows only images that passed the pre-upload safety check. This is the main difference between a normal image gallery and the proposed ForenShield platform.",
        "The upload page allows the user to select an image file, preview the image, and submit it for analysis. The selected image is not directly published. The frontend first calls the upload API and then calls the analysis API. After analysis is complete, the frontend navigates to the result page. The result page displays the classification, confidence score, risk score, action taken, reasons, original image, heatmap, and detailed forensic JSON.",
        "The settings and profile features make the project look like a real social media system. Dark mode is included as a user preference. The profile page displays user details and post count. The menu provides navigation between feed, upload, profile, settings, and other pages. These features help demonstrate that the forensic system can be integrated into a normal social platform workflow.",
        "DETAILED BACKEND MODULE",
        "The backend module is implemented using Flask because Flask is lightweight, Python-based, and easy to integrate with TensorFlow and OpenCV. The backend serves both frontend files and REST API endpoints. Important APIs include upload, analyze, result retrieval, admin login, admin dashboard, and health check. The backend is responsible for connecting all project modules together.",
        "The upload API receives the image file from the frontend. It validates whether the file is present and whether its extension is allowed. The file name is secured using Werkzeug utilities to avoid unsafe file paths. A timestamp is added to the filename so that uploaded images do not overwrite each other. The image is then saved in the uploads folder and validated as an actual image file.",
        "The analysis API is the most important backend endpoint. It receives the uploaded filename, finds the image path, extracts metadata, performs forensic analysis, runs CNN model prediction, calculates the risk score, generates reasons, creates heatmap information, and stores the complete result in the database. The API finally returns JSON containing analysis ID, classification, confidence, risk score, risk level, action, and reasons.",
        "DETAILED METADATA ANALYSIS",
        "Metadata analysis is useful because some image editing tools leave software traces in EXIF fields. A camera image may contain timestamp, camera model, GPS information, orientation, and other details. If software such as Photoshop is found, it can be treated as supporting evidence. However, metadata is not reliable as final proof because many images lose metadata when shared through social media or saved as screenshots.",
        "The project therefore treats missing metadata carefully. If metadata is missing, the system does not automatically block the post. Instead, missing metadata adds only a small supporting penalty. The main decision still depends on model prediction and pixel-level forensic evidence. This design prevents normal screenshots and compressed images from being wrongly blocked.",
        "DETAILED ERROR LEVEL ANALYSIS",
        "Error Level Analysis is based on the idea that different parts of an image may have different compression histories. The image is recompressed at a known quality level and compared with the original. If a region was edited, pasted, or saved separately, its error level may differ from the surrounding region. In ForenShield, the ELA score is calculated and used as one component of the forensic score.",
        "ELA is helpful but not perfect. It works better for JPEG images than for some PNG images. It can also be affected by image quality, resizing, and compression history. Therefore, the project does not use ELA alone. It is combined with noise analysis, compression analysis, face analysis, abnormal pixel analysis, and model prediction.",
        "DETAILED NOISE ANALYSIS",
        "Noise consistency analysis checks whether image regions share similar noise patterns. A natural photo usually has consistent sensor noise and compression noise. When a face or object is pasted from another image, the pasted region may have different noise statistics. The project calculates local variance and edge response to identify inconsistent noise areas.",
        "Noise inconsistency is especially useful for manually morphed images and copy-paste edits. If a face region has a different noise pattern from the rest of the image, the risk score can increase. However, noise can also change because of lighting, blur, and camera focus, so it is treated as supporting evidence rather than final proof.",
        "DETAILED COMPRESSION ANALYSIS",
        "Compression analysis checks whether all regions of the image show similar compression behavior. JPEG compression divides images into blocks and stores frequency information. If an edited region is inserted from another source, its compression pattern may be different from the original image. The project calculates block-level DCT energy to estimate compression consistency.",
        "Compression inconsistency helps detect splicing, face replacement, pasted regions, and repeated editing. In the risk engine, compression score contributes to the forensic score. A high compression score is more meaningful when it appears together with model manipulation confidence or face-region mismatch.",
        "DETAILED FACE DETECTION MODULE",
        "Face detection is a key part of the project because most harmful manipulated social media images involve human faces. The system uses OpenCV Haar Cascade to detect faces and return bounding boxes. Each face box contains x position, y position, width, height, and area. The face count is stored in the forensic result and used by multi-face decision rules.",
        "If multiple faces are detected, the system does not assume the image is harmful. Normal group photos should still be allowed. The multi-face morph rule is triggered only when face-region mismatch, color score, texture score, compression score, or abnormal pixel score are suspicious together. This prevents ordinary group photos from being blocked unnecessarily.",
        "DETAILED FACE REGION ANALYSIS",
        "Face-region analysis divides the detected face into upper face, middle face, jaw region, and lower face. These regions are compared using LAB color space, texture response, and noise score. LAB color space is useful because it separates lightness from color channels, making skin tone differences easier to study.",
        "A face morph or face swap may create mismatch around the jaw, lower face, cheeks, or skin texture. For example, the lower face may have a different color tone from the upper face. The jaw region may have smoother texture than the forehead. The mouth region may have different noise from the cheeks. These differences are captured by the face-region score.",
        "The system avoids blocking a photo only because face-region color score is high. Natural lighting can make the upper and lower face appear different. Therefore, face-region analysis is used as supporting evidence. It becomes stronger when combined with abnormal pixels, compression issues, low model confidence, or multiple face morph signals.",
        "DETAILED ABNORMAL FACE PIXEL MODULE",
        "The abnormal face-pixel module is one of the important custom algorithms in the project. It detects abnormal pixel behavior specifically inside the face region instead of analyzing the whole image. This is useful because background, clothing, and lighting can create many unrelated variations. By focusing on the face, the algorithm becomes more relevant for AI morph and manual face edit detection.",
        "The algorithm crops the inner face region to reduce hair and background influence. The cropped face is divided into small blocks. For each block, the system calculates mean color, grayscale standard deviation, dark pixel ratio, bright pixel ratio, saturation, and color z-score. A block may be marked suspicious if it is too flat, too saturated, or a color outlier compared with other face blocks.",
        "Flat patches can indicate AI smoothing or manual retouching. Color outliers can indicate local editing or blending artifacts. Bright or dark pixel ratios may reveal unnatural regions. The final abnormal pixel score combines abnormal block ratio, saturation score, and maximum color z-score. This score is stored in the forensic result and used in risk decision rules.",
        "DETAILED SINGLE-FACE MORPH DETECTION",
        "Some AI-morphed portraits contain only one face and look very realistic. In such cases, the CNN model may sometimes predict Real with low confidence. To handle this, ForenShield includes a single-face morph rule. If exactly one face is detected, the model confidence is low, abnormal face-pixel score is suspicious, and face color mismatch is present, the image can be blocked.",
        "This rule was added because some AI-morphed images were passing as Low Risk when every individual forensic score was slightly below a hard threshold. Instead of depending on one score, the rule uses combined weak evidence. This improves detection of subtle AI face morphs while still allowing normal photos that do not show abnormal pixels.",
        "DETAILED MULTI-FACE MORPH DETECTION",
        "Multi-face images may include comparison layouts, face swap demonstrations, or images where one person's face is blended with another. The CNN may classify the full image as Real because it contains real face regions. For this reason, the project includes a multi-face morph rule. If two or more faces are detected and strong mismatch evidence is present, the system blocks the image.",
        "The multi-face rule checks face-region score, color score, texture score, compression score, and abnormal pixel score. It is designed to catch images where one face differs strongly from the others or where a central pasted face appears inside a comparison image. This rule improves the system's ability to detect morph examples used for identity manipulation.",
        "DETAILED RISK DECISION ENGINE",
        "The risk decision engine combines all signals into a final decision. The final system uses only two risk levels: Low and High. Low Risk means the image is allowed. High Risk means the image is blocked. Medium Risk was removed because manual review takes time and the project objective is fast pre-upload prevention.",
        "The risk score includes weighted contributions from ELA, noise, color, abnormal pixels, compression, and face-region score. Metadata penalty is added only when editing software is found or metadata is missing. Model prediction confidence is considered strongly when the predicted class is AI Manipulated or Manually Morphed. Special rules handle single-face AI morphs and multi-face morphs.",
        "If risk score is below 35, the post is allowed. If risk score is 35 or above, the post is blocked. Some strong morph rules directly raise the score to a high-risk value. This makes the decision understandable and easy to explain in viva: the system either allows safe images or blocks harmful manipulated images before posting.",
        "DETAILED DATABASE STORAGE",
        "Every analysis result is stored for admin monitoring and future reference. The record includes filename, upload timestamp, classification, confidence score, risk score, risk level, action taken, file path, metadata, forensic analysis, analysis details, reasons, and heatmap. This complete record makes the system transparent because the decision can be inspected later.",
        "MongoDB is suitable for this project because forensic results are nested and may contain different fields for different images. For example, one record may contain face boxes and abnormal blocks, while another may contain only metadata and general scores. MongoDB's flexible document structure supports this type of storage. Local JSON fallback is also useful for development when MongoDB is not running.",
        "DETAILED ADMIN DASHBOARD",
        "The admin dashboard summarizes the uploaded image analysis records. It displays total uploads, number of real images, number of AI manipulated images, number of manually morphed images, low-risk count, high-risk count, and recent analysis records. Chart.js is used to create visual charts for classification and risk distribution.",
        "The dashboard helps the administrator understand how the platform is being used. If many images are blocked, the admin can inspect recent records and reasons. If too many normal images are blocked, thresholds can be tuned. This supports continuous improvement of the system.",
        "DETAILED TESTING STRATEGY",
        "Testing was performed with different categories of images. Normal social media photos were used to confirm that ordinary images are allowed. Lightly edited images with color correction or filters were tested to ensure that harmless edits are not blocked. AI-morphed portraits were tested to confirm single-face morph detection. Multi-face morph comparison images were tested to confirm that multiple face manipulation cases are blocked.",
        "Each test was performed through the frontend whenever possible. This ensures that upload, analysis, result display, feed update, database storage, and dashboard update all work together. Backend functions were also tested directly when tuning risk rules. This combination of end-to-end testing and function-level testing improves confidence in the final system.",
        "DETAILED RESULT EXPLANATION",
        "The result page is important because users should know why their post was blocked. The system provides reasons such as abnormal face-pixel signs, face-region mismatch, noise inconsistency, compression inconsistency, missing metadata, editing software traces, or strong model manipulation confidence. This explanation makes the project more transparent than a black-box block decision.",
        "For allowed images, the result page states that no strong manipulation evidence was found. For blocked images, the result page explains that the image appears harmful or manipulated. This helps users understand that the platform is not randomly rejecting posts, but making a decision based on model and forensic evidence.",
        "DETAILED SECURITY AND ETHICAL CONSIDERATIONS",
        "The project deals with images of people, so ethical handling is important. The system should be used to improve safety, not to unfairly judge users. It should avoid blocking normal edits unless stronger evidence exists. It should also avoid exposing private metadata unnecessarily. In the project implementation, metadata is used for analysis and stored only as part of the analysis record.",
        "The system is not a final legal authority. It is a technical screening tool. In a real production system, blocked images might still be appealable. For this mini project, the direct block decision demonstrates prevention, but future versions can include admin feedback and appeal workflows for more fairness.",
        "DETAILED FUTURE WORK",
        "Future versions can improve face detection by using MediaPipe, RetinaFace, or MTCNN instead of Haar Cascade. These detectors can handle side faces, small faces, and difficult lighting better. Better face detection would improve both single-face and multi-face morph analysis.",
        "The model can also be improved with a larger and more balanced dataset. More real-world examples of AI manipulation and manual morphing would help the CNN learn better features. Dataset diversity should include different ages, skin tones, lighting conditions, image qualities, and editing styles.",
        "Another future enhancement is video support. A video can be split into frames, and the image forensic pipeline can be applied frame by frame. Temporal consistency checks can also be added to detect flickering face artifacts or inconsistent facial features across frames.",
        "Explainable AI can also be added. Grad-CAM or similar visualization methods can show which image regions influenced the CNN prediction. Combining model heatmaps with forensic heatmaps would make the system easier to explain during admin review.",
        "PROJECT MODULE – HOME AND SIGN-IN PAGE",
        "The home and sign-in page is the first screen of the application. It allows the user to enter the platform before accessing upload and feed features. This page is important because the project is not only a backend detector but a complete social media style system. The sign-in process creates a simple user session and gives the application a realistic workflow.",
        "PROJECT MODULE – FEED PAGE",
        "The feed page represents the public area of the social media platform. Only images that pass pre-upload screening appear in the feed. This design clearly demonstrates the difference between allowed and blocked posts. If an image is classified as High Risk, it is not added to the feed, which proves that detection happens before publishing.",
        "PROJECT MODULE – UPLOAD PAGE",
        "The upload page is the main user input point. It allows the user to select an image and preview it before submission. After selection, the frontend sends the image to the backend. The upload flow is intentionally separated from the final posting action because the backend must analyze the image before it is shown publicly.",
        "PROJECT MODULE – RESULT PAGE",
        "The result page displays the output of the detection system. It shows whether the post was allowed or blocked, the classification label, confidence score, risk score, reasons, image preview, heatmap, metadata, and forensic analysis details. This page is useful for demonstration because it proves that the system is explainable and not simply returning a hidden decision.",
        "PROJECT MODULE – ADMIN DASHBOARD",
        "The admin dashboard provides a monitoring interface for the platform owner. It displays total uploads, classification distribution, risk distribution, and recent analysis records. This helps the admin understand how many images are being allowed or blocked. The dashboard also makes the project look complete from an administrative perspective.",
        "API ENDPOINT – POST /api/upload",
        "The upload API receives the image file before posting. It checks whether the file exists, whether the filename is valid, whether the extension is allowed, and whether the saved file is a valid image. This prevents invalid files from entering the analysis pipeline. After saving, the API returns the filename to the frontend.",
        "API ENDPOINT – POST /api/analyze",
        "The analyze API is the core of the project. It takes the uploaded filename, loads the file path, extracts metadata, performs forensic analysis, runs the CNN model, calculates risk, builds reasons, creates a heatmap reference, stores the record, and returns the final decision. This endpoint connects the entire project together.",
        "API ENDPOINT – GET /api/results/<analysis_id>",
        "The result API retrieves the saved analysis record using the analysis ID. The frontend result page uses this endpoint to display the complete analysis. This separation is useful because the upload and analysis process can finish first, and the user can open the result page later using the stored ID.",
        "API ENDPOINT – GET /api/admin/dashboard",
        "The dashboard API reads all analysis records and calculates summary statistics. It counts total uploads, real images, AI manipulated images, manually morphed images, low-risk images, and high-risk images. It also returns recent analysis records. The frontend uses this data to build charts and tables.",
        "HEATMAP GENERATION",
        "The heatmap is used to visually support the forensic result. It helps highlight suspicious image regions or display analysis output near the uploaded image. In a more advanced version, heatmaps can be generated from model attention or forensic block scores. In the current project, the heatmap is used as a visual explanation component in the result page.",
        "WHY METADATA ALONE IS NOT ENOUGH",
        "Metadata can be useful, but it cannot be trusted alone. Many social media platforms remove metadata automatically. Screenshots usually do not contain camera EXIF data. Some editing tools may also remove software traces. Therefore, a metadata-only detector would produce many incorrect decisions. ForenShield uses metadata only as supporting evidence.",
        "WHY MODEL ALONE IS NOT ENOUGH",
        "The CNN model learns from training data, but it may still misclassify difficult images. Some AI-morphed images look realistic and may be predicted as Real with low confidence. Some normal images may be predicted as Manually Morphed because of lighting or blur. For this reason, the project combines model prediction with forensic algorithms and risk rules.",
        "WHY FORENSIC COMBINATION IS USED",
        "A combined forensic approach is more reliable than a single check. ELA may be weak for some PNG images. Metadata may be missing. Noise may be affected by blur. Face-region color may change because of lighting. However, when several weak signals appear together, they become stronger evidence. The risk engine is designed around this combined evidence principle.",
        "MODEL TRAINING LIMITATION",
        "The trained CNN model depends on the available dataset. If the dataset is small or not diverse, the model may not generalize well to every real-world image. Therefore, the project includes forensic rules to support the model. In future work, the model should be retrained with more examples of real social media photos, AI morphs, face swaps, and manual edits.",
        "FALSE POSITIVE HANDLING",
        "A false positive occurs when a normal image is wrongly blocked. The project reduces false positives by not blocking normal face color differences alone. Simple filters, brightness changes, and lighting mismatch are allowed when abnormal face pixels, compression problems, strong model confidence, or other harmful signs are not present.",
        "FALSE NEGATIVE HANDLING",
        "A false negative occurs when a manipulated image is allowed. During testing, some AI-morphed images initially passed as Real. To handle this, additional rules were added for single-face morphs and multi-face morph comparison images. These rules use combined forensic evidence to catch cases where the model alone is not enough.",
        "EXAM DEMONSTRATION FLOW",
        "During demonstration, the project can be explained by first opening the sign-in page, then showing the feed page, then uploading a normal image. The normal image should be allowed and appear in the feed. Next, an AI-morphed image should be uploaded. The system should block it and show the reason on the result page. Finally, the admin dashboard can be opened to show updated counts and records.",
        "PROJECT CONTRIBUTION",
        "The main contribution of the project is the integration of pre-upload social media workflow with image forensic analysis and a custom CNN classifier. The project is not only a model training task. It is an end-to-end system with frontend, backend, database, model, forensic algorithms, decision rules, user explanation, and admin monitoring.",
        "SUMMARY OF FINAL SYSTEM",
        "The final system allows normal real images, allows harmless filters and light edits, blocks harmful AI-morphed images, blocks manually morphed images, handles missing metadata, stores all results, and explains the decision. This makes ForenShield a complete mini project suitable for demonstrating applied machine learning, computer vision, web development, and database integration.",
    ]
    for text in details:
        insert_before(ref, text)

doc.save(OUT)
print(OUT)
