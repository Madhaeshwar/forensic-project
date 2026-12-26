from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\architecture_layered.png")


def font(size, bold=False):
    choices = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for item in choices:
        if os.path.exists(item):
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


TITLE = font(38, True)
HEAD = font(27, True)
BOX = font(20, True)
TEXT = font(19)
SMALL = font(16, True)

BLUE = (28, 119, 184)
ORANGE = (239, 139, 40)
MAGENTA = (181, 69, 190)
GREEN = (38, 145, 86)
TEAL = (28, 150, 145)
SLATE = (232, 238, 245)
GRAY = (245, 247, 250)
DARK = (40, 40, 40)
ARROW = (20, 90, 140)


def center_text(draw, box, text, fnt=BOX, fill=DARK, line_gap=4):
    x1, y1, x2, y2 = box
    words = text.split()
    lines, cur = [], ""
    maxw = x2 - x1 - 16
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    lh = draw.textbbox((0, 0), "Ag", font=fnt)[3] + line_gap
    y = y1 + (y2 - y1 - len(lines) * lh) / 2
    for line in lines:
        w = draw.textbbox((0, 0), line, font=fnt)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=fnt, fill=fill)
        y += lh


def layer(draw, box, title, color, subtitle=None):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=10, fill=color, outline=(80, 80, 80), width=3)
    title_text = title if subtitle is None else f"{title} ({subtitle})"
    w = draw.textbbox((0, 0), title_text, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - w) / 2, y1 + 13), title_text, font=HEAD, fill="white")


def small_box(draw, box, text, fill=(244, 244, 244)):
    draw.rounded_rectangle(box, radius=7, fill=fill, outline=(120, 120, 120), width=2)
    center_text(draw, box, text, fnt=TEXT)


def arrow(draw, start, end, color=ARROW, width=5, dashed=False):
    if dashed:
        x1, y1 = start
        x2, y2 = end
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist // 18))
        for i in range(0, steps, 2):
            a = i / steps
            b = min(i + 1, steps) / steps
            draw.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=width)
    else:
        draw.line((start, end), fill=color, width=width)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 18 * math.cos(ang + 2.55), ey + 18 * math.sin(ang + 2.55)),
        (ex + 18 * math.cos(ang - 2.55), ey + 18 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=color)


def label(draw, text, xy, color=DARK):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=SMALL)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.rounded_rectangle((x - 8, y - 6, x + w + 8, y + h + 8), radius=7, fill="white", outline=(205, 215, 225), width=2)
    draw.text((x, y), text, font=SMALL, fill=color)


def actor(draw, cx, cy, name):
    draw.ellipse((cx - 20, cy - 70, cx + 20, cy - 30), outline=DARK, width=3)
    draw.line((cx, cy - 30, cx, cy + 45), fill=DARK, width=3)
    draw.line((cx - 45, cy, cx + 45, cy), fill=DARK, width=3)
    draw.line((cx, cy + 45, cx - 38, cy + 100), fill=DARK, width=3)
    draw.line((cx, cy + 45, cx + 38, cy + 100), fill=DARK, width=3)
    w = draw.textbbox((0, 0), name, font=TEXT)[2]
    draw.text((cx - w / 2, cy + 112), name, font=TEXT, fill=DARK)


def main():
    img = Image.new("RGB", (2200, 1350), "white")
    d = ImageDraw.Draw(img)
    d.text((690, 25), "Figure 3.1: System Architecture Diagram", font=TITLE, fill=(0, 42, 82))

    # User layer
    d.rounded_rectangle((55, 125, 365, 585), radius=12, fill=SLATE, outline=(120, 135, 155), width=3)
    center_text(d, (55, 140, 365, 185), "USER LAYER", fnt=HEAD)
    actor(d, 155, 275, "User")
    actor(d, 265, 430, "Admin")

    # Frontend layer
    layer(d, (800, 100, 1665, 365), "FRONTEND LAYER", BLUE, "HTML, CSS, JS, Chart.js")
    small_box(d, (840, 188, 1020, 258), "Sign-in Page")
    small_box(d, (1050, 188, 1230, 258), "Feed Page")
    small_box(d, (1260, 188, 1440, 258), "Upload Page")
    small_box(d, (1470, 188, 1625, 258), "Result Page")
    small_box(d, (925, 282, 1135, 342), "Profile / Settings")
    small_box(d, (1180, 282, 1465, 342), "Admin Dashboard")

    # Backend layer
    layer(d, (800, 500, 1665, 765), "BACKEND LAYER", ORANGE, "Python Flask REST APIs")
    small_box(d, (845, 588, 1035, 653), "Upload API")
    small_box(d, (1075, 588, 1265, 653), "Analyze API")
    small_box(d, (1305, 588, 1515, 653), "Results API")
    small_box(d, (930, 675, 1170, 740), "Risk Decision API")
    small_box(d, (1210, 675, 1525, 740), "Admin Dashboard API")

    # AI/forensic layer
    layer(d, (980, 885, 1795, 1240), "AI + FORENSIC LAYER", MAGENTA, "TensorFlow, OpenCV, Pillow, ExifRead")
    small_box(d, (1020, 980, 1190, 1045), "CNN Model")
    small_box(d, (1220, 980, 1385, 1045), "Metadata")
    small_box(d, (1415, 980, 1580, 1045), "ELA / Noise")
    small_box(d, (1610, 980, 1765, 1045), "Compression")
    small_box(d, (1085, 1090, 1315, 1155), "Face Region Check")
    small_box(d, (1360, 1090, 1645, 1155), "Abnormal Face Pixels")

    # Database layer
    layer(d, (80, 890, 700, 1240), "DATABASE LAYER", GREEN, "MongoDB")
    small_box(d, (125, 985, 315, 1055), "Image Record")
    small_box(d, (360, 985, 630, 1055), "Metadata")
    small_box(d, (125, 1095, 345, 1165), "Forensic Results")
    small_box(d, (390, 1095, 630, 1165), "Risk / Action")

    # Output layer
    d.rounded_rectangle((1880, 300, 2140, 850), radius=12, fill=SLATE, outline=(120, 135, 155), width=3)
    center_text(d, (1880, 325, 2140, 375), "OUTPUT LAYER", fnt=HEAD)
    small_box(d, (1908, 410, 2112, 485), "Allowed Post")
    small_box(d, (1908, 515, 2112, 590), "Blocked Message")
    small_box(d, (1908, 620, 2112, 695), "Reasons")
    small_box(d, (1908, 725, 2112, 800), "Charts / Reports")

    # Arrows and labels
    arrow(d, (365, 275), (800, 222))
    label(d, "Upload / View Feed", (455, 165), color=(20, 70, 125))
    arrow(d, (365, 430), (800, 325))
    label(d, "Dashboard Request", (455, 385), color=(20, 70, 125))

    arrow(d, (1232, 365), (1232, 500), color=(170, 55, 55), dashed=True)
    label(d, "REST API Calls", (1260, 445), color=(130, 40, 40))

    arrow(d, (1232, 765), (1232, 885), color=(150, 55, 165), dashed=True)
    label(d, "Model + Forensic Request", (1260, 835), color=(125, 35, 140))

    arrow(d, (800, 645), (700, 1010), color=(35, 140, 80), dashed=True)
    label(d, "Store / Read Data", (455, 735), color=(20, 110, 65))
    arrow(d, (700, 1115), (980, 1120), color=(35, 140, 80), dashed=True)
    label(d, "Fetch Analysis Records", (715, 1168), color=(20, 110, 65))

    arrow(d, (1665, 635), (1880, 535), color=(190, 100, 20))
    label(d, "Generate Output", (1695, 555), color=(150, 80, 15))
    arrow(d, (1795, 1055), (1880, 660), color=(190, 100, 20))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
