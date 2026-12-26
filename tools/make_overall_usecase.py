from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os

OUT = Path(r"C:\forensic\docs\report_assets\overall_system_usecase.png")


def font(size, bold=False):
    choices = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
    ]
    for path in choices:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


TITLE = font(42, True)
HEAD = font(26, True)
TEXT = font(22)
SMALL = font(19)

NAVY = (18, 42, 72)
BLUE = (44, 99, 170)
PALE_BLUE = (228, 241, 255)
PALE_GREEN = (225, 247, 235)
PALE_RED = (255, 232, 232)
PALE_YELLOW = (255, 248, 224)
PALE_PURPLE = (243, 234, 255)
LINE = (48, 75, 115)


def wrap(draw, text, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=TEXT)[2] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def ellipse(draw, box, text, fill=PALE_BLUE):
    draw.ellipse(box, fill=fill, outline=BLUE, width=4)
    x1, y1, x2, y2 = box
    lines = wrap(draw, text, x2 - x1 - 36)
    y = y1 + (y2 - y1 - len(lines) * 28) / 2
    for line in lines:
        w = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=TEXT, fill=(25, 25, 25))
        y += 28


def actor(draw, cx, cy, label):
    draw.ellipse((cx - 30, cy - 95, cx + 30, cy - 35), outline=NAVY, width=5)
    draw.line((cx, cy - 35, cx, cy + 75), fill=NAVY, width=5)
    draw.line((cx - 72, cy, cx + 72, cy), fill=NAVY, width=5)
    draw.line((cx, cy + 75, cx - 60, cy + 155), fill=NAVY, width=5)
    draw.line((cx, cy + 75, cx + 60, cy + 155), fill=NAVY, width=5)
    w = draw.textbbox((0, 0), label, font=HEAD)[2]
    draw.text((cx - w / 2, cy + 182), label, font=HEAD, fill=NAVY)


def line(draw, p1, p2):
    draw.line((p1, p2), fill=LINE, width=4)


def main():
    img = Image.new("RGB", (2400, 1500), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2400, 105), fill=NAVY)
    d.text((60, 27), "Figure 2.3: Overall System Use Case Diagram", font=TITLE, fill="white")

    d.rounded_rectangle((430, 165, 1970, 1340), radius=28, outline=BLUE, width=5, fill=(250, 252, 255))
    d.text((1015, 185), "ForenShield System", font=HEAD, fill=NAVY)

    actor(d, 210, 620, "User")
    actor(d, 2200, 650, "Admin")

    cases = {
        "signin": ((590, 265, 940, 390), "Sign In", PALE_GREEN),
        "select": ((590, 475, 940, 600), "Select Image", PALE_GREEN),
        "upload": ((590, 685, 940, 810), "Upload Image", PALE_BLUE),
        "result": ((590, 895, 940, 1020), "View Allow / Block Result", PALE_BLUE),
        "feed": ((590, 1105, 940, 1230), "View Allowed Feed", PALE_GREEN),
        "metadata": ((1110, 245, 1480, 370), "Metadata Analysis", PALE_YELLOW),
        "forensic": ((1110, 455, 1480, 580), "Pixel-Level Forensic Analysis", PALE_YELLOW),
        "cnn": ((1110, 665, 1480, 790), "CNN Model Prediction", PALE_PURPLE),
        "decision": ((1110, 875, 1480, 1000), "Risk Decision Engine", PALE_RED),
        "store": ((1110, 1085, 1480, 1210), "Store Analysis Result", PALE_BLUE),
        "admin_login": ((1610, 310, 1890, 430), "Admin Login", PALE_GREEN),
        "dashboard": ((1610, 530, 1890, 650), "View Dashboard", PALE_BLUE),
        "charts": ((1610, 750, 1890, 870), "View Charts", PALE_PURPLE),
        "records": ((1610, 970, 1890, 1090), "Monitor Recent Records", PALE_YELLOW),
    }

    for box, text, fill in cases.values():
        ellipse(d, box, text, fill)

    # User associations
    for key, y in [("signin", 520), ("select", 575), ("upload", 630), ("result", 690), ("feed", 750)]:
        x1, y1, x2, y2 = cases[key][0]
        line(d, (280, y), (x1, (y1 + y2) // 2))

    # System/internal use cases connected from upload/result flow.
    for key in ["metadata", "forensic", "cnn", "decision", "store"]:
        x1, y1, x2, y2 = cases[key][0]
        line(d, (940, 748), (x1, (y1 + y2) // 2))

    # Admin associations
    for key, y in [("admin_login", 560), ("dashboard", 620), ("charts", 680), ("records", 740)]:
        x1, y1, x2, y2 = cases[key][0]
        line(d, (2125, y), (x2, (y1 + y2) // 2))

    d.rounded_rectangle((430, 1370, 1970, 1430), radius=14, fill=(245, 248, 252), outline=(210, 220, 235), width=2)
    d.text((465, 1388), "Actors: User uploads images and receives decisions. Admin monitors statistics, charts, and analysis records.", font=SMALL, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
