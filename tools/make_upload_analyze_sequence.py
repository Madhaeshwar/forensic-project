from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os

OUT = Path(r"C:\forensic\docs\report_assets\upload_analyze_sequence.png")


def font(size, bold=False):
    choices = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for p in choices:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


TITLE = font(40, True)
HEAD = font(22, True)
TEXT = font(18)
SMALL = font(15)

NAVY = (18, 42, 72)
BLUE = (38, 110, 180)
GREEN = (38, 145, 86)
ORANGE = (220, 130, 35)
PURPLE = (150, 80, 180)
RED = (190, 80, 80)
GRAY = (245, 247, 250)
LINE = (50, 75, 115)


def header(draw, x, title, color):
    draw.rounded_rectangle((x - 112, 165, x + 112, 230), radius=12, fill=color, outline=color)
    lines = title.split("\\n")
    y = 174 if len(lines) > 1 else 187
    for line in lines:
        w = draw.textbbox((0, 0), line, font=HEAD)[2]
        draw.text((x - w / 2, y), line, font=HEAD, fill="white")
        y += 24
    draw.line((x, 230, x, 1280), fill=(150, 160, 175), width=3)


def activation(draw, x, y1, y2, color):
    draw.rounded_rectangle((x - 10, y1, x + 10, y2), radius=5, fill=color, outline=color)


def arrow(draw, x1, y, x2, text, dashed=False, color=LINE):
    if dashed:
        dist = abs(x2 - x1)
        steps = max(1, int(dist // 18))
        for i in range(0, steps, 2):
            a = x1 + (x2 - x1) * i / steps
            b = x1 + (x2 - x1) * min(i + 1, steps) / steps
            draw.line((a, y, b, y), fill=color, width=3)
    else:
        draw.line((x1, y, x2, y), fill=color, width=4)
    direction = 1 if x2 > x1 else -1
    draw.polygon([(x2, y), (x2 - direction * 16, y - 9), (x2 - direction * 16, y + 9)], fill=color)
    mx = (x1 + x2) / 2
    bbox = draw.textbbox((0, 0), text, font=SMALL)
    w = bbox[2] - bbox[0]
    draw.rounded_rectangle((mx - w / 2 - 9, y - 32, mx + w / 2 + 9, y - 8), radius=7, fill="white", outline=(210, 220, 235))
    draw.text((mx - w / 2, y - 29), text, font=SMALL, fill=NAVY)


def main():
    img = Image.new("RGB", (2300, 1400), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2300, 105), fill=NAVY)
    d.text((60, 27), "Figure 3.4: Sequence Diagram for Upload and Analyze Module", font=TITLE, fill="white")

    xs = {
        "user": 150,
        "upload": 470,
        "api": 800,
        "forensic": 1130,
        "model": 1460,
        "db": 1790,
        "result": 2120,
    }
    header(d, xs["user"], "User", GREEN)
    header(d, xs["upload"], "Upload\\nPage", BLUE)
    header(d, xs["api"], "Flask\\nAPI", ORANGE)
    header(d, xs["forensic"], "Forensic\\nModule", PURPLE)
    header(d, xs["model"], "CNN\\nModel", RED)
    header(d, xs["db"], "MongoDB", GREEN)
    header(d, xs["result"], "Result\\nPage", BLUE)

    activation(d, xs["upload"], 320, 1160, BLUE)
    activation(d, xs["api"], 430, 1120, ORANGE)
    activation(d, xs["forensic"], 610, 790, PURPLE)
    activation(d, xs["model"], 810, 955, RED)
    activation(d, xs["db"], 980, 1090, GREEN)
    activation(d, xs["result"], 1140, 1260, BLUE)

    arrow(d, xs["user"], 330, xs["upload"], "Select image")
    arrow(d, xs["upload"], 430, xs["api"], "POST /api/upload")
    arrow(d, xs["api"], 520, xs["upload"], "Return filename", dashed=True)
    arrow(d, xs["upload"], 610, xs["api"], "POST /api/analyze")
    arrow(d, xs["api"], 700, xs["forensic"], "Run metadata + forensic checks")
    arrow(d, xs["forensic"], 790, xs["api"], "Forensic scores", dashed=True)
    arrow(d, xs["api"], 880, xs["model"], "Predict with CNN")
    arrow(d, xs["model"], 955, xs["api"], "Class + confidence", dashed=True)
    arrow(d, xs["api"], 1030, xs["api"] + 1, "Calculate risk: Low / High", color=(150, 70, 30))
    arrow(d, xs["api"], 1090, xs["db"], "Save analysis record")
    arrow(d, xs["db"], 1160, xs["api"], "Analysis ID", dashed=True)
    arrow(d, xs["api"], 1225, xs["result"], "Redirect /result?id=...")
    arrow(d, xs["result"], 1290, xs["user"], "Show allowed or blocked result", dashed=True)

    d.rounded_rectangle((110, 1320, 2190, 1375), radius=14, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((145, 1337), "The post is not published until the backend completes CNN prediction, forensic analysis, risk decision, and database storage.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
