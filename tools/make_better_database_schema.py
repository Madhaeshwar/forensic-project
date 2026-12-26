from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\database.png")


def font(size, bold=False):
    choices = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in choices:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


TITLE = font(42, True)
HEAD = font(25, True)
TEXT = font(20)
SMALL = font(17)

NAVY = (18, 42, 72)
BLUE = (36, 103, 176)
GREEN = (38, 145, 86)
ORANGE = (239, 139, 40)
PURPLE = (160, 82, 185)
RED = (190, 80, 80)
GRAY = (245, 247, 250)
LINE = (50, 75, 115)


def box(draw, xy, title, fields, color):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=16, fill="white", outline=color, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 52), radius=16, fill=color, outline=color)
    draw.rectangle((x1, y1 + 26, x2, y1 + 52), fill=color)
    tw = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 12), title, font=HEAD, fill="white")
    y = y1 + 68
    for field in fields:
        draw.text((x1 + 22, y), "•", font=TEXT, fill=color)
        draw.text((x1 + 50, y), field, font=TEXT, fill=(30, 30, 30))
        y += 31


def arrow(draw, start, end, color=LINE):
    draw.line((start, end), fill=color, width=4)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 17 * math.cos(ang + 2.55), ey + 17 * math.sin(ang + 2.55)),
        (ex + 17 * math.cos(ang - 2.55), ey + 17 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=color)


def label(draw, text, xy):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=SMALL)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rounded_rectangle((x - 8, y - 6, x + w + 8, y + h + 8), radius=7, fill="white", outline=(210, 220, 235), width=2)
    draw.text((x, y), text, font=SMALL, fill=NAVY)


def main():
    img = Image.new("RGB", (2200, 1400), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2200, 105), fill=NAVY)
    d.text((70, 27), "Figure 3.2: Database Schema Diagram", font=TITLE, fill="white")
    d.text((70, 122), "MongoDB stores one analysis document for every image uploaded to ForenShield.", font=SMALL, fill=(80, 95, 120))

    # Main collection
    box(d, (760, 200, 1440, 610), "images_analysis Collection", [
        "_id: analysis identifier",
        "filename, file_path",
        "upload_timestamp",
        "classification",
        "confidence_score",
        "risk_score, risk_level",
        "action_taken",
        "heatmap path",
    ], BLUE)

    # Nested objects
    box(d, (120, 760, 610, 1160), "metadata Object", [
        "camera_info",
        "format, width, height",
        "EXIF data",
        "GPS information",
        "editing_software",
        "metadata_score",
        "consistency issues",
    ], GREEN)

    box(d, (710, 760, 1250, 1160), "forensic_analysis Object", [
        "ELA score",
        "noise score",
        "color score",
        "compression score",
        "faces detected",
        "face_regions score",
        "abnormal_pixels score",
    ], ORANGE)

    box(d, (1350, 760, 1830, 1160), "reasons Array", [
        "Human readable messages",
        "Why image was allowed",
        "Why image was blocked",
        "Shown on result page",
        "Useful for viva explanation",
    ], PURPLE)

    box(d, (1570, 250, 2050, 565), "Admin Dashboard Uses", [
        "Total uploads",
        "Real image count",
        "AI manipulated count",
        "Manual morph count",
        "Low / High risk count",
        "Recent analysis table",
    ], RED)

    # Relationships
    arrow(d, (760, 500), (610, 850))
    label(d, "contains", (595, 650))
    arrow(d, (980, 610), (980, 760))
    label(d, "contains", (1000, 675))
    arrow(d, (1300, 610), (1510, 760))
    label(d, "contains", (1410, 675))
    arrow(d, (1440, 390), (1570, 390))
    label(d, "summarized by", (1460, 350))

    # Footer
    d.rounded_rectangle((120, 1240, 2050, 1315), radius=16, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((155, 1267), "Each upload result is stored as one MongoDB document with nested metadata, forensic scores, decision fields, reasons, and heatmap path.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
