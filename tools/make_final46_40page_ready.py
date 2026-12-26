from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

SRC = Path(r"C:\Users\sanka\OneDrive\Documents\final46_IMPLEMENTATION_EXPANDED.docx")
OUT = Path(r"C:\Users\sanka\OneDrive\Documents\final46_40_PAGE_READY.docx")
RESULT_FLOW = Path(r"C:\forensic\docs\report_assets\result_explanation_flow.png")


def fmt_run(run, size=12):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)


def fmt_para(p):
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for r in p.runs:
        fmt_run(r)


def insert_after(paragraph, text=None, bold=False, image=None, caption=None):
    current = paragraph
    if image is not None:
        new_p = deepcopy(current._p)
        current._p.addnext(new_p)
        for p in current._parent.paragraphs:
            if p._p is new_p:
                imgp = p
                break
        else:
            return current
        imgp.clear()
        imgp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = imgp.add_run()
        run.add_picture(str(image), width=Inches(5.9))
        current = imgp
        if caption:
            current = insert_after(current, caption, bold=True)
        return current

    new_p = deepcopy(current._p)
    current._p.addnext(new_p)
    target = None
    for p in current._parent.paragraphs:
        if p._p is new_p:
            target = p
            break
    if target is None:
        return current
    target.clear()
    target.style = current.style
    target.alignment = current.alignment or WD_ALIGN_PARAGRAPH.JUSTIFY
    target.paragraph_format.line_spacing = current.paragraph_format.line_spacing or 1.5
    target.paragraph_format.line_spacing_rule = current.paragraph_format.line_spacing_rule or WD_LINE_SPACING.ONE_POINT_FIVE
    r = target.add_run(text or "")
    r.bold = bold
    fmt_run(r)
    fmt_para(target)
    return target


def add_after_start(doc, start, paragraphs):
    for p in doc.paragraphs:
        if p.text.strip().startswith(start):
            cur = p
            for item in paragraphs:
                if isinstance(item, tuple) and item[0] == "image":
                    cur = insert_after(cur, image=item[1], caption=item[2])
                else:
                    text, bold = item if isinstance(item, tuple) else (item, False)
                    cur = insert_after(cur, text, bold=bold)
            return True
    return False


doc = Document(SRC)

add_after_start(doc, "With the rapid proliferation", [
    "In the proposed project, the social media upload process is treated as a security-sensitive operation. The image selected by the user is not immediately published. Instead, it is passed through a screening pipeline that checks whether the image is normal, AI manipulated, or manually morphed. This makes the project different from an ordinary image upload website.",
    "The project is useful because manipulation tools are now easily available to common users. A person can change skin texture, jaw shape, facial identity, lighting, or expressions using mobile apps and AI tools. If these images are uploaded without checking, they can create identity misuse and misinformation. ForenShield tries to reduce this risk by checking the image before publishing.",
])

add_after_start(doc, "Traditional content moderation systems", [
    "The main weakness of post-upload moderation is time delay. Even if a platform removes a harmful image later, the image may already be copied or shared. Pre-upload checking helps prevent this initial exposure. ForenShield follows this preventive design by allowing only low-risk images to enter the feed.",
    "The system also improves user transparency. If a post is blocked, the user is not given a silent rejection. The result page shows whether the decision was influenced by model prediction, abnormal face pixels, face-region mismatch, compression inconsistency, or missing metadata.",
])

add_after_start(doc, "The problem is to detect harmful manipulation", [
    "A major difficulty is that the system must not block every edited photo. Social media users commonly use filters, brightness correction, cropping, and basic retouching. These actions are not always harmful. Therefore, the system needs a balanced decision engine that blocks harmful manipulation but allows normal social media edits.",
    "Another difficulty is that images may have missing metadata. Many screenshots and downloaded images do not contain camera model, timestamp, or GPS data. For this reason, the project relies more on pixel-level forensic evidence and model prediction than on metadata alone.",
])

add_after_start(doc, "ForenShield is a multi-module", [
    "The system includes two major users: the platform user and the admin. The platform user signs in, uploads an image, receives the allow or block result, and sees only allowed posts in the feed. The admin logs into the dashboard to monitor upload statistics, classification counts, risk distribution, and recent analysis records.",
    "The system actor performs the internal analysis tasks. It validates the uploaded image, extracts metadata, performs forensic checks, runs the CNN model, calculates risk, generates reasons, stores results, and returns the final output to the frontend.",
])

add_after_start(doc, "The system architecture diagram represents", [
    "The architecture is organized into user layer, frontend layer, backend layer, AI and forensic layer, database layer, and output layer. This layered structure makes the system easier to understand. Each layer has a separate responsibility and communicates with the next layer through defined requests and responses.",
    "The frontend layer is responsible for interaction. The backend layer is responsible for processing. The AI and forensic layer is responsible for detection. The database layer is responsible for storing results. The output layer is responsible for showing allowed posts, blocked messages, reasons, charts, and reports.",
])

add_after_start(doc, "The database schema represents", [
    "The database schema is designed around the images_analysis collection. Each uploaded image creates one analysis document. This document contains top-level fields such as filename, upload timestamp, classification, confidence score, risk score, risk level, action taken, and heatmap path.",
    "The record also stores nested objects. The metadata object stores EXIF, GPS, camera, software, and consistency details. The forensic_analysis object stores ELA, noise, color, compression, face detection, face-region, and abnormal-pixel results. The reasons array stores user-readable explanation messages.",
])

add_after_start(doc, "The sign-in sequence diagram illustrates", [
    "In the sign-in sequence, the user opens the application and enters a display name. The frontend stores the session locally and opens the feed page. This simple sign-in process is enough for a mini project because the main focus is image analysis and pre-upload prevention rather than complex authentication.",
    "After sign-in, the user can access the feed, upload page, profile, and settings. The feed is controlled by the analysis result. Only allowed images are displayed, which proves that the pre-upload detection logic is connected with the social media interface.",
])

add_after_start(doc, "The upload and analyze sequence diagram illustrates", [
    "The upload and analysis sequence is the core workflow of the application. The user selects an image and the upload page sends it to the Flask upload API. The API validates and stores the file, then returns the filename. The frontend then calls the analysis API with that filename.",
    "The analysis API runs metadata extraction, forensic analysis, CNN prediction, risk decision, result storage, and reason generation. After this process, the result page displays the final output. This sequence confirms that no image is posted before analysis is complete.",
])

add_after_start(doc, "The frontend contains sign-in", [
    "The user interface design is intentionally similar to a social media platform. This helps viewers understand the real use case of the project. A user should feel that they are uploading a post, not only testing a file in a laboratory tool. This makes the project practical and demonstration-friendly.",
    "The result page is an important part of the user interface because it explains the decision. For an allowed image, the page communicates that no strong manipulation evidence was found. For a blocked image, the page lists the reasons so that the decision is understandable.",
])

add_after_start(doc, "The system implementation phase involved", [
    "The implementation is divided into frontend implementation, backend implementation, model implementation, forensic implementation, risk decision implementation, database implementation, and dashboard implementation. This separation makes the project maintainable and easy to explain in viva.",
    "The complete implementation uses internal APIs only. The system does not call external AI detection websites or third-party detection services. The model and forensic algorithms run inside the local Flask backend, which satisfies the project requirement of using an own model and own detection logic.",
])

add_after_start(doc, "The CNN model was trained using image datasets", [
    "The dataset structure is important for model training. Images are placed into separate folders according to class. The training pipeline reads these folders and automatically assigns class labels. This folder-based organization is simple, clear, and suitable for a mini project.",
    "The training process uses augmentation to reduce overfitting. Augmentation is important because social media images may appear with different lighting, blur, compression, and orientation. By seeing modified versions during training, the model becomes more stable during testing.",
])

add_after_start(doc, "The most important forensic features", [
    "Abnormal face pixels are treated as one of the strongest supporting features because AI face editing and manual retouching often create unusually smooth or inconsistent skin regions. Face-region mismatch is also important because morphing often affects the jaw, lower face, or cheek area.",
    "Compression inconsistency and noise inconsistency are useful for detecting manually pasted or edited parts. Metadata is useful only as a supporting feature. The decision engine combines these features instead of depending on a single value.",
])

add_after_start(doc, "The CNN classifier was evaluated", [
    "Evaluation is performed using training, validation, and testing splits. The training split is used to learn model weights, the validation split is used to monitor learning during training, and the test split is used to estimate final performance. This avoids reporting accuracy only on images already seen by the model.",
    "In the project, model accuracy is not the only success factor. The final application also depends on forensic checks and risk rules. Even if the model confidence is low or uncertain, the forensic modules can help identify suspicious images.",
])

add_after_start(doc, "The Result Explanation Module generates", [
    ("image", RESULT_FLOW, "Figure 5.2: Result Explanation Module Flow"),
    "The explanation module improves trust in the system. A user can understand whether the post was blocked because of abnormal face pixels, face-region mismatch, compression inconsistency, model confidence, or metadata issues. This makes the system more transparent than a simple black-box classifier.",
    "The generated reason list is also useful for admin monitoring. When the admin checks recent analysis records, the reasons help identify why certain posts were blocked and whether the decision rules need future tuning.",
])

add_after_start(doc, "Pre-upload detection prevents harmful images", [
    "The major advantage of the system is prevention. Harmful manipulated images are stopped before entering the platform. This reduces the possibility of fast sharing, identity misuse, and misinformation.",
    "Another advantage is explainability. The system does not only show a classification label. It explains the decision using model and forensic evidence, which makes the project stronger for academic evaluation.",
])

add_after_start(doc, "Accuracy depends on the quality", [
    "The main limitation is that the model performance depends on dataset quality. If the training data does not contain enough examples of different morphing styles, lighting conditions, and face types, the model may make mistakes. This can be improved by collecting a larger and more balanced dataset.",
    "Another limitation is face detection. Haar Cascade works for many frontal faces but may miss side faces, small faces, or heavily blurred faces. Future versions can use MediaPipe, RetinaFace, or MTCNN for better face localization.",
])

add_after_start(doc, "Use advanced face detectors", [
    "A future enhancement is to add admin feedback. If an admin identifies a wrong decision, the feedback can be stored and used later to improve thresholds or retrain the model. This would make the system adaptive over time.",
    "Another future enhancement is video analysis. A video can be divided into frames, and the image analysis pipeline can be applied to selected frames. Additional temporal checks can detect inconsistent face movement or flickering artifacts.",
])

# Add the new figure to the list of figures if the table exists.
if len(doc.tables) > 1:
    fig_table = doc.tables[1]
    row = fig_table.add_row()
    values = ["Fig 5.2", "Result Explanation Module Flow", "Chapter V", "Implementation"]
    for cell, value in zip(row.cells, values):
        cell.text = value
        for p in cell.paragraphs:
            for r in p.runs:
                fmt_run(r, 11)

doc.save(OUT)
print(OUT)
