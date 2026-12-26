from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\cnn.png")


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
HEAD = font(23, True)
TEXT = font(18)
SMALL = font(15)

NAVY = (18, 42, 72)
BLUE = (38, 110, 180)
GREEN = (38, 145, 86)
ORANGE = (220, 130, 35)
PURPLE = (145, 82, 185)
RED = (190, 80, 80)
GRAY = (245, 247, 250)
LINE = (50, 75, 115)


def arrow(draw, start, end):
    draw.line((start, end), fill=LINE, width=5)
    ex, ey = end
    sx, sy = start
    ang = math.atan2(ey - sy, ex - sx)
    pts = [
        (ex + 17 * math.cos(ang + 2.55), ey + 17 * math.sin(ang + 2.55)),
        (ex + 17 * math.cos(ang - 2.55), ey + 17 * math.sin(ang - 2.55)),
    ]
    draw.polygon([end] + pts, fill=LINE)


def layer_box(draw, xy, title, subtitle, color):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=16, fill="white", outline=color, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 48), radius=16, fill=color, outline=color)
    draw.rectangle((x1, y1 + 24, x2, y1 + 48), fill=color)
    tw = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 12), title, font=HEAD, fill="white")
    lines = subtitle.split("\n")
    y = y1 + 68
    for line in lines:
        w = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=TEXT, fill=(30, 30, 30))
        y += 28


def feature_stack(draw, x, y, count, color):
    for i in range(count):
        offset = i * 8
        draw.rectangle((x + offset, y - offset, x + 90 + offset, y + 90 - offset), fill=(235, 243, 255), outline=color, width=3)


def main():
    img = Image.new("RGB", (2300, 1300), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2300, 105), fill=NAVY)
    d.text((60, 27), "Figure 5.1: CNN Model Architecture", font=TITLE, fill="white")
    d.text((60, 122), "Custom classifier used for Real, AI Manipulated, and Manually Morphed image prediction.", font=SMALL, fill=(80, 95, 120))

    # Visual feature-map row
    feature_stack(d, 120, 305, 1, BLUE)
    d.text((102, 420), "Input Image\n224 x 224 x 3", font=TEXT, fill=NAVY)

    feature_stack(d, 440, 300, 3, GREEN)
    d.text((410, 420), "Low-level\nfeatures", font=TEXT, fill=NAVY)

    feature_stack(d, 760, 310, 4, ORANGE)
    d.text((735, 430), "Pooled\nfeatures", font=TEXT, fill=NAVY)

    feature_stack(d, 1080, 300, 5, PURPLE)
    d.text((1045, 420), "Deep face\npatterns", font=TEXT, fill=NAVY)

    # Arrows between feature maps
    arrow(d, (235, 345), (430, 345))
    arrow(d, (565, 345), (750, 345))
    arrow(d, (895, 345), (1070, 345))

    # Layer descriptions
    layer_box(d, (110, 620, 380, 800), "Input", "Resize image\nNormalize pixels", BLUE)
    layer_box(d, (450, 620, 720, 800), "Conv + ReLU", "Extract edges,\ntexture and color", GREEN)
    layer_box(d, (790, 620, 1060, 800), "Max Pooling", "Reduce feature size\nKeep strong signals", ORANGE)
    layer_box(d, (1130, 620, 1400, 800), "Conv + ReLU", "Learn deeper\nface artifacts", PURPLE)
    layer_box(d, (1470, 620, 1710, 800), "Flatten", "Convert feature maps\nto vector", BLUE)
    layer_box(d, (1780, 620, 2010, 800), "Dense", "Final feature\nlearning", GREEN)

    for x in [380, 720, 1060, 1400, 1710]:
        arrow(d, (x, 710), (x + 70, 710))

    # Softmax output
    layer_box(d, (850, 965, 1450, 1140), "Softmax Output Layer", "Class probabilities for the uploaded image", RED)
    arrow(d, (2010, 710), (2140, 710))
    arrow(d, (2140, 710), (2140, 1045))
    arrow(d, (2140, 1045), (1450, 1045))

    outputs = [
        ((1550, 920, 2070, 985), "Real Image"),
        ((1550, 1020, 2070, 1085), "AI Manipulated Image"),
        ((1550, 1120, 2070, 1185), "Manually Morphed Image"),
    ]
    for box, text in outputs:
        d.rounded_rectangle(box, radius=12, fill=GRAY, outline=RED, width=3)
        w = d.textbbox((0, 0), text, font=HEAD)[2]
        d.text((box[0] + (box[2] - box[0] - w) / 2, box[1] + 18), text, font=HEAD, fill=NAVY)

    d.rounded_rectangle((110, 1165, 1450, 1235), radius=14, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((145, 1188), "The highest softmax probability becomes the model prediction and is passed to the risk decision engine.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
