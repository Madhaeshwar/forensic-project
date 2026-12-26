from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\result_explanation_flow.png")


def font(size, bold=False):
    choices = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for p in choices:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


TITLE = font(42, True)
HEAD = font(25, True)
TEXT = font(20)
SMALL = font(17)

NAVY = (18, 42, 72)
BLUE = (38, 110, 180)
GREEN = (38, 145, 86)
ORANGE = (220, 130, 35)
PURPLE = (145, 82, 185)
RED = (190, 80, 80)
GRAY = (245, 247, 250)
LINE = (50, 75, 115)


def box(draw, xy, title, body, color):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=18, fill="white", outline=color, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 50), radius=18, fill=color, outline=color)
    draw.rectangle((x1, y1 + 25, x2, y1 + 50), fill=color)
    tw = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 11), title, font=HEAD, fill="white")
    y = y1 + 68
    for line in body.split("\n"):
        w = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=TEXT, fill=(30, 30, 30))
        y += 30


def arrow(draw, start, end, color=LINE):
    draw.line((start, end), fill=color, width=5)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 18 * math.cos(ang + 2.55), ey + 18 * math.sin(ang + 2.55)),
        (ex + 18 * math.cos(ang - 2.55), ey + 18 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=color)


def poly_arrow(draw, points, color=LINE):
    for a, b in zip(points, points[1:]):
        draw.line((a, b), fill=color, width=5)
    ex, ey = points[-1]
    sx, sy = points[-2]
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 18 * math.cos(ang + 2.55), ey + 18 * math.sin(ang + 2.55)),
        (ex + 18 * math.cos(ang - 2.55), ey + 18 * math.sin(ang - 2.55)),
    ]
    draw.polygon([points[-1]] + pts, fill=color)


def main():
    img = Image.new("RGB", (2200, 1300), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2200, 105), fill=NAVY)
    d.text((60, 27), "Figure 5.2: Result Explanation Module Flow", font=TITLE, fill="white")

    # Inputs
    box(d, (110, 210, 520, 380), "Model Prediction", "Class label\nConfidence score", BLUE)
    box(d, (110, 500, 520, 670), "Forensic Analysis", "ELA, noise, compression\nface pixel evidence", ORANGE)
    box(d, (110, 790, 520, 960), "Metadata Analysis", "EXIF, software trace\nmissing metadata", PURPLE)

    # Core generator
    box(d, (760, 455, 1330, 705), "Reason Generator", "Combines technical signals\nand converts them into\nsimple user messages", GREEN)

    # Outputs
    box(d, (1580, 220, 2050, 400), "Allowed Message", "No strong manipulation\nevidence detected", GREEN)
    box(d, (1580, 555, 2050, 765), "Blocked Message", "Explains abnormal pixels,\nface mismatch, compression\nor model confidence", RED)
    box(d, (1580, 955, 2050, 1125), "Result Page", "Shows classification,\nrisk score and reasons", BLUE)

    # Arrows
    arrow(d, (520, 295), (760, 520))
    arrow(d, (520, 585), (760, 585))
    arrow(d, (520, 875), (760, 650))
    poly_arrow(d, [(1330, 535), (1440, 535), (1440, 310), (1580, 310)], color=(45, 130, 80))
    poly_arrow(d, [(1330, 630), (1465, 630), (1465, 660), (1580, 660)], color=(165, 60, 60))
    poly_arrow(d, [(2050, 310), (2115, 310), (2115, 1040), (2050, 1040)], color=(45, 130, 80))
    poly_arrow(d, [(2050, 660), (2090, 660), (2090, 1040), (2050, 1040)], color=(165, 60, 60))

    d.rounded_rectangle((120, 1165, 2080, 1235), radius=16, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((155, 1190), "Purpose: the user sees not only Allowed or Blocked, but also the reason behind the pre-upload decision.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
