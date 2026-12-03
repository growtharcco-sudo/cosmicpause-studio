"""The channel font: Libre Baskerville (SIL Open Font License, see fonts/OFL.txt)."""
import os
from PIL import ImageFont
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
WEIGHT = {"regular": 400, "medium": 500, "semibold": 600, "bold": 700}

def font(style, size):
    """style: regular | medium | semibold | bold, optionally with '-italic' (e.g. 'regular-italic')."""
    w, _, it = style.partition("-")
    f = ImageFont.truetype(os.path.join(HERE, "LibreBaskerville-Italic.ttf" if it else "LibreBaskerville.ttf"), size)
    f.set_variation_by_axes([WEIGHT[w]])
    return f
