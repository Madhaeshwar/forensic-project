from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
import os

OUT = Path(r"C:\forensic\docs\report_assets")
OUT.mkdir(parents=True, exist_ok=True)


def font(size=28, bold=False):
    paths = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


TITLE = font(38, True)
SUB = font(24, True)
TEXT = font(24)
SMALL = font(20)
TINY = font(17)

NAVY = (20, 42, 79)
BLUE = (62, 116, 190)
CYAN = (218, 238, 252)
GREEN = (223, 245, 230)
YELLOW = (255, 246, 218)
RED = (255, 229, 229)
PURPLE = (240, 232, 255)
GRAY = (245, 247, 250)
LINE = (73, 96, 128)


def new_canvas(title, size=(1800, 1050)):
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, size[0], 92), fill=NAVY)
    d.text((60, 25), title, font=TITLE, fill="white")
    return img, d


def wrap_text(draw, text, width, fnt):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def box(draw, xy, title, body="", fill=CYAN, outline=BLUE, title_fill=NAVY):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=22, fill=fill, outline=outline, width=3)
    draw.rounded_rectangle((x1, y1, x2, y1 + 46), radius=22, fill=outline, outline=outline)
    draw.rectangle((x1, y1 + 24, x2, y1 + 46), fill=outline)
    tw = draw.textbbox((0, 0), title, font=SUB)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 9), title, font=SUB, fill="white")
    if body:
        lines = wrap_text(draw, body, x2 - x1 - 34, TEXT)
        line_h = 31
        total_h = len(lines) * line_h
        yy = y1 + 55 + max(0, (y2 - y1 - 55 - total_h) / 2)
        for line in lines:
            lw = draw.textbbox((0, 0), line, font=TEXT)[2]
            draw.text((x1 + (x2 - x1 - lw) / 2, yy), line, font=TEXT, fill=(25, 25, 25))
            yy += line_h


def arrow(draw, start, end, color=LINE, width=5):
    draw.line((start, end), fill=color, width=width)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 20 * math.cos(ang + 2.55), ey + 20 * math.sin(ang + 2.55)),
        (ex + 20 * math.cos(ang - 2.55), ey + 20 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=color)


def label(draw, text, xy, fnt=SMALL, fill=NAVY):
    draw.text(xy, text, font=fnt, fill=fill)


def workflow():
    img, d = new_canvas("Pre-Upload Image Safety Workflow")
    lanes = [("User", 130, 320, GREEN), ("Frontend", 350, 540, CYAN), ("Backend + AI", 570, 760, YELLOW), ("Database", 790, 970, PURPLE)]
    for name, y1, y2, col in lanes:
        d.rounded_rectangle((55, y1, 1745, y2), radius=18, fill=col, outline=(210, 220, 230), width=2)
        d.text((80, y1 + 18), name, font=SUB, fill=NAVY)
    nodes = [
        ((250, 165, 520, 285), "Select Image", "User chooses photo"),
        ((650, 385, 940, 505), "Upload API", "Save before posting"),
        ((1070, 600, 1370, 725), "Analyze Image", "CNN + forensics"),
        ((1450, 600, 1690, 725), "Decision", "Low or High risk"),
        ((1030, 825, 1360, 935), "Store Result", "MongoDB record"),
        ((260, 385, 540, 505), "Show Result", "Allowed or blocked"),
    ]
    for xy, t, b in nodes:
        box(d, xy, t, b, fill="white")
    for s, e in [((520, 225), (650, 445)), ((940, 445), (1070, 662)), ((1370, 662), (1450, 662)), ((1570, 725), (1190, 825)), ((1030, 880), (540, 445))]:
        arrow(d, s, e)
    d.text((1190, 760), "Allowed -> Feed   |   Blocked -> Stop post", font=SMALL, fill=(140, 30, 30))
    img.save(OUT / "workflow.png")


def architecture():
    img, d = new_canvas("ForenShield System Architecture")
    box(d, (110, 165, 1690, 300), "Frontend Layer", "Sign-in | Feed | Upload | Result | Profile | Settings | Admin Dashboard", GREEN)
    box(d, (110, 365, 1690, 500), "Flask REST API Layer", "/api/upload | /api/analyze | /api/results/<id> | /api/admin/dashboard", CYAN)
    box(d, (110, 565, 840, 730), "AI Model Layer", "Custom CNN classifier: Real, AI Manipulated, Manually Morphed", YELLOW)
    box(d, (960, 565, 1690, 730), "Forensic Layer", "Metadata, ELA, noise, compression, face-region, abnormal pixels", YELLOW)
    box(d, (110, 815, 1690, 950), "Storage Layer", "MongoDB image analysis collection with local JSON fallback", PURPLE)
    for s, e in [((900, 300), (900, 365)), ((600, 500), (480, 565)), ((1200, 500), (1320, 565)), ((480, 730), (700, 815)), ((1320, 730), (1100, 815))]:
        arrow(d, s, e)
    img.save(OUT / "architecture.png")


def cnn():
    img, d = new_canvas("CNN Model Architecture")
    xs = [80, 310, 540, 770, 1000, 1230, 1460]
    names = [
        ("Input", "224 x 224 x 3"),
        ("Conv + ReLU", "Feature extraction"),
        ("Max Pool", "Reduce feature size"),
        ("Conv + ReLU", "Deeper patterns"),
        ("Flatten", "Vector conversion"),
        ("Dense", "Class learning"),
        ("Softmax", "3 class output"),
    ]
    for x, (t, b) in zip(xs, names):
        box(d, (x, 330, x + 190, 500), t, b, fill="white")
    for x in xs[:-1]:
        arrow(d, (x + 190, 415), (x + 230, 415))
    box(d, (520, 690, 1280, 840), "Output Classes", "Real | AI Manipulated | Manually Morphed", GREEN)
    img.save(OUT / "cnn.png")


def forensic():
    img, d = new_canvas("Pixel-Level Forensic Analysis Pipeline")
    nodes = [
        ((90, 150, 420, 285), "Metadata", "EXIF, software, GPS"),
        ((520, 150, 850, 285), "ELA", "Compression error map"),
        ((950, 150, 1280, 285), "Noise", "Local inconsistency"),
        ((1380, 150, 1710, 285), "Color", "RGB/LAB anomalies"),
        ((90, 500, 420, 635), "Compression", "DCT block energy"),
        ((520, 500, 850, 635), "Face Regions", "Upper, middle, jaw, lower"),
        ((950, 500, 1280, 635), "Abnormal Pixels", "Flat patches, outliers"),
        ((1380, 500, 1710, 635), "Forensic Score", "Evidence for risk engine"),
    ]
    for xy, t, b in nodes:
        box(d, xy, t, b, fill="white")
    for s, e in [((420, 217), (520, 217)), ((850, 217), (950, 217)), ((1280, 217), (1380, 217)), ((1545, 285), (255, 500)), ((420, 567), (520, 567)), ((850, 567), (950, 567)), ((1280, 567), (1380, 567))]:
        arrow(d, s, e)
    d.rounded_rectangle((290, 780, 1510, 900), radius=18, fill=GREEN, outline=(80, 150, 100), width=3)
    label(d, "Combined with CNN prediction to produce Low Risk / High Risk decision", (425, 820), SUB, (25, 80, 45))
    img.save(OUT / "forensic.png")


def database():
    img, d = new_canvas("MongoDB Analysis Record Schema", size=(1700, 1050))
    box(d, (120, 145, 1580, 245), "images_analysis Collection", "One document is stored for every uploaded image", CYAN)
    fields = [
        ("_id", "Unique analysis id"),
        ("filename / file_path", "Uploaded image location"),
        ("classification", "Real / AI Manipulated / Manually Morphed"),
        ("confidence_score", "CNN confidence percentage"),
        ("risk_score / risk_level", "Final decision value"),
        ("action_taken", "Allowed or Blocked"),
        ("metadata", "EXIF, GPS, software, consistency"),
        ("forensic_analysis", "ELA, noise, compression, face pixels"),
        ("reasons", "User-friendly explanation"),
        ("heatmap", "Suspicious-region visualization path"),
    ]
    y = 315
    for i, (f, desc) in enumerate(fields):
        x = 150 if i < 5 else 880
        yy = y + (i % 5) * 105
        box(d, (x, yy, x + 650, yy + 78), f, desc, fill="white")
    img.save(OUT / "database.png")


def risk():
    img, d = new_canvas("Risk Decision Engine")
    box(d, (620, 135, 1180, 255), "Inputs", "CNN confidence + forensic scores + metadata", CYAN)
    box(d, (620, 350, 1180, 470), "Risk Calculation", "Weighted score + special morph rules", YELLOW)
    box(d, (620, 565, 1180, 685), "Decision Threshold", "Risk score >= 35 ?", PURPLE)
    box(d, (150, 800, 610, 930), "Low Risk", "Allowed and added to feed", GREEN)
    box(d, (1190, 800, 1650, 930), "High Risk", "Blocked before publishing", RED)
    for s, e in [((900, 255), (900, 350)), ((900, 470), (900, 565)), ((620, 625), (610, 865)), ((1180, 625), (1190, 865))]:
        arrow(d, s, e)
    d.text((505, 735), "No", font=SUB, fill=(30, 110, 55))
    d.text((1220, 735), "Yes", font=SUB, fill=(160, 40, 40))
    label(d, "Special blockers: 70%+ manipulated confidence, abnormal face pixels, single-face/multi-face morph signal", (230, 720), SMALL, NAVY)
    img.save(OUT / "risk.png")


if __name__ == "__main__":
    workflow()
    architecture()
    cnn()
    forensic()
    database()
    risk()
    print(f"Better diagrams written to {OUT}")
