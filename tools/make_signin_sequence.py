from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\signin_sequence.png")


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
TEXT = font(21)
SMALL = font(18)

NAVY = (18, 42, 72)
BLUE = (38, 110, 180)
GREEN = (38, 145, 86)
PURPLE = (150, 80, 180)
ORANGE = (220, 130, 35)
GRAY = (245, 247, 250)
LINE = (50, 75, 115)


def header(draw, x, title, color):
    draw.rounded_rectangle((x - 135, 170, x + 135, 235), radius=14, fill=color, outline=color)
    w = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x - w / 2, 190), title, font=HEAD, fill="white")
    draw.line((x, 235, x, 1120), fill=(150, 160, 175), width=3)


def arrow(draw, x1, y, x2, text, dashed=False):
    if dashed:
        steps = max(1, int(abs(x2 - x1) // 20))
        for i in range(0, steps, 2):
            a = x1 + (x2 - x1) * i / steps
            b = x1 + (x2 - x1) * min(i + 1, steps) / steps
            draw.line((a, y, b, y), fill=LINE, width=4)
    else:
        draw.line((x1, y, x2, y), fill=LINE, width=4)
    direction = 1 if x2 > x1 else -1
    draw.polygon([(x2, y), (x2 - direction * 18, y - 10), (x2 - direction * 18, y + 10)], fill=LINE)
    mx = (x1 + x2) / 2
    bbox = draw.textbbox((0, 0), text, font=SMALL)
    w = bbox[2] - bbox[0]
    draw.rounded_rectangle((mx - w / 2 - 10, y - 35, mx + w / 2 + 10, y - 9), radius=7, fill="white", outline=(210, 220, 235))
    draw.text((mx - w / 2, y - 32), text, font=SMALL, fill=NAVY)


def activation(draw, x, y1, y2, color=BLUE):
    draw.rounded_rectangle((x - 12, y1, x + 12, y2), radius=6, fill=color, outline=color)


def main():
    img = Image.new("RGB", (1900, 1250), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1900, 105), fill=NAVY)
    d.text((60, 27), "Figure 3.3: Sequence Diagram for Sign-in Module", font=TITLE, fill="white")

    xs = {
        "user": 210,
        "frontend": 650,
        "storage": 1100,
        "feed": 1550,
    }
    header(d, xs["user"], "User", GREEN)
    header(d, xs["frontend"], "Sign-in Page", BLUE)
    header(d, xs["storage"], "Local Storage", PURPLE)
    header(d, xs["feed"], "Feed Page", ORANGE)

    # Activation bars
    activation(d, xs["frontend"], 330, 980)
    activation(d, xs["storage"], 520, 680, PURPLE)
    activation(d, xs["feed"], 790, 980, ORANGE)

    arrow(d, xs["user"], 340, xs["frontend"], "Open application")
    arrow(d, xs["frontend"], 430, xs["user"], "Display sign-in form", dashed=True)
    arrow(d, xs["user"], 520, xs["frontend"], "Enter username and submit")
    arrow(d, xs["frontend"], 610, xs["storage"], "Save user session")
    arrow(d, xs["storage"], 690, xs["frontend"], "Session saved", dashed=True)
    arrow(d, xs["frontend"], 790, xs["feed"], "Navigate to feed")
    arrow(d, xs["feed"], 880, xs["frontend"], "Load allowed posts", dashed=True)
    arrow(d, xs["frontend"], 970, xs["user"], "Show feed page", dashed=True)

    d.rounded_rectangle((110, 1125, 1790, 1190), radius=14, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((145, 1145), "Sign-in is used to start the social media workflow. After sign-in, the user can upload images for pre-upload screening.", font=TEXT, fill=NAVY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
