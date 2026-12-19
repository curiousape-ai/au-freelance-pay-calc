#!/usr/bin/env python3
"""Render the static og:image (1200x630 PNG) into scripts/embedded/og.png."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "embedded" / "og.png"
W, H = 1200, 630
BG = (11, 18, 32)       # --bg
ACCENT = (61, 214, 198)  # --accent
TEXT = (232, 238, 249)   # --text
MUTED = (154, 171, 196)  # --muted
BLUE = (91, 140, 255)    # --accent2

FONT_CANDIDATES = [
    Path("/System/Library/Fonts/Helvetica.ttc"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]
BOLD_CANDIDATES = [
    Path("/System/Library/Fonts/Helvetica.ttc"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
]


def _first_font(paths):
    for path in paths:
        if path.exists():
            return path
    raise FileNotFoundError("No usable TrueType font found for the OG image")


def font(size, bold=False):
    path = _first_font(BOLD_CANDIDATES if bold else FONT_CANDIDATES)
    if path.suffix == ".ttc":
        return ImageFont.truetype(str(path), size, index=1 if bold else 0)
    return ImageFont.truetype(str(path), size)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# subtle accent bar
d.rectangle([0, H - 12, W, H], fill=ACCENT)

d.text((80, 90), "AU FREELANCER CALC", font=font(40, bold=True), fill=ACCENT)
d.text((80, 210), "Day rate to annual to take-home", font=font(44, bold=True), fill=TEXT)
d.text((80, 320), "$800/day ≈ $126,290 take-home (FY2026-27)", font=font(40), fill=BLUE)
d.text((80, 430), "ATO brackets + Medicare · GST in/ex · estimate only", font=font(32), fill=MUTED)

img.save(OUT)
print("wrote", OUT)
