from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os

OUT = Path(r"C:\forensic\docs\report_assets\admin_usecase.png")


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
TEXT = font(23)
SMALL = font(19)

NAVY = (18, 42, 72)
BLUE = (44, 99, 170)
PALE_BLUE = (228, 241, 255)
PALE_GREEN = (225, 247, 235)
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
    y = y1 + (y2 - y1 - len(lines) * 29) / 2
    for line in lines:
        w = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=TEXT, fill=(25, 25, 25))
        y += 29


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
    img = Image.new("RGB", (2200, 1350), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2200, 105), fill=NAVY)
    d.text((60, 27), "Figure 2.2: Use Case Diagram – Admin Dashboard Module", font=TITLE, fill="white")

    d.rounded_rectangle((430, 170, 2070, 1215), radius=28, outline=BLUE, width=5, fill=(250, 252, 255))
    d.text((1040, 188), "ForenShield Admin Monitoring System", font=HEAD, fill=NAVY)

    actor(d, 210, 650, "Admin")

    cases = {
        "login": ((610, 270, 980, 400), "Admin Login", PALE_GREEN),
        "dashboard": ((610, 505, 980, 635), "Open Dashboard", PALE_GREEN),
        "total": ((1140, 230, 1540, 360), "View Total Uploads", PALE_BLUE),
        "class": ((1140, 420, 1540, 550), "View Classification Counts", PALE_BLUE),
        "risk": ((1140, 610, 1540, 740), "View Low / High Risk Counts", PALE_YELLOW),
        "charts": ((1140, 800, 1540, 930), "View Chart.js Graphs", PALE_PURPLE),
        "recent": ((1640, 420, 1960, 550), "Monitor Recent Analysis", PALE_BLUE),
        "blocked": ((1640, 665, 1960, 795), "Check Blocked Posts", PALE_YELLOW),
        "logout": ((610, 865, 980, 995), "Logout", PALE_GREEN),
    }

    for box, text, fill in cases.values():
        ellipse(d, box, text, fill)

    # Admin associations
    points = {
        "login": (278, 565),
        "dashboard": (278, 625),
        "logout": (278, 715),
    }
    for key, pt in points.items():
        x1, y1, x2, y2 = cases[key][0]
        line(d, pt, (x1, (y1 + y2) // 2))

    # Dashboard associations to monitoring features
    dash_right = (980, 570)
    for key in ["total", "class", "risk", "charts"]:
        x1, y1, x2, y2 = cases[key][0]
        line(d, dash_right, (x1, (y1 + y2) // 2))

    line(d, (1540, 485), (1640, 485))
    line(d, (1540, 675), (1640, 730))

    d.rounded_rectangle((430, 1240, 2070, 1305), radius=14, fill=(245, 248, 252), outline=(210, 220, 235), width=2)
    d.text((465, 1260), "Admin monitors upload statistics, classification results, risk distribution, recent records, and blocked posts.", font=SMALL, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
