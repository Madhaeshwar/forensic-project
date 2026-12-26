from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\user_upload_usecase.png")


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


TITLE = font(42, True)
HEAD = font(26, True)
TEXT = font(23)
SMALL = font(19)

NAVY = (18, 42, 72)
BLUE = (44, 99, 170)
PALE_BLUE = (228, 241, 255)
PALE_GREEN = (225, 247, 235)
PALE_RED = (255, 232, 232)
PALE_YELLOW = (255, 248, 224)
LINE = (48, 75, 115)


def ellipse(draw, box, text, fill=PALE_BLUE, outline=BLUE):
    draw.ellipse(box, fill=fill, outline=outline, width=4)
    x1, y1, x2, y2 = box
    words = text.split()
    lines, cur = [], ""
    maxw = x2 - x1 - 34
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=TEXT)[2] <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    line_h = 28
    y = y1 + (y2 - y1 - len(lines) * line_h) / 2
    for line in lines:
        w = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=TEXT, fill=(25, 25, 25))
        y += line_h


def line(draw, p1, p2, dashed=False):
    if not dashed:
        draw.line((p1, p2), fill=LINE, width=4)
        return
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = int(dist // 18)
    for i in range(0, steps, 2):
        a = i / steps
        b = min(i + 1, steps) / steps
        draw.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=LINE, width=3)


def actor(draw, cx, cy, label):
    draw.ellipse((cx - 28, cy - 92, cx + 28, cy - 36), outline=NAVY, width=5)
    draw.line((cx, cy - 36, cx, cy + 72), fill=NAVY, width=5)
    draw.line((cx - 68, cy, cx + 68, cy), fill=NAVY, width=5)
    draw.line((cx, cy + 72, cx - 58, cy + 150), fill=NAVY, width=5)
    draw.line((cx, cy + 72, cx + 58, cy + 150), fill=NAVY, width=5)
    w = draw.textbbox((0, 0), label, font=HEAD)[2]
    draw.text((cx - w / 2, cy + 175), label, font=HEAD, fill=NAVY)


def main():
    img = Image.new("RGB", (2300, 1450), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2300, 105), fill=NAVY)
    d.text((60, 27), "Figure 2.1: Use Case Diagram – User Upload Module", font=TITLE, fill="white")

    # System boundary
    d.rounded_rectangle((440, 170, 2160, 1300), radius=28, outline=BLUE, width=5, fill=(250, 252, 255))
    d.text((1050, 188), "ForenShield Upload Safety System", font=HEAD, fill=NAVY)

    # Actor
    actor(d, 210, 650, "User")

    # Use cases
    cases = {
        "signin": ((590, 270, 945, 395), "Sign In", PALE_GREEN),
        "select": ((590, 505, 945, 630), "Select Image", PALE_GREEN),
        "preview": ((590, 740, 945, 865), "Preview Image", PALE_BLUE),
        "upload": ((1110, 390, 1540, 535), "Upload Image Before Posting", PALE_BLUE),
        "analyze": ((1110, 640, 1540, 785), "Run Pre-Upload Analysis", PALE_YELLOW),
        "result": ((1110, 890, 1540, 1035), "View Result and Reasons", PALE_BLUE),
        "feed": ((1730, 505, 2045, 645), "Allowed Post Appears in Feed", PALE_GREEN),
        "block": ((1730, 800, 2045, 940), "Blocked Post is Stopped", PALE_RED),
    }
    for box, text, fill in cases.values():
        ellipse(d, box, text, fill)

    # Associations from user. Each line starts from a different point on the
    # actor side, so the connectors do not sit on top of one another.
    actor_points = {
        "signin": (278, 560),
        "select": (278, 620),
        "preview": (278, 680),
        "result": (278, 740),
    }
    for key in ["signin", "select", "preview", "result"]:
        x1, y1, x2, y2 = cases[key][0]
        line(d, actor_points[key], (x1, (y1 + y2) // 2))

    # Include/extend relationships
    # Mandatory flow is routed as step connectors.
    line(d, (945, 568), (1040, 568), dashed=True)
    line(d, (1040, 568), (1040, 462), dashed=True)
    line(d, (1040, 462), (1110, 462), dashed=True)
    d.rounded_rectangle((955, 470, 1085, 500), radius=8, fill="white", outline=(210, 220, 235))
    d.text((967, 475), "<<include>>", font=SMALL, fill=NAVY)

    line(d, (1325, 535), (1325, 640), dashed=True)
    d.rounded_rectangle((1355, 575, 1485, 605), radius=8, fill="white", outline=(210, 220, 235))
    d.text((1367, 580), "<<include>>", font=SMALL, fill=NAVY)

    line(d, (1325, 785), (1325, 890), dashed=True)
    d.rounded_rectangle((1355, 825, 1485, 855), radius=8, fill="white", outline=(210, 220, 235))
    d.text((1367, 830), "<<include>>", font=SMALL, fill=NAVY)

    line(d, (1540, 690), (1635, 690), dashed=True)
    line(d, (1635, 690), (1635, 575), dashed=True)
    line(d, (1635, 575), (1730, 575), dashed=True)
    d.rounded_rectangle((1575, 610, 1715, 643), radius=8, fill="white", outline=(190, 225, 200))
    d.text((1583, 617), "<<Low Risk>>", font=SMALL, fill=(35, 110, 60))

    line(d, (1540, 735), (1635, 735), dashed=True)
    line(d, (1635, 735), (1635, 870), dashed=True)
    line(d, (1635, 870), (1730, 870), dashed=True)
    d.rounded_rectangle((1572, 775, 1738, 808), radius=8, fill="white", outline=(235, 190, 190))
    d.text((1580, 782), "<<High Risk>>", font=SMALL, fill=(155, 45, 45))

    # Footer note
    d.rounded_rectangle((440, 1330, 2160, 1395), radius=14, fill=(245, 248, 252), outline=(210, 220, 235), width=2)
    d.text((475, 1350), "Main idea: the user can post only after the upload image passes the ForenShield pre-upload analysis.", font=SMALL, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
