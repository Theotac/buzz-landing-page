"""THE PAINT BUCKET: repaints the whole website in another colour. Pick it with COLOUR in settings.py.

Everything is drawn in mint, navy and cream. On its way to the screen, this swaps those for shades of the chosen
colour. The example websites, the blue chat bubbles and Buzz's flames keep their own colours.
"""
import base64
import colorsys
import re
from functools import lru_cache

from missions.words import STYLES
from settings import COLOUR

KEEP = {h.upper() for h in re.findall(r"#[0-9a-fA-F]{6}\b", str(STYLES))} - {"#FFFFFF"}
HEX = re.compile(r"(?<!&)(#|%23)([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")
DRAWING = re.compile(r"(data:image/svg\+xml;base64,)([A-Za-z0-9+/=]+)")     # Buzz, the rockets and the icons
RGB = re.compile(r"(rgba?\()(\d+), ?(\d+), ?(\d+)")


def paint_rgb(rgb: tuple) -> tuple:
    """One colour in, its pink version out."""
    if COLOUR != "pink":
        return rgb
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
    h *= 360
    if 135 <= h <= 180 and s > .2:                     # mint and green
        h, s = 333, min(1, s + .25)
        l = l + .04 if l > .45 else l
    elif 205 <= h <= 240 and l < .32 and s > .2:        # navy
        h, l, s = 325, l + .03, .5
    elif 205 <= h <= 240 and s < .35:                   # blue-grey text and lines
        h, s = 330, s + .06
    elif 25 <= h <= 75 and l > .72 and s < .5:          # the cream page
        h, l, s = 338, l + (1 - l) * .12, .75
    elif 75 < h < 205 and l > .7:                       # the ripple's green-grey shadows
        h, s = 338, .4
    else:
        return rgb
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(h / 360, l, s))


def _hex(m: re.Match) -> str:
    c = m[2] if len(m[2]) == 6 else "".join(x * 2 for x in m[2])
    if "#" + c.upper() in KEEP:
        return m[0]
    old = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    new = paint_rgb(old)
    return m[0] if new == old else m[1] + "%02X%02X%02X" % new


@lru_cache(maxsize=128)
def paint(page: str) -> str:
    """Repaint a piece of the website (HTML or CSS)."""
    if COLOUR != "pink":
        return page
    page = DRAWING.sub(lambda m: m[1] + base64.b64encode(HEX.sub(_hex, base64.b64decode(m[2]).decode()).encode()).decode(), page)
    page = HEX.sub(_hex, page)
    return RGB.sub(lambda m: m[1] + ",".join(map(str, paint_rgb(tuple(int(m[i]) for i in (2, 3, 4))))), page)
