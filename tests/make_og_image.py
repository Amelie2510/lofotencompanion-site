#!/usr/bin/env python3
"""Make og-image.png, the 1200 x 630 picture shown when a link is shared.

Usage: python3 tests/make_og_image.py [source-icon.png]
Without an argument it uses icon.png from the repo root. A larger copy of
the same icon (e.g. the 512 px Play Store icon of the app) gives a sharper
result. Writes og-image.png to the repo root. Needs Pillow and the Inter
font (SIL OFL); the font is only rasterised, never shipped.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT = 1200, 630
NAVY = (0x0E, 0x3A, 0x53)
WHITE = (0xFF, 0xFF, 0xFF)
SAND = (0xEA, 0xE7, 0xE1)
ICON_SIZE = 240
ICON_X = 120
GAP = 56
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
TITLE = "Lofoten Companion"
SUBTITLE = "The travel app for Lofoten"


def rounded_icon(source, size):
    icon = Image.open(source).convert("RGB")
    icon = icon.resize((size, size), Image.Resampling.LANCZOS)
    # Draw the mask at 4x and scale it down for smooth corners.
    scale = 4
    mask = Image.new("L", (size * scale, size * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * scale - 1, size * scale - 1),
        radius=size * scale // 4, fill=255)
    return icon, mask.resize((size, size), Image.Resampling.LANCZOS)


def make(source, target):
    img = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
    icon, mask = rounded_icon(source, ICON_SIZE)
    img.paste(icon, (ICON_X, (HEIGHT - ICON_SIZE) // 2), mask)

    draw = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(str(FONT_DIR / "Inter-SemiBold.otf"), 72)
    sub_font = ImageFont.truetype(str(FONT_DIR / "Inter-Regular.otf"), 40)
    x = ICON_X + ICON_SIZE + GAP
    title_box = draw.textbbox((0, 0), TITLE, font=title_font)
    sub_box = draw.textbbox((0, 0), SUBTITLE, font=sub_font)
    line_gap = 20
    block = (title_box[3] - title_box[1]) + line_gap + (sub_box[3] - sub_box[1])
    y = (HEIGHT - block) // 2
    draw.text((x, y - title_box[1]), TITLE, font=title_font, fill=WHITE)
    y += title_box[3] - title_box[1] + line_gap
    draw.text((x, y - sub_box[1]), SUBTITLE, font=sub_font, fill=SAND)

    right = x + max(title_box[2], sub_box[2])
    if right > WIDTH - 60:
        raise SystemExit(f"text reaches x={right}, closer than 60 px to the edge")
    img.save(target, "PNG", optimize=True)


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "icon.png"
    target = ROOT / "og-image.png"
    make(source, target)
    print(f"wrote {target} ({target.stat().st_size} bytes) from {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
