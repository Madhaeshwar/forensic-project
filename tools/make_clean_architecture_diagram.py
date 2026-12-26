from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\architecture.png")


def font(size, bold=False):
    files = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
    ]
    for f in files:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


TITLE = font(44, True)
HEAD = font(27, True)
TEXT = font(22)
SMALL = font(18)

NAVY = (18, 42, 72)
BLUE = (45, 103, 178)
GREEN = (222, 246, 232)
CYAN = (225, 240, 255)
YELLOW = (255, 247, 223)
PURPLE = (242, 232, 255)
RED = (255, 232, 232)
GRAY = (248, 250, 252)
LINE = (55, 78, 115)


def wrap(draw, text, max_width, fnt):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def box(draw, xy, title, items, fill):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=24, fill=fill, outline=BLUE, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 56), radius=24, fill=BLUE, outline=BLUE)
    draw.rectangle((x1, y1 + 28, x2, y1 + 56), fill=BLUE)
    tw = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 13), title, font=HEAD, fill="white")
    y = y1 + 75
    for item in items:
        for line in wrap(draw, item, x2 - x1 - 54, TEXT):
            draw.text((x1 + 28, y), "•", font=TEXT, fill=NAVY)
            draw.text((x1 + 58, y), line, font=TEXT, fill=(25, 25, 25))
            y += 30
        y += 7


def arrow(draw, start, end, label=None):
    draw.line((start, end), fill=LINE, width=5)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 20 * math.cos(ang + 2.55), ey + 20 * math.sin(ang + 2.55)),
        (ex + 20 * math.cos(ang - 2.55), ey + 20 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=LINE)
    if label:
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        w = draw.textbbox((0, 0), label, font=SMALL)[2] + 24
        draw.rounded_rectangle((mx - w / 2, my - 18, mx + w / 2, my + 16), radius=8, fill="white", outline=(210, 220, 235))
        draw.text((mx - w / 2 + 12, my - 13), label, font=SMALL, fill=NAVY)


def main():
    img = Image.new("RGB", (2300, 1450), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2300, 110), fill=NAVY)
    d.text((70, 30), "Figure 2: System Architecture", font=TITLE, fill="white")
    d.text((70, 122), "Layered architecture for pre-upload image forensic detection in ForenShield.", font=SMALL, fill=(80, 95, 120))

    # Outer zones
    d.rounded_rectangle((70, 185, 2230, 1325), radius=30, fill=(252, 253, 255), outline=(215, 225, 238), width=3)

    box(d, (140, 270, 620, 540), "Client Browser", [
        "Sign-in page",
        "Feed and profile",
        "Upload and result pages",
        "Admin dashboard UI",
    ], GREEN)

    box(d, (850, 240, 1450, 570), "Flask Backend API", [
        "POST /api/upload",
        "POST /api/analyze",
        "GET /api/results/<id>",
        "GET /api/admin/dashboard",
    ], CYAN)

    box(d, (1650, 270, 2160, 540), "Database", [
        "MongoDB image records",
        "Local JSON fallback",
        "Metadata and forensic results",
    ], PURPLE)

    box(d, (420, 780, 920, 1110), "AI Model Module", [
        "Custom CNN model",
        "Real / AI Manipulated / Manually Morphed",
        "Confidence score",
    ], YELLOW)

    box(d, (1120, 780, 1620, 1110), "Forensic Module", [
        "Metadata and ELA",
        "Noise and compression",
        "Face-region analysis",
        "Abnormal face pixels",
    ], YELLOW)

    box(d, (1780, 800, 2160, 1090), "Decision Engine", [
        "Low Risk: Allowed",
        "High Risk: Blocked",
        "Reason generation",
    ], RED)

    # Arrows
    arrow(d, (620, 405), (850, 405), "HTTP request")
    arrow(d, (1450, 390), (1650, 390), "save / read")
    arrow(d, (1080, 570), (670, 780), "predict")
    arrow(d, (1220, 570), (1370, 780), "analyze")
    arrow(d, (920, 945), (1120, 945), "features")
    arrow(d, (1620, 945), (1780, 945), "scores")
    arrow(d, (1970, 800), (1970, 540), "store result")
    arrow(d, (1780, 875), (1450, 510), "decision JSON")
    arrow(d, (850, 500), (620, 500), "allowed / blocked")

    d.rounded_rectangle((140, 1195, 2160, 1275), radius=18, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((180, 1223), "No external detection API is used. The Flask backend connects the custom CNN model, forensic algorithms, and MongoDB storage.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
