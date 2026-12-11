"""
GR-1: server-side PNG share cards (Pillow). Text runs in Bangla and Latin script are drawn with their own vendored
OFL fonts (growth/fonts). Bangla needs complex shaping (libraqm, which Pillow loads with the system fribidi); without
it the caller renders the English card instead (bangla_supported()).
"""

import io
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

FONTS = Path(__file__).resolve().parent / "fonts"
LATIN_FONT = FONTS / "NotoSans-Variable.ttf"
BANGLA_FONT = FONTS / "NotoSansBengali-Variable.ttf"
SIZES = {"wide": (1200, 630), "square": (1080, 1080)}
THEMES = {
    "skin": ((253, 242, 236), (196, 98, 72)),
    "suit": ((236, 240, 247), (40, 58, 94)),
    "capsule": ((240, 246, 238), (52, 104, 66)),
}
INK, MUTED = (33, 33, 33), (96, 96, 96)
_BANGLA = re.compile(r"([ঀ-৿‌‍]+(?:[\s।॥]+[ঀ-৿‌‍]+)*)")


def bangla_supported():
    return bool(features.check("raqm"))


@lru_cache(maxsize=32)
def _font(bangla, size, bold):
    engine = ImageFont.Layout.RAQM if bangla_supported() else ImageFont.Layout.BASIC
    font = ImageFont.truetype(str(BANGLA_FONT if bangla else LATIN_FONT), size, layout_engine=engine)
    try:
        font.set_variation_by_name("Bold" if bold else "Regular")
    except (OSError, ValueError):
        pass
    return font


def _runs(text):
    """[(is_bangla, piece), ...] so each script gets its own font."""
    return [(bool(_BANGLA.fullmatch(piece)), piece) for piece in _BANGLA.split(text) if piece]


def _width(text, size, bold):
    return sum(_font(bangla, size, bold).getlength(piece) for bangla, piece in _runs(text))


def _draw(draw, xy, text, size, bold, fill):
    x, y = xy
    for bangla, piece in _runs(text):
        font = _font(bangla, size, bold)
        draw.text((x, y), piece, font=font, fill=fill)
        x += font.getlength(piece)


def _wrap(text, size, bold, width, max_lines):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if _width(candidate, size, bold) <= width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    return lines


def render(kind, size_key, title, lines, footer, swatch=None):
    """
    A PNG (bytes). kind: skin | suit | capsule (the colour theme); size_key: wide (1200x630) | square (1080x1080);
    lines: [(label, value)]; swatch: an optional "#rrggbb" colour block (the suit colour).
    """
    width, height = SIZES[size_key]
    background, accent = THEMES[kind]
    image = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(image)
    margin = 64
    draw.rectangle((0, 0, 18, height), fill=accent)
    y = margin
    for row in _wrap(title, 60, True, width - 2 * margin, 2):
        _draw(draw, (margin, y), row, 60, True, accent)
        y += 80
    y += 16
    room = height - y - 120
    per_line = 56
    for label, value in lines[: max(1, room // per_line)]:
        text = f"{label}: {value}" if label else value
        for row in _wrap(text, 36, False, width - 2 * margin - (140 if swatch else 0), 2):
            if y > height - 150:
                break
            _draw(draw, (margin, y), row, 36, False, INK)
            y += per_line
    if swatch:
        draw.rounded_rectangle((width - margin - 110, margin + 100, width - margin, margin + 210), radius=16, fill=swatch,
                               outline=accent, width=3)
    _draw(draw, (margin, height - 90), footer, 28, False, MUTED)
    out = io.BytesIO()
    image.save(out, format="PNG", compress_level=6)      # GR-1 review H1: optimize=True costs several times the CPU
    return out.getvalue()
