"""The page background ripples away from a card and breaks into pixels.

The background around the card is cut into small square tiles in its own colours, with its own little stars on
them. A wave runs outwards through the tiles: each one lifts, catches the light, drops and shows its shaded side,
and near the card some sink out of sight. The wave is drawn as a strip of frames that loops seamlessly.
"""
import base64
import math
import random
import struct
import zlib
from functools import lru_cache

from looks.paint import paint_rgb

PX = 2                      # one drawn pixel, in screen pixels
TILE = 4                    # a tile is 4x4 of them
FRAMES = 30
WAVE = 13.0                 # from crest to crest, in drawn pixels
FACE, LIGHT, SHADE = (239, 237, 232), (255, 255, 254), (222, 221, 214)      # the page's own cream, lit and shaded
WALL, FLOOR = (186, 196, 190), (213, 217, 209)                              # a tile's side, and what's under it
STAR, MINT = (148, 184, 174), (104, 220, 175)

FACE, LIGHT, SHADE, WALL, FLOOR, STAR, MINT = map(paint_rgb, (FACE, LIGHT, SHADE, WALL, FLOOR, STAR, MINT))


def _mix(a, b, t):
    t = max(0., min(1., t))
    return tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def _png(w: int, h: int, px: dict) -> str:
    rows = []
    for y in range(h):
        row = bytearray(w * 4)
        for x in range(w):
            c = px.get((x, y))
            if c:
                row[x * 4:x * 4 + 4] = bytes(c)
        rows.append(b"\0" + bytes(row))
    part = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    data = (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + part(b"IDAT", zlib.compress(b"".join(rows), 9)) + part(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(data).decode()


@lru_cache(maxsize=None)
def ripple_strip(w: int, h: int, box_w: int, box_h: int, seed: int = 4) -> str:
    """FRAMES pictures of w x h pixels side by side, around a centred box of box_w x box_h pixels."""
    rnd = random.Random(seed)
    x0, y0 = (w - box_w) // 2, (h - box_h) // 2
    x1, y1 = x0 + box_w, y0 + box_h
    far = min(x0, y0) - 2
    lobes = [(n, rnd.uniform(0, 6.3), a) for n, a in ((1, .5), (3, .6), (5, .5), (8, .3))]
    ex, ey = x0 + box_w * .7, y0 + box_h * .9                  # the wave starts off-centre, so it crosses the edges at a slant
    tiles = []
    for ty in range(y0 % TILE - TILE, h, TILE):
        for tx in range(x0 % TILE - TILE, w, TILE):
            cx, cy = tx + TILE / 2, ty + TILE / 2
            dx, dy = cx - min(max(cx, x0), x1), cy - min(max(cy, y0), y1)
            d = math.hypot(dx, dy)
            ang = math.atan2((cy - h / 2) * box_w / box_h, cx - w / 2)      # it breaks further here, less there
            swell = sum(a * math.sin(n * ang + o) for n, o, a in lobes)
            reach = far * min(1, max(.1, .5 + .42 * swell + rnd.uniform(-.14, .14)))
            run = math.hypot((cx - ex) * .55, cy - ey)
            if d < reach and (d > 0 or min(cx - x0, x1 - cx, cy - y0, y1 - cy) < TILE * 2):
                env = (1 - d / reach) ** .6
                tiles.append((tx, ty, run, env, dx / (d or 1), dy / (d or 1), rnd.uniform(-.8, .8), rnd.uniform(.55, 1.25),
                              rnd.random() < .5 * env, (tx // TILE + ty // TILE) % 2 == 0 and rnd.random() < .75))
    px = {}
    for f in range(FRAMES):
        frame = {}
        drawn = []
        for tx, ty, d, env, ux, uy, jit, amp, loose, star in tiles:
            ph = 2 * math.pi * (d / WAVE - f / FRAMES) + jit
            drawn.append((math.sin(ph) * amp * env, math.cos(ph) * env, tx, ty, env, ux, uy, loose, star))
            a = int(255 * min(1, env * 1.7))                   # the gap a moving tile leaves behind
            for y in range(TILE):
                for x in range(TILE):
                    frame[tx + x, ty + y] = (*_mix(FACE, FLOOR, env * 1.5), a)
        for high, slope, tx, ty, env, ux, uy, loose, star in sorted(drawn):
            if loose and high < -.12:
                continue                                       # sunk: only the gap is left
            up = round(max(0, high) * 3.2)
            ox, oy = tx + round(ux * high * 3), ty + round(uy * high * 3) - up
            face = _mix(FACE, LIGHT, high * 1.2) if high > 0 else _mix(FACE, SHADE, -high * 1.2)
            face = _mix(face, SHADE, slope * .45)
            a = int(255 * min(1, env * 1.7))
            for x in range(TILE):
                for y in range(TILE + up):
                    if y >= TILE:
                        c = _mix(FACE, WALL, env * 1.4)
                    elif high > .1 and (y == 0 or x == 0):
                        c = LIGHT
                    elif x == TILE - 1 or y == TILE - 1:
                        c = _mix(face, WALL, .38 * env + .1)
                    else:
                        c = face
                    frame[ox + x, oy + y] = (*c, a)
            if star:
                frame[ox + 1, oy + 1] = (*_mix(STAR, MINT, high * 2.2), a)
                if high > .3:                                  # the crest sets its star alight
                    for x, y in ((0, 1), (2, 1), (1, 0), (1, 2)):
                        frame[ox + x, oy + y] = (*MINT, a)
        for (x, y), c in frame.items():
            if 0 <= x < w and 0 <= y < h:
                px[f * w + x, y] = c
    return _png(w * FRAMES, h, px)
