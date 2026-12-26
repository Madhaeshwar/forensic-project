from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import math

OUT = Path(r"C:\forensic\docs\report_assets\system_testing.png")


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


def box(draw, xy, title, body, color):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=18, fill="white", outline=color, width=4)
    draw.rounded_rectangle((x1, y1, x2, y1 + 52), radius=18, fill=color, outline=color)
    draw.rectangle((x1, y1 + 26, x2, y1 + 52), fill=color)
    w = draw.textbbox((0, 0), title, font=HEAD)[2]
    draw.text((x1 + (x2 - x1 - w) / 2, y1 + 12), title, font=HEAD, fill="white")
    y = y1 + 70
    for line in wrap(draw, body, x2 - x1 - 40):
        lw = draw.textbbox((0, 0), line, font=TEXT)[2]
        draw.text((x1 + (x2 - x1 - lw) / 2, y), line, font=TEXT, fill=(30, 30, 30))
        y += 28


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


def main():
    img = Image.new("RGB", (2200, 1350), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2200, 105), fill=NAVY)
    d.text((60, 27), "Figure 4.1: System Testing Diagram", font=TITLE, fill="white")

    nodes = [
        ((120, 220, 520, 390), "Test Input", "Real images, AI morphed images, manually edited images", BLUE),
        ((700, 160, 1100, 330), "Unit Testing", "Upload validation, metadata extraction, forensic functions", GREEN),
        ((700, 420, 1100, 590), "Integration Testing", "Frontend, Flask APIs, CNN model, MongoDB connection", ORANGE),
        ((1280, 160, 1680, 330), "Functional Testing", "Sign-in, upload, analyze, result page, dashboard", PURPLE),
        ((1280, 420, 1680, 590), "System Testing", "End-to-end flow from image selection to allow/block decision", RED),
        ((700, 760, 1100, 930), "Result Verification", "Check risk level, action, reasons, heatmap and database record", BLUE),
        ((1280, 760, 1680, 930), "Final Output", "Low Risk: Allowed or High Risk: Blocked", GREEN),
    ]

    for xy, title, body, color in nodes:
        box(d, xy, title, body, color)

    arrow(d, (520, 305), (700, 245))
    arrow(d, (520, 305), (700, 505))
    arrow(d, (1100, 245), (1280, 245))
    arrow(d, (1100, 505), (1280, 505))
    arrow(d, (1480, 590), (900, 760))
    arrow(d, (1100, 845), (1280, 845))

    # Test case list
    d.rounded_rectangle((120, 1030, 2080, 1235), radius=18, fill=GRAY, outline=(210, 220, 235), width=2)
    d.text((160, 1060), "Major Test Cases:", font=HEAD, fill=NAVY)
    cases = [
        "Normal real photo -> Allowed",
        "Simple filter / light edit -> Allowed",
        "Single-face AI morphed image -> Blocked",
        "Manual morph / copy-paste edit -> Blocked",
        "Multi-face morph comparison image -> Blocked",
        "Admin dashboard statistics -> Updated correctly",
    ]
    x, y = 160, 1110
    for i, item in enumerate(cases):
        d.text((x, y), f"• {item}", font=TEXT, fill=(30, 30, 30))
        y += 35
        if i == 2:
            x, y = 1020, 1110

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
