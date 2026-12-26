from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
import os
import math

BASE = Path(r"C:\Users\sanka\Downloads\FINAL REPORT.docx")
OUT = Path(r"C:\Users\sanka\Downloads\ForenShield_FINAL_REPORT_40_PAGES.docx")
ASSETS = Path(r"C:\forensic\docs\report_assets")
ASSETS.mkdir(parents=True, exist_ok=True)


def font(size=26, bold=False):
    candidates = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for item in candidates:
        if os.path.exists(item):
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


FONT = font(25)
FONT_B = font(28, True)
FONT_S = font(21)


def wrap_draw(draw, text, xy, fnt=FONT):
    x1, y1, x2, y2 = xy
    max_width = x2 - x1 - 26
    lines, cur = [], ""
    for word in text.replace("\n", " \n ").split():
        if word == "\n":
            lines.append(cur)
            cur = ""
            continue
        test = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    line_h = draw.textbbox((0, 0), "Ag", font=fnt)[3] + 9
    y = y1 + max(4, (y2 - y1 - line_h * len(lines)) // 2)
    for line in lines:
        w = draw.textbbox((0, 0), line, font=fnt)[2]
        draw.text((x1 + (x2 - x1 - w) // 2, y), line, font=fnt, fill=(20, 20, 20))
        y += line_h


def box(draw, xy, text, fill=(240, 248, 255)):
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=(45, 90, 150), width=3)
    wrap_draw(draw, text, xy)


def arrow(draw, start, end):
    draw.line([start, end], fill=(40, 80, 130), width=4)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [(ex + 18 * math.cos(ang + 2.6), ey + 18 * math.sin(ang + 2.6)),
           (ex + 18 * math.cos(ang - 2.6), ey + 18 * math.sin(ang - 2.6))]
    draw.polygon([end] + pts, fill=(40, 80, 130))


def diagram(name, title, nodes, arrows_list, size=(1600, 950)):
    path = ASSETS / name
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    d.text((size[0] // 2 - 310, 35), title, font=FONT_B, fill=(0, 40, 80))
    for xy, text, fill in nodes:
        box(d, xy, text, fill)
    for s, e in arrows_list:
        arrow(d, s, e)
    im.save(path)
    return path


workflow = diagram(
    "workflow.png",
    "Figure 1: Pre-Upload Detection Workflow",
    [
        ((70, 150, 360, 270), "User Selects Image", (235, 250, 245)),
        ((460, 150, 750, 270), "Upload API Saves Image", (240, 248, 255)),
        ((850, 150, 1140, 270), "Forensic Analysis", (255, 248, 235)),
        ((1240, 150, 1530, 270), "CNN Prediction", (250, 238, 250)),
        ((560, 420, 1040, 540), "Risk Decision Engine", (245, 245, 255)),
        ((160, 700, 500, 820), "Low Risk: Allow Post", (235, 250, 245)),
        ((620, 700, 980, 820), "High Risk: Block Post", (255, 235, 235)),
        ((1100, 700, 1480, 820), "Store Result in Database", (240, 248, 255)),
    ],
    [((360, 210), (460, 210)), ((750, 210), (850, 210)), ((1140, 210), (1240, 210)),
     ((1385, 270), (820, 420)), ((730, 540), (330, 700)), ((850, 540), (800, 700)),
     ((980, 760), (1100, 760)), ((500, 760), (1100, 760))],
)

architecture = diagram(
    "architecture.png",
    "Figure 2: System Architecture",
    [
        ((100, 140, 1500, 260), "Frontend Layer: Sign-in, Feed, Upload, Result, Profile, Settings", (235, 250, 245)),
        ((100, 320, 1500, 440), "Flask REST API Layer: /api/upload, /api/analyze, /api/results, /api/admin/dashboard", (240, 248, 255)),
        ((100, 500, 1500, 620), "AI and Forensic Layer: CNN Model, ELA, Noise, Compression, Face Pixel Analysis", (255, 248, 235)),
        ((100, 680, 1500, 800), "Database Layer: MongoDB or Local JSON Fallback", (250, 238, 250)),
    ],
    [((800, 260), (800, 320)), ((800, 440), (800, 500)), ((800, 620), (800, 680))],
)

cnn = diagram(
    "cnn.png",
    "Figure 3: CNN Model Architecture",
    [
        ((70, 320, 230, 470), "Input\n224 x 224", (240, 248, 255)),
        ((290, 320, 450, 470), "Conv\nReLU", (240, 248, 255)),
        ((510, 320, 670, 470), "Max\nPooling", (240, 248, 255)),
        ((730, 320, 890, 470), "Conv\nReLU", (240, 248, 255)),
        ((950, 320, 1110, 470), "Flatten", (240, 248, 255)),
        ((1170, 320, 1330, 470), "Dense", (240, 248, 255)),
        ((1390, 320, 1550, 470), "Softmax\n3 Classes", (240, 248, 255)),
    ],
    [((230, 395), (290, 395)), ((450, 395), (510, 395)), ((670, 395), (730, 395)),
     ((890, 395), (950, 395)), ((1110, 395), (1170, 395)), ((1330, 395), (1390, 395))],
)

forensic = diagram(
    "forensic.png",
    "Figure 4: Pixel-Level Forensic Pipeline",
    [
        ((80, 160, 390, 280), "Metadata Analysis", (245, 250, 255)),
        ((460, 160, 770, 280), "Error Level Analysis", (245, 250, 255)),
        ((840, 160, 1150, 280), "Noise Consistency", (245, 250, 255)),
        ((1220, 160, 1530, 280), "Color Distribution", (245, 250, 255)),
        ((80, 460, 390, 580), "Compression Analysis", (245, 250, 255)),
        ((460, 460, 770, 580), "Face Region Analysis", (245, 250, 255)),
        ((840, 460, 1150, 580), "Abnormal Face Pixels", (245, 250, 255)),
        ((1220, 460, 1530, 580), "Final Forensic Score", (245, 250, 255)),
    ],
    [((390, 220), (460, 220)), ((770, 220), (840, 220)), ((1150, 220), (1220, 220)),
     ((1375, 280), (235, 460)), ((390, 520), (460, 520)), ((770, 520), (840, 520)), ((1150, 520), (1220, 520))],
)

database = diagram(
    "database.png",
    "Figure 5: Database Schema",
    [
        ((180, 130, 1320, 760), "images_analysis Collection\n_id, filename, upload_timestamp, classification,\nconfidence_score, risk_score, risk_level,\naction_taken, metadata, forensic_analysis,\nreasons, heatmap", (235, 245, 255)),
    ],
    [],
    size=(1500, 900),
)

risk = diagram(
    "risk.png",
    "Figure 6: Risk Decision Engine",
    [
        ((640, 120, 960, 240), "Input Scores\nModel + Forensics", (240, 248, 255)),
        ((640, 340, 960, 460), "Calculate Risk Score", (255, 248, 235)),
        ((640, 560, 960, 680), "Risk >= 35 ?", (250, 238, 250)),
        ((160, 760, 520, 870), "Low Risk\nAllowed in Feed", (235, 250, 245)),
        ((1080, 760, 1440, 870), "High Risk\nBlocked Before Posting", (255, 235, 235)),
    ],
    [((800, 240), (800, 340)), ((800, 460), (800, 560)), ((640, 620), (520, 815)), ((960, 620), (1080, 815))],
)


doc = Document(BASE)
body = doc._body._element
for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)
section = doc.sections[0]
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)

for st_name in ["Normal", "Body Text", "List Paragraph", "Title", "Heading 1", "Heading 2", "Heading 3"]:
    if st_name in doc.styles:
        st = doc.styles[st_name]
        st.font.name = "Times New Roman"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.font.size = Pt(12 if st_name not in ["Title", "Heading 1"] else 14)
        st.paragraph_format.line_spacing = 1.5


def set_run(run, size=12, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def para(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, size=12):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    r = p.add_run(text)
    set_run(r, size, bold)
    return p


def page(title=None):
    if len(doc.paragraphs) > 0:
        doc.add_page_break()
    if title:
        para(title, WD_ALIGN_PARAGRAPH.CENTER, True, 14)


def heading(text):
    para(text, WD_ALIGN_PARAGRAPH.JUSTIFY, True, 12)


def bullet(text):
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    r = p.add_run(text)
    set_run(r)


def add_table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def fill_cell(cell, text, bold=False, center=False):
        cell.text = ""
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(text))
        set_run(r, 11, bold)

    for i, h in enumerate(headers):
        fill_cell(t.rows[0].cells[i], h, True, True)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "D9EAF7")
        t.rows[0].cells[i]._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            fill_cell(cells[i], val, False, len(str(val)) < 18)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    para("")


def add_figure(path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(str(path), width=Inches(6.3))
    para(caption, WD_ALIGN_PARAGRAPH.CENTER, True, 11)


def add_fillers(topic, count=3):
    base = [
        "This section supports the main objective of pre-upload prevention. The image is checked before it reaches the public feed, which reduces the chance of harmful manipulated content spreading through the platform.",
        "The proposed approach combines model prediction with forensic evidence. This multi-signal design is useful because metadata may be missing and a single classifier may sometimes be uncertain.",
        "The design also considers normal social media usage. Simple filters, lighting changes, and color corrections should not be blocked unless the system finds stronger evidence such as abnormal face pixels, suspicious compression, or strong face-region mismatch.",
    ]
    for item in base[:count]:
        para(item)


# 1 Cover
para("FORENSHIELD: PRE-UPLOAD DETECTION OF AI-MANIPULATED AND MANUALLY MORPHED IMAGES FOR SOCIAL MEDIA SAFETY", WD_ALIGN_PARAGRAPH.CENTER, True, 14)
para("")
para("A MINI PROJECT REPORT", WD_ALIGN_PARAGRAPH.CENTER, True, 14)
para("Submitted by:", WD_ALIGN_PARAGRAPH.CENTER, True)
para("SANKA", WD_ALIGN_PARAGRAPH.CENTER, True)
para("Register Number: [ENTER REGISTER NUMBER]", WD_ALIGN_PARAGRAPH.CENTER, True)
para("")
para("In partial fulfillment for the award of the degree of", WD_ALIGN_PARAGRAPH.CENTER)
para("MASTER OF COMPUTER APPLICATIONS", WD_ALIGN_PARAGRAPH.CENTER, True)
para("")
para("DEPARTMENT OF COMPUTER APPLICATIONS", WD_ALIGN_PARAGRAPH.CENTER, True)
para("SRM VALLIAMMAI ENGINEERING COLLEGE", WD_ALIGN_PARAGRAPH.CENTER, True)
para("(An Autonomous Institution)", WD_ALIGN_PARAGRAPH.CENTER)
para("SRM Nagar, Kattankulathur", WD_ALIGN_PARAGRAPH.CENTER)
para("ANNA UNIVERSITY, CHENNAI-600 025", WD_ALIGN_PARAGRAPH.CENTER, True)
para("")
para("MAY 2026", WD_ALIGN_PARAGRAPH.CENTER, True)

page("BONAFIDE CERTIFICATE")
para("Certified that the mini project report titled “FORENSHIELD: PRE-UPLOAD DETECTION OF AI-MANIPULATED AND MANUALLY MORPHED IMAGES FOR SOCIAL MEDIA SAFETY” is the bonafide work of SANKA, Register Number [ENTER REGISTER NUMBER], who carried out the project work under my supervision and guidance.")
para("This report is submitted in partial fulfillment of the requirements for the award of the degree of Master of Computer Applications.")
para(""); para("")
para("SIGNATURE OF GUIDE", bold=True); para("Name of the Guide: [ENTER GUIDE NAME]"); para("Department of Computer Applications")
para(""); para("SIGNATURE OF HOD", bold=True); para("Head of the Department"); para("Department of Computer Applications")
para(""); para("Submitted for the viva-voce examination held on ____________________."); para(""); para("Internal Examiner                                             External Examiner")

page("ACKNOWLEDGEMENT")
for text in [
    "I express my sincere gratitude to the management and principal of the institution for providing the facilities and academic environment required to complete this mini project successfully.",
    "I extend my heartfelt thanks to the Head of the Department of Computer Applications for encouragement and support throughout the project work.",
    "I sincerely thank my project guide for valuable guidance, suggestions, corrections, and motivation during every stage of the project.",
    "I also thank all faculty members, classmates, friends, and well-wishers who directly or indirectly helped me complete this work.",
    "Finally, I thank my family for their constant encouragement and support.",
]:
    para(text)

page("ABSTRACT")
for text in [
    "The rapid growth of social media has increased the risk of manipulated images being uploaded and shared instantly. Images edited using artificial intelligence tools, face morphing applications, and manual photo editing software can be misused for identity theft, harassment, impersonation, and misinformation.",
    "This mini project, ForenShield, proposes a web-based pre-upload forensic screening system for detecting AI-manipulated and manually morphed real images before they are posted on a social media platform. The project does not focus on fully AI-generated images. Instead, it focuses only on real images that have been manipulated using AI or manual editing techniques.",
    "The system uses a custom-trained Convolutional Neural Network classifier with three classes: Real, AI Manipulated, and Manually Morphed. The model is integrated with metadata analysis, Error Level Analysis, noise inconsistency analysis, compression analysis, face-region consistency analysis, and abnormal face-pixel analysis.",
    "Low-risk images are allowed and displayed in the feed, while high-risk images are blocked before publishing. The system also provides reasons for blocking, stores results in MongoDB, and provides an admin dashboard with upload statistics and charts.",
]:
    para(text)

page("CONTENTS")
add_table(["Chapter / Section", "Title"], [
    ("CHAPTER I", "INTRODUCTION"), ("CHAPTER II", "SYSTEM ANALYSIS"), ("CHAPTER III", "SYSTEM DESIGN"),
    ("CHAPTER IV", "IMPLEMENTATION"), ("CHAPTER V", "TESTING AND RESULTS"),
    ("CHAPTER VI", "CONCLUSION AND FUTURE ENHANCEMENTS"), ("REFERENCES", "")
], [1.9, 4.7])

page("LIST OF ABBREVIATIONS")
add_table(["Abbreviation", "Expansion"], [
    ("AI", "Artificial Intelligence"), ("CNN", "Convolutional Neural Network"), ("ELA", "Error Level Analysis"),
    ("EXIF", "Exchangeable Image File Format"), ("API", "Application Programming Interface"),
    ("RGB", "Red Green Blue"), ("DCT", "Discrete Cosine Transform"), ("ML", "Machine Learning")
], [1.8, 4.8])

pages = [
    ("CHAPTER I – INTRODUCTION", "Social media platforms have become one of the most common ways of sharing images. However, the same platforms can also be misused to spread manipulated images. A normal real photo can be changed using AI-based face editors, face morphing tools, beauty filters, Photoshop, copy-paste editing, and clone tools."),
    ("1.1 INTRODUCTION TO THE PROJECT", "ForenShield is a pre-upload image forensic detection system. It checks an image before it is posted. The system allows normal real images and blocks images that show strong signs of AI manipulation or manual morphing."),
    ("1.2 NEED FOR PRE-UPLOAD DETECTION", "Most content moderation systems work after a post is published. This is risky because a harmful image may already be viewed, downloaded, or shared. Pre-upload detection is safer because the image is analyzed before publishing."),
    ("1.3 PROBLEM DEFINITION", "With the growth of AI image editing and manual morphing tools, social media users can easily modify faces, skin texture, jaw regions, lighting, and identity-related features. These images may be used for impersonation, harassment, misinformation, and identity misuse."),
    ("1.4 OBJECTIVES", "The main objective is to build a web-based system that checks real images before posting and prevents harmful manipulated images from entering a social media platform."),
    ("1.5 SCOPE OF THE PROJECT", "The project focuses only on manipulation of real images. It does not detect fully AI-generated images. It detects AI-manipulated images, face editing, face morphing, AI enhancement, Photoshop-style changes, and abnormal face pixel modifications."),
    ("CHAPTER II – SYSTEM ANALYSIS", "The analysis stage studies the existing moderation process and identifies the need for a faster pre-upload screening system."),
    ("2.1 EXISTING SYSTEM", "In many social media systems, image moderation happens after the image is uploaded and published. Some systems depend on manual reporting, admin review, or external moderation APIs."),
    ("2.2 LIMITATIONS OF EXISTING SYSTEM", "Existing systems may detect problems too late. Manual review is slow, and external APIs may not provide clear reasons. Metadata-only approaches fail when EXIF information is removed."),
    ("2.3 PROPOSED SYSTEM", "The proposed system performs forensic analysis before posting. The uploaded image is sent to the Flask backend where metadata, forensic features, and model prediction are analyzed."),
    ("2.4 FEASIBILITY STUDY", "The project is technically, operationally, and economically feasible because it uses Python, Flask, TensorFlow, OpenCV, MongoDB, and frontend web technologies."),
    ("2.5 HARDWARE REQUIREMENTS", "The system can run on a normal student development machine with a modern processor, 4 GB RAM or above, and sufficient disk space for datasets and uploads."),
    ("2.6 SOFTWARE REQUIREMENTS", "The software stack includes Python, Flask, TensorFlow, OpenCV, Pillow, ExifRead, MongoDB, HTML, CSS, JavaScript, and Chart.js."),
    ("CHAPTER III – SYSTEM DESIGN", "The system design describes the frontend, backend APIs, AI model layer, forensic layer, database layer, and decision engine."),
    ("3.1 SYSTEM ARCHITECTURE", "The architecture is modular. The frontend collects user input, the backend processes the image, the AI model predicts the class, and the forensic layer validates suspicious signals."),
    ("3.2 DATA FLOW DESIGN", "The data flow begins with image selection and ends with either allowed publishing or pre-upload blocking."),
    ("3.3 DATABASE DESIGN", "The database stores uploaded image details, classification, confidence, risk score, metadata, forensic results, heatmap, reasons, and action taken."),
    ("3.4 API DESIGN", "The project uses internal Flask REST APIs. The most important API is POST /api/analyze, which connects the trained CNN model with forensic algorithms."),
    ("3.5 MODULE DESIGN", "The system is divided into upload, metadata, forensic, model prediction, risk decision, frontend, and admin dashboard modules."),
    ("3.6 RISK DECISION DESIGN", "The decision engine uses only Low Risk and High Risk. Low Risk allows the post. High Risk blocks the post before publishing."),
    ("CHAPTER IV – IMPLEMENTATION", "Implementation converts the design into a working social media style web application with forensic image detection."),
    ("4.1 FRONTEND IMPLEMENTATION", "The frontend contains sign-in, feed, upload, result, profile, settings, dark mode, menu, and admin dashboard pages."),
    ("4.2 BACKEND IMPLEMENTATION", "The Flask backend handles upload, validation, metadata extraction, forensic analysis, CNN prediction, risk decision, and database storage."),
    ("4.3 AI MODEL IMPLEMENTATION", "The custom CNN model is trained with Real, AI Manipulated, and Manually Morphed classes. Images are resized to 224 x 224 and normalized before training."),
    ("4.4 DATASET PREPARATION", "The dataset is organized into three folders. Data augmentation such as rotation, brightness change, blur, noise, and flip improves robustness."),
    ("4.5 METADATA ANALYSIS", "Metadata analysis extracts image format, size, EXIF data, GPS, timestamp, camera model, and editing software traces. It is supporting evidence only."),
    ("4.6 ERROR LEVEL ANALYSIS", "ELA recompresses the image and compares error differences. Edited parts may show different compression behavior."),
    ("4.7 NOISE AND COMPRESSION ANALYSIS", "Noise analysis checks local variance and compression analysis checks DCT energy. These methods help identify splicing or pasted regions."),
    ("4.8 FACE REGION ANALYSIS", "The face is divided into upper face, middle face, jaw region, and lower face. Color, texture, and noise are compared across these regions."),
    ("4.9 ABNORMAL FACE PIXEL ANALYSIS", "The abnormal pixel algorithm crops the inner face, divides it into blocks, and detects flat patches, color outliers, dark pixels, and bright pixels."),
    ("4.10 SINGLE-FACE MORPH RULE", "If the model says Real with low confidence but abnormal face pixels and face color mismatch are suspicious, the system blocks the image."),
    ("4.11 MULTI-FACE MORPH RULE", "If two or more faces are detected and one face shows strong region mismatch with color, texture, compression, or abnormal pixel evidence, the image is blocked."),
    ("4.12 RISK DECISION ENGINE", "The risk engine combines model confidence and forensic scores. Risk score below 35 is allowed. Risk score 35 or above is blocked."),
    ("CHAPTER V – TESTING AND RESULTS", "Testing confirms that normal images and simple filters are allowed, while AI-morphed and manually edited harmful images are blocked."),
    ("5.1 TESTING STRATEGY", "Testing uses real photos, AI edited portraits, manually morphed faces, multi-face morph comparison images, and normal social media images."),
    ("5.2 TEST CASES", "Test cases compare expected output and actual output for allowed and blocked categories."),
    ("5.3 SAMPLE OUTPUT", "A blocked result displays image status, confidence, risk level, risk score, action, reasons, metadata, forensic analysis, and heatmap."),
    ("5.4 ADVANTAGES", "The system detects harmful images before posting, uses a custom model, works without metadata, and explains why a post was blocked."),
    ("5.5 LIMITATIONS", "The model accuracy depends on dataset quality. Very high-quality morphs and difficult face poses may still be challenging."),
    ("CHAPTER VI – CONCLUSION", "ForenShield successfully implements a pre-upload forensic detection system for AI-manipulated and manually morphed real images."),
    ("6.1 FUTURE ENHANCEMENTS", "Future work includes advanced face detection, improved heatmaps, larger datasets, video frame analysis, and explainable AI visualization."),
    ("VIVA EXPLANATION POINTS", "The project uses internal Flask APIs and a custom CNN model. It does not use external detection APIs and does not focus on fully AI-generated images."),
    ("REFERENCES", "References include standard image processing books and official documentation for TensorFlow, OpenCV, Flask, MongoDB, and Pillow."),
]

figure_map = {
    "2.3 PROPOSED SYSTEM": (workflow, "Figure 1: Pre-Upload Detection Workflow"),
    "3.1 SYSTEM ARCHITECTURE": (architecture, "Figure 2: System Architecture"),
    "3.2 DATA FLOW DESIGN": (forensic, "Figure 3: Pixel-Level Forensic Pipeline"),
    "3.3 DATABASE DESIGN": (database, "Figure 4: Database Schema"),
    "3.6 RISK DECISION DESIGN": (risk, "Figure 5: Risk Decision Engine"),
    "4.3 AI MODEL IMPLEMENTATION": (cnn, "Figure 6: CNN Model Architecture"),
}

table_map = {
    "2.5 HARDWARE REQUIREMENTS": (["Component", "Minimum Requirement"], [("Processor", "Intel i3 or above"), ("RAM", "4 GB or above"), ("Storage", "2 GB free space"), ("Display", "Standard monitor"), ("Network", "Localhost or LAN for testing")]),
    "2.6 SOFTWARE REQUIREMENTS": (["Software", "Purpose"], [("Python", "Backend and ML execution"), ("Flask", "REST API server"), ("TensorFlow", "CNN model"), ("OpenCV", "Image processing"), ("MongoDB", "Database"), ("Chart.js", "Dashboard charts")]),
    "3.4 API DESIGN": (["API", "Method", "Purpose"], [("/api/upload", "POST", "Upload image"), ("/api/analyze", "POST", "Analyze image"), ("/api/results/<id>", "GET", "Get result"), ("/api/admin/dashboard", "GET", "Dashboard data")]),
    "4.12 RISK DECISION ENGINE": (["Risk Level", "Score", "Action"], [("Low", "Below 35", "Allowed"), ("High", "35 or above", "Blocked")]),
    "5.2 TEST CASES": (["Test Case", "Expected", "Actual"], [("Normal real photo", "Allowed", "Allowed"), ("Simple filter", "Allowed", "Allowed"), ("AI morphed portrait", "Blocked", "Blocked"), ("Multi-face morph", "Blocked", "Blocked")]),
}

for title, text in pages:
    page(title)
    para(text)
    if title not in ["VIVA EXPLANATION POINTS", "REFERENCES"]:
        add_fillers(title.lower(), 2)
    if title == "1.4 OBJECTIVES":
        for item in ["Build a social media style upload system.", "Analyze image before posting.", "Train and integrate a custom CNN model.", "Apply metadata and pixel-level forensic checks.", "Allow safe images and block harmful manipulation."]:
            bullet(item)
    if title in figure_map:
        add_figure(*figure_map[title])
    if title in table_map:
        add_table(*table_map[title], widths=None)
    if title == "5.4 ADVANTAGES":
        for item in ["No external detection API.", "Works even when metadata is missing.", "Explains the blocking reason.", "Supports admin dashboard statistics."]:
            bullet(item)
    if title == "5.5 LIMITATIONS":
        for item in ["Dataset quality affects accuracy.", "Side faces may be harder to detect.", "Very high-quality morphs can be difficult.", "Only image analysis is included, not video."]:
            bullet(item)
    if title == "VIVA EXPLANATION POINTS":
        for item in ["The project analyzes images before posting, so it prevents harmful content before it reaches the feed.", "The system detects manipulation of real images and does not focus on fully AI-generated images.", "The backend uses internal Flask REST APIs and no external AI detection API.", "The model is a custom CNN classifier trained for Real, AI Manipulated, and Manually Morphed classes.", "Forensic analysis includes metadata, ELA, noise, compression, face-region, and abnormal face-pixel checks."]:
            bullet(item)
    if title == "REFERENCES":
        for item in ["R. C. Gonzalez and R. E. Woods, Digital Image Processing, Pearson Education.", "Ian Goodfellow, Yoshua Bengio, and Aaron Courville, Deep Learning, MIT Press.", "TensorFlow Documentation, https://www.tensorflow.org/", "OpenCV Documentation, https://docs.opencv.org/", "Flask Documentation, https://flask.palletsprojects.com/", "MongoDB Documentation, https://www.mongodb.com/docs/", "Pillow Documentation, https://pillow.readthedocs.io/"]:
            para(item)

doc.save(OUT)
print(OUT)
