from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\workflow.png")


def get_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


TITLE = get_font(44, True)
NODE = get_font(27, True)
BODY = get_font(22)
SMALL = get_font(20)

NAVY = (18, 42, 72)
BLUE = (42, 105, 185)
BLUE_2 = (223, 239, 255)
GREEN = (225, 247, 233)
RED = (255, 230, 230)
YELLOW = (255, 247, 221)
PURPLE = (241, 233, 255)
GRAY = (248, 250, 252)
LINE = (45, 76, 120)


def rounded_box(draw, box, title, body, fill, outline=BLUE):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=fill, outline=outline, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 54), radius=24, fill=outline, outline=outline)
    draw.rectangle((x1, y1 + 28, x2, y1 + 54), fill=outline)
    title_width = draw.textbbox((0, 0), title, font=NODE)[2]
    draw.text((x1 + (x2 - x1 - title_width) / 2, y1 + 12), title, font=NODE, fill="white")

    words = body.split()
    lines, current = [], ""
    max_width = x2 - x1 - 42
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textbbox((0, 0), trial, font=BODY)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_height = 30
    total = len(lines) * line_height
    y = y1 + 66 + ((y2 - y1 - 66 - total) / 2)
    for line in lines:
        width = draw.textbbox((0, 0), line, font=BODY)[2]
        draw.text((x1 + (x2 - x1 - width) / 2, y), line, font=BODY, fill=(30, 30, 30))
        y += line_height


def arrow(draw, start, end, color=LINE):
    draw.line((start, end), fill=color, width=6)
    ex, ey = end
    sx, sy = start
    angle = math.atan2(ey - sy, ex - sx)
    points = [
        (ex + 22 * math.cos(angle + 2.55), ey + 22 * math.sin(angle + 2.55)),
        (ex + 22 * math.cos(angle - 2.55), ey + 22 * math.sin(angle - 2.55)),
    ]
    draw.polygon([end] + points, fill=color)


def main():
    img = Image.new("RGB", (2200, 1300), "white")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 2200, 110), fill=NAVY)
    draw.text((70, 28), "Figure 1: Pre-Upload Detection Workflow", font=TITLE, fill="white")
    draw.text((70, 118), "ForenShield checks the image before it enters the social media feed.", font=SMALL, fill=(80, 95, 120))

    nodes = {
        "select": ((100, 240, 430, 405), "1. Select Image", "User chooses an image for posting", GREEN),
        "upload": ((560, 240, 890, 405), "2. Upload API", "Image is saved before publishing", BLUE_2),
        "metadata": ((1020, 180, 1350, 345), "3A. Metadata", "EXIF, software and GPS checks", YELLOW),
        "forensic": ((1020, 430, 1350, 595), "3B. Forensics", "ELA, noise, compression and face pixels", YELLOW),
        "cnn": ((1480, 300, 1810, 465), "3C. CNN Model", "Real, AI Manipulated or Manually Morphed", PURPLE),
        "risk": ((780, 735, 1420, 910), "4. Risk Decision Engine", "Combines model confidence and forensic evidence", GRAY),
        "allow": ((230, 1040, 610, 1190), "5A. Low Risk", "Allow post and show in feed", GREEN),
        "block": ((910, 1040, 1290, 1190), "5B. High Risk", "Block before publishing and show reason", RED),
        "store": ((1560, 1040, 1980, 1190), "6. Store Result", "Save decision, metadata and forensic details", BLUE_2),
    }

    for box, title, body, color in nodes.values():
        rounded_box(draw, box, title, body, color)

    arrow(draw, (430, 322), (560, 322))
    arrow(draw, (890, 322), (1020, 260))
    arrow(draw, (890, 322), (1020, 512))
    arrow(draw, (1350, 260), (1480, 350))
    arrow(draw, (1350, 512), (1480, 412))
    arrow(draw, (1645, 465), (1250, 735))
    arrow(draw, (1185, 595), (1100, 735))
    arrow(draw, (1020, 345), (1015, 735))
    arrow(draw, (940, 910), (500, 1040), color=(45, 130, 80))
    arrow(draw, (1100, 910), (1100, 1040), color=(170, 55, 55))
    arrow(draw, (1290, 1115), (1560, 1115))
    arrow(draw, (610, 1115), (1560, 1115), color=(90, 110, 140))

    draw.rounded_rectangle((80, 1220, 2120, 1270), radius=14, fill=(245, 248, 252), outline=(210, 220, 235), width=2)
    draw.text((110, 1233), "Final output: Low Risk images are allowed. High Risk images are blocked before posting and reasons are shown to the user.", font=SMALL, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
