"""THE DRAWINGS: Buzz, his rocket, the moon and the little icons, as pixel art.

Each sprite is a list of rows; every character is one pixel, coloured by PALETTE ('.' is empty).
"""
import base64
from functools import lru_cache

PALETTE = {
    "k": "#16203B",  # outline (LearnEAI navy)
    "w": "#FFFFFF", "g": "#68DCAF", "G": "#227E65", "r": "#E5533D", "o": "#F29E4C",
    "y": "#F6C945", "b": "#4C7DF0", "B": "#A9C4FF", "p": "#8E6CEF", "P": "#F59BB5",
    "n": "#A0673C", "s": "#F2C29B", "e": "#B9B4AA", "E": "#E4E0D8",
}

SPRITES = {
    "books": ["..kkkkkkkk..", "..krrrrrrk..", "..kkkkkkkk..", ".kkkkkkkkk..", ".kbbbbbbbbk.",
              ".kkkkkkkkkk.", "..kkkkkkkkk.", "..kggggggggk", "..kkkkkkkkkk"],
    "chat": [".kkkkkkkkkk.", "kwwwwwwwwwwk", "kwwwwwwwwwwk", "kwkkwkkwkkwk", "kwwwwwwwwwwk",
             ".kkkkkkkkkk.", "..kwk.......", "..kk........"],
    "pan": ["...kkkkk....", "..keeeeek...", ".keewwweek..", ".kewwyywek..", ".kewwyywek..",
            ".keewwweek..", "..keeeeekkkk", "...kkkkk.nnn"],
    "phone": ["...kkkkkk...", "...kbbbbk...", "...kbBbbk...", "...kbbBbk...", "...kbbbbk...",
              "...kbbbbk...", "...kbbbbk...", "...kkkkkk...", "...kkekkk...", "...kkkkkk..."],
    "ball": ["...kkkkkk...", "..kwwkkwwk..", ".kwwkkkkwwk.", ".kwwwkkwwwk.", ".kkwwwwwwkk.", ".kkkwwwwkkk.", ".kkwwwwwwkk.", ".kwwwkkwwwk.", "..kwkkkkwk..", "...kkkkkk..."],
    "shirt": ["..kkk..kkk..", ".kbbbkkbbbk.", "kbbbbbbbbbbk", "kbbkbbbbkbbk", ".kkkbbbbkkk.",
              "...kbbbbk...", "...kbbbbk...", "...kbbbbk...", "...kkkkkk..."],
    "calendar": ["..k....k....", ".kkkkkkkkkk.", ".krrrrrrrrk.", ".kkkkkkkkkk.", ".kwwwwwwwwk.",
                 ".kwkwkwkwwk.", ".kwwwwwwwwk.", ".kwkwkwgggk.", ".kwwwwwgggk.", ".kkkkkkkkkk."],
    "bell": [".....kk.....", "....kyyk....", "...kyyyyk...", "..kyyyyyyk..", "..kyyyyyyk..",
             "..kyyyyyyk..", ".kyyyyyyyyk.", "kkkkkkkkkkkk", ".....kk....."],
    "link": ["....k..k....", "....k..k....", "...kkkkkk...", "...kggggk...", "...kggggk...", "....kggk....", ".....kk.....", ".....kk.....", ".....kkkkk.."],
    "puzzle": ["....kk......", "...kggk.....", ".kkkggkkkk..", ".kggggggggk.", ".kggggggggkk",
               ".kgggggggggk", ".kggggggggkk", ".kggggggggk.", ".kkkkggkkkk.", "....kk......"],
    "people": ["..kkk..kkk..", ".ksssk.ksssk", ".ksssk.ksssk", "..kkk..kkk..", ".kbbbkkpppk.",
               "kbbbbkpppppk", "kbbbbkpppppk", "kkkkkkkkkkkk"],
    "cap": [".....kk.....", "...kkkkkk...", ".kkkkkkkkkk.", "kkkkkkkkkkky", ".kkkkkkkkk.y", "...kppppk..y", "...kppppk..y", "...kkkkkk.yy"],
    "check": ["kkkkkkkkkk..", "kwwwwwwwwk..", "kwwwwwwwkg..", "kwwwwwwkgk..", "kwgwwwkgkk..",
              "kwkgwkgkwk..", "kwwkggkwwk..", "kwwwkkwwwk..", "kkkkkkkkkk.."],
    "clock": ["...kkkkkk...", "..kwwwwwwk..", ".kwwwkwwwwk.", ".kwwwkwwwwk.", ".kwwwkwwwwk.",
              ".kwwwkkkkwk.", ".kwwwwwwwwk.", "..kwwwwwwk..", "...kkkkkk..."],
    "coin": ["...kkkkkk...", "..kyyyyyyk..", ".kyyykkyyyk.", ".kyykyyyyyk.", ".kyyykkyyyk.",
             ".kyyyyykyyk.", ".kyyykkyyyk.", "..kyyyyyyk..", "...kkkkkk..."],
    "camera": ["....kkk.....", ".kkkkkkkkkk.", ".keeeeeeeek.", ".keekkkkeek.", ".keekbbkeek.",
               ".keekbbkeek.", ".keekkkkeek.", ".keeeeeeeek.", ".kkkkkkkkkk."],
    "bolt": ["......kkkk..", ".....kyyk...", "....kyyk....", "...kyyk.....", "..kyyyyyyk..", "..kkkkyyk...", ".....kyk....", "....kyk.....", "...kyk......", "...kk......."],
    "swap": ["....k.......", "...kgk......", "..kgggkkkk..", "...kgggggk..", "....k....k..",
             "..k....k....", "..kgggggk...", "..kkkkgggk..", "......kgk...", ".......k...."],
    "play": [".kkkkkkkkkk.", "krrrrrrrrrrk", "krrrwrrrrrrk", "krrrwwrrrrrk", "krrrwwwrrrrk",
             "krrrwwrrrrrk", "krrrwrrrrrrk", "krrrrrrrrrrk", ".kkkkkkkkkk."],
    "cart": ["k...........", "kk..........", ".kkkkkkkkkk.", ".kgggggggk..", ".kgggggggk..",
             "..kgggggk...", "..kkkkkkk...", "...k...k....", "..kkk.kkk..."],
    "star": [".....kk.....", "....kyyk....", "....kyyk....", "kkkkyyyykkkk", ".kyyyyyyyyk.",
             "..kyyyyyyk..", "..kyykkyyk..", ".kyk....kyk.", ".kk......kk."],
    "hourglass": [".kkkkkkkkkk.", "..kwwwwwwk..", "...kyyyyk...", "....kyyk....", "....kyyk....",
                  "...kwwwwk...", "..kwyyyywk..", ".kkkkkkkkkk."],
    "nosign": ["...rrrrrr...", "..rrwwwwrr..", ".rrrwwwwwrr.", ".rwrrwwwwwr.", ".rwwrrwwwwr.",
               ".rwwwrrwwwr.", ".rwwwwrrwwr.", ".rwwwwwrrwr.", ".rrwwwwwrrr.", "..rrwwwwrr..",
               "...rrrrrr..."],
    "chart": [".........kk.", ".........kgk", ".....kk..kgk", ".....kbk.kgk", ".kk..kbk.kgk",
              ".kpk.kbk.kgk", ".kpk.kbk.kgk", "kkkkkkkkkkkk"],
    "flame": [".....k......", "....kok.....", "....kook....", "...koook.k..", "..kooyookok.",
              "..koyyyook..", "..koyyyyok..", "..koyyyyok..", "...koyyok...", "....kkkk...."],
    "gift": ["...kk.kk....", "....kkk.....", ".kkkkkkkkkk.", ".kppppyppppk", ".kkkkkykkkkk",
             ".kppppypppk.", ".kppppypppk.", ".kppppypppk.", ".kkkkkkkkkk."],
    "laptop": ["..kkkkkkkk..", "..kbbbbbbk..", "..kbBbbbbk..", "..kbbbbbbk..", "..kkkkkkkk..",
               ".keeeeeeeek.", "kkkkkkkkkkkk"],
    "pin": ["...kkkkk....", "..krrrrrk...", ".krrwwwrrk..", ".krrwwwrrk..", ".krrrrrrrk..",
            "..krrrrrk...", "...krrrk....", "....krk.....", ".....k......"],
    "target": ["..kkkkkkkk..", ".krrrrrrrrk.", ".krwwwwwwrk.", ".krwrrrrwrk.", ".krwrkkrwrk.",
               ".krwrkkrwrk.", ".krwrrrrwrk.", ".krwwwwwwrk.", ".krrrrrrrrk.", "..kkkkkkkk.."],
    "shield": [".kkkkkkkkkk.", ".kbbbbbbbbk.", ".kbbbwwbbbk.", ".kbbwwwwbbk.", ".kbbbwwbbbk.",
               "..kbbbbbbk..", "...kbbbbk...", "....kbbk....", ".....kk....."],
    "tag": ["....kkkkkkk.", "...kyyyyyyk.", "..kyykyyyyk.", ".kyyyyyyyyk.", "kyyyyyyyyyk.",
            ".kyyyyyyyyk.", "..kyyyyyyyk.", "...kkkkkkkk."],
    "sprout": ["..kk....kk..", ".kggk..kggk.", ".kgggkkgggk.", "..kkggggkk..", ".....kk.....",
               ".....kk.....", "..kkkkkkkk..", "..knnnnnnk..", "...knnnnk...", "...kkkkkk..."],
    "backpack": ["....kkkk....", "...k....k...", "..kkkkkkkk..", ".koooooooook", ".kookkkkook.",
                 ".kooooooook.", ".kookkkkook.", ".kooooooook.", ".kkkkkkkkkk."],
    "apple": ["......kk....", ".....kG.....", "..kkk.kkk...", ".krrrkrrrk..", "krrwrrrrrrk.",
              "krrrrrrrrrk.", "krrrrrrrrrk.", ".krrrrrrrk..", "..kkk.kkk..."],
    "pizza": ["kkkkkkkkkkkk", "kooooooooook", ".kyyryyyryk.", "..kyyyyyyk..", "...kyryyk...",
              "....kyyk....", ".....kk....."],
    "house": [".....kk.....", "....krrk....", "...krrrrk...", "..krrrrrrk..", ".krrrrrrrrk.",
              "kkkkkkkkkkkk", ".kwwwwwwwwk.", ".kwbbwwkkwk.", ".kwbbwwknwk.", ".kwwwwwknwk.",
              ".kkkkkkkkkk."],
    "gamepad": ["..kkkkkkkk..", ".kppppppppk.", "kppkppppprpk", "kpkkkpprpppk", "kppkpppppppk",
                "kpppkkkkpppk", ".kppk..kppk.", "..kk....kk.."],
    "trophy": [".kkkkkkkkkk.", "kkyyyyyyyykk", "k.kyyyyyyk.k", ".kkyyyyyykk.", "...kyyyyk...",
               "....kyyk....", ".....kk.....", "....kyyk....", "...kkkkkk..."],
    "globe": ["...kkkkkk...", "..kbbggbbk..", ".kbggggbbbk.", ".kbbgggbbgk.", ".kbbbgbbggk.",
              ".kbbbbbbggk.", ".kggbbbbbbk.", "..kggbbbbk..", "...kkkkkk..."],
    "bag": ["....kkkk....", "...k....k...", "..kkkkkkkk..", "..kPPPPPPk..", "..kPPPPPPk..",
            "..kPPPPPPk..", "..kPPPPPPk..", "..kkkkkkkk.."],
}


@lru_cache(maxsize=None)
def sprite_uri(name: str) -> str:
    """The sprite as an SVG data URI, padded to a centred 12x12 square with crisp pixels."""
    rows = SPRITES[name]
    size = max(12, len(rows), max(len(r) for r in rows))
    top = (size - len(rows)) // 2
    left = (size - max(len(r) for r in rows)) // 2
    rects = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in PALETTE:
                rects.append(f"<rect x='{x + left}' y='{y + top}' width='1.02' height='1.02' fill='{PALETTE[ch]}'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {size} {size}' "
           f"shape-rendering='crispEdges'>{''.join(rects)}</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# The chat buddy: a little astronaut in LearnEAI's colours (navy outline, white suit, mint visor)
# who hops on the answer box.
GUY = ["....kkkk....",
       "..kkwwwwkk..",
       ".kwwwwwwwwk.",
       ".kwkkkkkkwk.",
       "kwkggggwgkwk",
       "kwkgggggGkwk",
       "kwkGgggGGkwk",
       ".kwkkkkkkwk.",
       "..kwwwwwwk..",
       ".kkwwggwwkk.",
       "kwkwwGGwwkwk",
       "kkkwwwwwwkkk",
       "..kwwkkwwk..",
       "..kkk..kkk.."]
SPRITES["guy"] = GUY


def _poses():
    """Three 16x16 poses of the astronaut: standing, waving, and looking through a telescope."""
    stand = [list(".." + r + "..") for r in GUY] + [list("." * 16) for _ in range(2)]
    wave = [r[:] for r in stand]
    for y in (10, 11):                   # right arm leaves his side...
        wave[y][12] = wave[y][13] = "."
    wave[10][11] = "k"
    wave[11][11] = "k"
    for y in range(3, 11):               # ...and goes up in the air
        wave[y][13], wave[y][14], wave[y][15] = "k", "w", "k"
    wave[2][13] = wave[2][14] = wave[2][15] = "k"
    wave[10][12], wave[10][13] = "w", "w"
    wave[11][12] = wave[11][13] = wave[11][14] = wave[11][15] = "k"
    scope = [r[:] for r in stand]       # a telescope from his visor, pointing up and right
    for y, x, c in [(5, 12, "k"), (5, 13, "k"), (4, 12, "k"), (4, 13, "G"), (4, 14, "k"), (3, 13, "k"),
                    (3, 14, "G"), (3, 15, "k"), (2, 14, "k"), (2, 15, "g"), (1, 15, "k"), (6, 12, "k")]:
        scope[y][x] = c
    return {"guy16": stand, "wave16": wave, "scope16": scope}


for _n, _g in _poses().items():
    SPRITES[_n] = ["".join(r) for r in _g]


# A pixel rocket to match the astronaut: navy outline, white body, mint window and fins.
_RK = [".....kk.....",
       "....kwwk....",
       "...kwwwwk...",
       "..kwwwwwwk..",
       "..kwwkkwwk..",
       "..kwkggkwk..",
       "..kwkgGkwk..",
       "..kwwkkwwk..",
       "..kwwwwwwk..",
       ".kkwwwwwwkk.",
       "kgkwwwwwwkgk",
       "kggkwwwwkggk",
       "kggkkkkkkggk",
       "kkk.kGGk.kkk",
       "....kkkk...."]
_FIRE = ["...yyyy.....", "...yggy.....", "....gg......", "....g......."]
SPRITES["rocket"] = [r for r in _RK] + ["." * 12] * 5
SPRITES["rocketf"] = [r for r in _RK] + ["." * 12] + ["." + f[:-1] for f in _FIRE]


def _telescope():
    """A pixel telescope on a tripod, tube pointing up and to the right (16x16)."""
    g = [["."] * 16 for _ in range(16)]
    # tube: from the eyepiece (lower left) up to the lens (upper right), 3 pixels thick
    for i in range(0, 11):
        cx, cy = 3 + i, 9 - i * 0.62
        for dy in (-1, 0, 1):
            y = round(cy + dy)
            if 0 <= y < 16:
                g[y][cx] = "w"
    for i in (5, 6):                         # a mint band round the middle
        cy = 9 - i * 0.62
        for dy in (-1, 0, 1):
            g[round(cy + dy)][3 + i] = "g"
    g[2][13], g[3][13], g[1][13] = "B", "B", "B"   # the lens
    g[9][2], g[10][2], g[8][2] = "k", "k", "k"     # eyepiece
    # tripod from under the middle of the tube
    for y in range(8, 16):
        g[y][8] = "k"
        lx, rx = 8 - round((y - 8) * .55), 8 + round((y - 8) * .55)
        g[y][lx] = "k"
        g[y][rx] = "k"
    # navy outline round the tube
    out = [r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] in "wgB":
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 16 and 0 <= xx < 16 and g[yy][xx] == ".":
                        out[yy][xx] = "k"
    return ["".join(r) for r in out]


SPRITES["telescope"] = _telescope()


# ---- bigger 24x24 poses for the heading astronaut, so a fat, puffy (Michelin) arm fits beside his helmet.
# The arm goes out from the shoulder, bends at the elbow and holds a big round mitten up; E = soft grey creases.
_ARM = {  # row: columns 16..23
    2: "....kkk.", 3: "...kwwwk", 4: "..kwwwwk", 5: ".kwwwwwk", 6: ".kkwwwwk",
    7: "...kwwk.", 8: "...kggk.", 9: "..kwwwwk", 10: "..kEEEEk", 11: "..kwwwwk", 12: "..kwwwwk",
    13: "..kEEEEk", 14: "kkkwwwwk", 15: "wwEwwwwk", 16: "wwEwwwwk", 17: "kkkkkkk.",
}


def _big_poses():
    body = [list("......" + r + "......") for r in GUY]           # 12x14 -> 24 wide, centred
    body = [list("." * 24) for _ in range(8)] + body + [list("." * 24) for _ in range(2)]   # 24x24
    stand = [r[:] for r in body]

    def arm(shift):
        g = [r[:] for r in body]
        for y in (17, 18, 19):                                    # his own right arm leaves his side
            for x in (16, 17, 18):
                g[y][x] = "."
        g[18][15] = "k"; g[19][15] = "k"
        for y, row in _ARM.items():
            yy = y + 1
            sh = shift if y <= 8 else 0                            # the mitten tips over as he waves
            for i, c in enumerate(row):
                x = 16 + i + sh
                if c != "." and 0 <= x < 24:
                    g[yy][x] = c
        return g

    sit = [r[:] for r in body]
    sit[19] = list(".......kkkwwwwwwkkk.....")
    sit[20] = list(".........kwwwwwwwwwk....")
    sit[21] = list(".........kkkkkkkkwwk....")
    sit[22] = list("................kkk.....")
    return {"guy20": stand, "wave20a": arm(0), "wave20b": arm(-1), "hang20": arm(0), "sit20": sit}


for _n, _g in _big_poses().items():
    SPRITES[_n] = ["".join(r) for r in _g]


def _ladder(cells_w, cells_h, x0, y0, x1, y1):
    """A pixel ladder from (x0,y0) to (x1,y1) in a cells_w x cells_h grid: two navy rails, mint rungs."""
    import math
    g = [["."] * cells_w for _ in range(cells_h)]
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    for y in range(cells_h):
        for x in range(cells_w):
            cx, cy = x + .5 - x0, y + .5 - y0
            u, d = cx * ux + cy * uy, cx * nx + cy * ny
            if -.5 <= u <= L + .5:
                if abs(abs(d) - 2.2) < .62:
                    g[y][x] = "k"
                elif abs(d) < 1.7 and abs((u % 3.4) - 1.7) < .5:
                    g[y][x] = "G"
    return ["".join(r) for r in g]


def _moon(n=36):
    """A pixel crescent moon like the DreamWorks one: a big 'C' opening to the right, navy outline, soft shading.
    Also returns where the string ties on (its upper horn) and where someone would sit (low in the curve)."""
    import math
    cx, cy, R = n / 2 - .5, n / 2 - .5, n / 2 - 1.2
    ix, iy, r = cx + n * .3, cy - n * .04, R * .8
    inside = lambda x, y: math.hypot(x - cx, y - cy) <= R and math.hypot(x - ix, y - iy) > r  # noqa: E731
    g = [["."] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            if inside(x, y):
                d = (x - cx) * .45 + (y - cy) * .8      # lit from the upper left
                g[y][x] = "m" if d < 3 else "M"
    out = [r_[:] for r_ in g]
    for y in range(n):
        for x in range(n):
            if g[y][x] != "." and any(not (0 <= y + dy < n and 0 <= x + dx < n) or g[y + dy][x + dx] == "."
                                      for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "k"
    for x_, y_ in ((6, 14), (7, 14), (6, 15), (9, 22), (10, 22), (5, 20)):    # a few craters
        if out[y_][x_] in "mM":
            out[y_][x_] = "c"
    rows = ["".join(r_) for r_ in out]
    top = max(((y, x) for y in range(5) for x in range(n) if rows[y][x] != "."), key=lambda p_: p_[1])  # upper horn tip
    sx = round(ix - r * .55)                                    # low in the curve, a little left of its bottom
    sy = min(y for y in range(n) if rows[y][sx] != "." and y > cy)
    return rows, (top[1], top[0]), (sx, sy)


PALETTE.update({"m": "#FFF3C4", "M": "#F7DF8E", "c": "#EBD9A0"})
SPRITES["moon"], MOON_HORN, MOON_SEAT = _moon()


def _salute():
    """Military salute: elbow out to the side, forearm angled up, a flat mitten at the brow of his helmet."""
    g = [r[:] for r in _big_poses()["guy20"]]
    for y, x in ((17, 16), (18, 16), (18, 17), (19, 16), (19, 17)):       # his own right arm leaves his side
        g[y][x] = "."
    g[18][15] = "k"; g[19][15] = "k"
    white = {(9, 15), (9, 16), (9, 17), (9, 18), (10, 16), (10, 17), (10, 18),     # flat hand at the brow
             (12, 19), (12, 20), (13, 20), (13, 21),                                # forearm, angled out
             (14, 20), (14, 21), (15, 18), (15, 19), (15, 20),                      # the elbow
             (16, 16), (16, 17), (16, 18)}                                          # upper arm to the shoulder
    mint = {(11, 18), (11, 19)}                                                     # cuff at the wrist
    for (y, x) in white | mint:
        g[y][x] = "g" if (y, x) in mint else "w"
    out = [r[:] for r in g]
    for (y, x) in white | mint:
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if g[yy][xx] == ".":
                out[yy][xx] = "k"
    g = out
    return ["".join(r) for r in g]


SPRITES["salute20"] = _salute()


def _backs():
    """Back views for hanging off the moon by both hands: arms up, helmet seen from behind (a small mint pack on
    his back), looking straight ahead, to the left, or to the right."""
    base = _big_poses()["guy20"]

    def make(look):
        g = [r[:] for r in base]
        for y in range(11, 16):                    # no visor from behind: all helmet
            for x in range(8, 16):
                g[y][x] = "w"
        if look == "l":
            for y in (12, 13):
                g[y][8] = "g"; g[y][9] = "k"
        if look == "r":
            for y in (12, 13):
                g[y][15] = "g"; g[y][14] = "k"
        for y, xs in ((17, (7, 16)), (18, (6, 7, 16, 17)), (19, (6, 7, 16, 17))):   # side arms off
            for x in xs:
                g[y][x] = "."
        g[18][8] = "k"; g[18][15] = "k"; g[19][8] = "k"; g[19][15] = "k"
        for y in range(16, 20):                    # a little life-support pack
            for x in range(9, 15):
                g[y][x] = "k" if y in (16, 19) or x in (9, 14) else ("g" if y == 17 else "E")
        white = set()
        for x0 in (4, 17):                         # both arms straight up, mittens on top
            for y in range(6, 17):
                white |= {(y, x0), (y, x0 + 1)}
            white |= {(4, x0), (4, x0 + 1), (5, x0 - 1), (5, x0), (5, x0 + 1), (5, x0 + 2)}
        white |= {(16, 6), (16, 17), (15, 6), (15, 17)}
        for (y, x) in white:
            if g[y][x] == ".":
                g[y][x] = "w"
        out = [r[:] for r in g]
        for (y, x) in white:
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < 24 and 0 <= xx < 24 and g[yy][xx] == ".":
                    out[yy][xx] = "k"
        return ["".join(r) for r in out]
    return {"back20": make(""), "backl20": make("l"), "backr20": make("r")}


SPRITES.update(_backs())
# the moon goes pale and cool like the DreamWorks one, and we note the tip of its lower horn (where he catches himself)
PALETTE.update({"m": "#F3F6FF", "M": "#CBD8F2", "c": "#B9C8E8"})
MOON_TIP = max(((y, x) for y in range(18, 36) for x in range(36) if SPRITES["moon"][y][x] != "."), key=lambda p_: p_[1])
MOON_TIP = (MOON_TIP[1], MOON_TIP[0])


def _paint(cells):
    """cells: {(y, x): colour}; adds a navy outline around them on a 24x24 grid."""
    g = [["."] * 24 for _ in range(24)]
    for (y, x), c in cells.items():
        g[y][x] = c
    out = [r[:] for r in g]
    for (y, x) in cells:
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < 24 and 0 <= xx < 24 and g[yy][xx] == ".":
                out[yy][xx] = "k"
    return ["".join(r) for r in out]


def _rect(cells, y0, y1, x0, x1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cells[(y, x)] = c


def _sit_long():
    """Sitting in profile, facing right like the DreamWorks kid: a long body, legs stretched out along the
    moon with the knees bent, hands forward on the rod."""
    c = {}
    _rect(c, 3, 10, 2, 9, "w")                       # helmet
    for y, x in ((3, 2), (3, 9), (10, 2), (10, 9)):
        c.pop((y, x))
    _rect(c, 5, 8, 6, 9, "g"); c[(5, 9)] = "G"; c[(8, 6)] = "G"   # visor, looking right
    _rect(c, 11, 16, 3, 8, "w")                       # long torso
    _rect(c, 11, 15, 1, 2, "E")                       # life-support pack
    c[(13, 5)] = "g"; c[(13, 6)] = "g"                # chest panel
    _rect(c, 15, 17, 8, 16, "w")                      # thighs, out along the moon
    _rect(c, 17, 21, 15, 17, "w")                     # shins hanging down
    _rect(c, 21, 22, 15, 19, "E")                     # boots
    _rect(c, 12, 13, 8, 12, "w")                      # short arm, forward
    _rect(c, 11, 13, 13, 14, "w")                     # mitten on the rod
    return _paint(c)


def _lie_long():
    """Lying back in the curve, hands behind the helmet, one knee up."""
    c = {}
    _rect(c, 9, 15, 1, 7, "w")                        # helmet, tipped back
    for y, x in ((9, 1), (9, 7), (15, 1), (15, 7)):
        c.pop((y, x))
    _rect(c, 10, 12, 5, 7, "g")
    _rect(c, 13, 16, 8, 14, "w")                      # body, long and flat
    c[(14, 10)] = "g"; c[(14, 11)] = "g"
    _rect(c, 7, 8, 2, 5, "w")                         # elbow behind the head
    _rect(c, 15, 16, 15, 18, "w")                     # one leg out...
    _rect(c, 16, 17, 19, 21, "E")
    _rect(c, 11, 14, 15, 16, "w")                     # ...the other knee up
    _rect(c, 9, 11, 17, 18, "w")
    _rect(c, 12, 14, 19, 20, "w")
    _rect(c, 15, 15, 19, 21, "E")
    return _paint(c)


def _hang_short():
    """Hanging by both hands, back to us, short arms."""
    c = {}
    _rect(c, 9, 16, 7, 16, "w")                       # helmet seen from behind
    for y, x in ((9, 7), (9, 16), (16, 7), (16, 16)):
        c.pop((y, x))
    _rect(c, 17, 20, 8, 15, "w")                      # body
    _rect(c, 17, 19, 9, 14, "E"); _rect(c, 18, 18, 10, 13, "g")   # pack
    _rect(c, 21, 22, 8, 10, "E"); _rect(c, 21, 22, 13, 15, "E")   # boots
    for x0 in (4, 18):                                # short arms up, little mittens, a gap from the helmet
        _rect(c, 7, 13, x0, x0 + 1, "w")
        _rect(c, 5, 6, x0 - (x0 == 18) * 0, x0 + 1, "w")
        c[(14, x0 + (1 if x0 == 4 else 0))] = "w"
        c[(15, 6 if x0 == 4 else 17)] = "w"
    return _paint(c)


def _look(rows, side):
    rows = [list(r) for r in rows]
    x = 8 if side == "l" else 15
    for y in (12, 13):
        rows[y][x] = "g"
    return ["".join(r) for r in rows]


SPRITES["sitlong"] = _sit_long()
SPRITES["lielong"] = _lie_long()
SPRITES["back20"] = _hang_short()
SPRITES["backl20"] = _look(SPRITES["back20"], "l")
SPRITES["backr20"] = _look(SPRITES["back20"], "r")


# a little launch stand: the rocket rests on it, clear of the pad
SPRITES["stand"] = ["...kkkkkkkk...",
                    "..kEEgEEgEEk..",
                    "..kkkkkkkkkk..",
                    "...k.k..k.k...",
                    "..k..k..k..k..",
                    ".kk.kk..kk.kk."]


def _lie_clear():
    """Lying on his back, readable even as a silhouette: round helmet, slim body, one knee up, one leg out."""
    c = {}
    for y in range(9, 17):                            # round helmet
        for x in range(1, 9):
            if (y - 12.5) ** 2 + (x - 4.5) ** 2 <= 13:
                c[(y, x)] = "w"
    for y, x in ((11, 6), (11, 7), (12, 6), (12, 7), (13, 7)):
        c[(y, x)] = "g"                               # visor, looking up
    _rect(c, 14, 16, 9, 15, "w")                      # slim body
    c[(15, 11)] = "g"
    for k in range(4):                                # thigh up to the knee...
        _rect(c, 13 - k, 14 - k, 15 + k, 16 + k, "w")
    for k in range(4):                                # ...shin back down
        _rect(c, 11 + k, 12 + k, 19 + k // 2, 20 + k // 2, "w")
    _rect(c, 15, 16, 20, 22, "E")                     # boot
    _rect(c, 16, 17, 15, 19, "w")                     # other leg, flat out
    _rect(c, 17, 18, 19, 20, "E")
    return _paint(c)


SPRITES["lielong"] = _lie_clear()


def _cruiser():
    """An original star cruiser for the abduction: a layered hexagonal hull with a command tower, two engine
    pods, rows of mint lights and a tractor-beam emitter underneath. 44 x 18 pixels."""
    W, H = 44, 18
    c = {}
    def rect(y0, y1, x0, x1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c[(y, x)] = col
    for y in range(6, 13):                         # main hull: a long hexagon
        inset = abs(9 - y)
        rect(y, y, 6 + inset * 2, 37 - inset * 2, "H")
    rect(6, 7, 12, 31, "h")                        # lit top deck
    rect(2, 5, 18, 25, "H"); rect(2, 2, 19, 24, "h")   # command tower
    rect(3, 3, 19, 24, "w")                        # bridge windows
    for x in (20, 22, 24):
        c[(3, x)] = "e"
    rect(8, 11, 0, 5, "d"); rect(8, 8, 1, 4, "H")  # engine pods
    rect(8, 11, 38, 43, "d"); rect(8, 8, 39, 42, "H")
    rect(9, 10, 0, 0, "g"); rect(9, 10, 43, 43, "g")   # engine glow
    for x in range(10, 34, 3):                     # running lights
        c[(10, x)] = "g"
    rect(13, 14, 18, 25, "d")                      # tractor emitter
    rect(15, 15, 19, 24, "g")
    out = [["."] * W for _ in range(H)]
    for (y, x), col in c.items():
        out[y][x] = col
    res = [r[:] for r in out]
    for (y, x) in c:
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and out[yy][xx] == ".":
                res[yy][xx] = "k"
    return ["".join(r) for r in res]


PALETTE.update({"H": "#59627A", "h": "#8D96AC", "d": "#353C50"})
SPRITES["cruiser"] = _cruiser()


def _destroyer():
    """An original wedge-shaped warship for the abduction: a long dagger hull pointing left, stepped decks at the
    back, one command tower with a mast, mint engine glow and a tractor emitter underneath. 52 x 20 pixels."""
    W, H = 52, 20
    c = {}
    for x in range(W - 3):                               # the dagger hull
        top = round(12.4 - x * 8.4 / 46)
        bot = round(12.6 + x * 4.6 / 48)
        for y in range(top, bot + 1):
            c[(y, x)] = "h" if y == top else ("d" if y >= bot - 1 else "H")
    for x in range(14, 46, 8):                           # panel lines along the side
        y = round(12.4 - x * 8.4 / 46) + 3
        c[(y, x)] = c[(y, x + 1)] = c[(y, x + 2)] = "d"
    for x0, x1, y0 in ((24, 47, 5), (31, 47, 3)):        # stepped decks
        for x in range(x0, x1 + 1):
            for y in range(y0, round(12.4 - x * 8.4 / 46) + 1):
                c[(y, x)] = "h" if y == y0 else "H"
    for x in range(37, 44):                              # command tower
        for y in range(0, 3):
            c[(y, x)] = "H"
    for x in (38, 40, 42):
        c[(1, x)] = "w"
    for y in range(-2, 0):                               # mast (clipped to the sprite)
        pass
    for x in range(27, 46, 4):                           # deck lights
        c[(4, x)] = "g"
    for y in range(8, 17):                               # engines
        c[(y, 49)] = "d"; c[(y, 50)] = "g" if y % 2 else "m"
    for x in range(21, 29):                              # tractor emitter
        c[(17, x)] = "d"
        c[(18, x)] = "g"
    out = [["."] * W for _ in range(H)]
    for (y, x), col in c.items():
        if 0 <= y < H and 0 <= x < W:
            out[y][x] = col
    res = [r[:] for r in out]
    for y in range(H):
        for x in range(W):
            if out[y][x] != ".":
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and out[yy][xx] == ".":
                        res[yy][xx] = "k"
    return ["".join(r) for r in res]


SPRITES["destroyer"] = _destroyer()


def _wedge():
    """A light grey wedge warship seen a little from above: a long triangular top deck pointing left, a darker
    belly, stepped blocks and a bridge on a slim tower at the back, mint engines and a tractor emitter underneath.
    64 x 28 pixels."""
    W, H = 64, 28
    c = {}
    up = lambda x: round(18 - x * 13 / 58)        # noqa: E731
    lo = lambda x: round(18 + x * 3 / 58)         # noqa: E731
    ridge = lambda x: 18 - x * 5 / 58             # noqa: E731
    for x in range(1, 60):                         # top deck: a triangle opening from the nose
        for y in range(up(x), lo(x) + 1):
            c[(y, x)] = "l" if abs(y - ridge(x)) < .6 else ("L" if y < ridge(x) else "S")
        for y in range(lo(x) + 1, lo(x) + 2 + round(x / 12)):   # darker belly, thicker towards the back
            c[(y, x)] = "D"
    for x in range(10, 36, 5):                     # trench lines on the deck
        c[(up(x) + 2, x)] = c[(up(x) + 2, x + 1)] = "S"
    def block(x0, x1, y0, y1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                c[(y, x)] = "L" if y == y0 else ("S" if x >= x1 - 1 else "l")
            c[(y1 + 1, x)] = "q"                   # a crisp shadow line where it sits on the deck
    block(36, 56, 10, 13)
    block(43, 55, 7, 9)
    for x in range(49, 52):                        # slim tower
        for y in range(3, 7):
            c[(y, x)] = "l" if x < 51 else "S"
    for x in range(44, 57):                        # the bridge, wide and flat
        c[(1, x)] = "L"
        c[(2, x)] = "l"
    for x in (46, 49, 52, 55):
        c[(2, x)] = "g"
    for y in range(9, 24):                         # engines
        c[(y, 60)] = "D"
        c[(y, 61)] = "g" if y % 2 else "w"
    for x in range(26, 34):                        # tractor emitter under the belly
        c[(lo(30) + 4, x)] = "D"
        c[(lo(30) + 5, x)] = "g"
    out = [["."] * W for _ in range(H)]
    for (y, x), col in c.items():
        if 0 <= y < H and 0 <= x < W:
            out[y][x] = col
    res = [r[:] for r in out]
    for y in range(H):
        for x in range(W):
            if out[y][x] != ".":
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and out[yy][xx] == ".":
                        res[yy][xx] = "q"
    return ["".join(r) for r in res]


PALETTE.update({"L": "#E4E7EC", "l": "#C3C8D1", "S": "#A6ADBA", "D": "#7C8496", "q": "#4A5366"})
SPRITES["wedge"] = _wedge()


# ---- the mirror scene: Buzz from behind with his arms down (and with a little pistol), and his dark twin
PALETTE.update({"1": "#0B0C10", "2": "#26272E", "3": "#E0283C", "4": "#7A0F1E", "5": "#FFF1E6", "6": "#3A3D47"})


def _mirror_poses():
    back = ["........................"] * 8 + [
        "..........kkkk..........",
        "........kkwwwwkk........",
        ".......kwwwwwwwwk.......",
        ".......kwwwwwwwwk.......",
        "......kwwwwwwwwgwk......",
        "......kwwwwwwwwgwk......",
        "......kwwwwwwwwwwk......",
        ".......kwwwwwwwwk.......",
        "........kwwwwwwk........",
        ".......kkwEEEEwkk.......",
        "......kwkwEggEwkwk......",
        "......kkkwEEEEwkkk......",
        "........kwwkkwwk........",
        "........kkk..kkk........",
        "........................",
        "........................"]
    g = [list(r) for r in back]
    for x in range(16, 21):                  # his right arm straight out towards the mirror...
        g[17][x], g[18][x], g[19][x] = "k", "w", "k"
    g[18][16] = "w"; g[19][16] = "k"; g[19][17] = "k"
    g[18][21] = "k"
    gun = ["".join(r) for r in g]

    def evil(grin):
        sw = {"k": "1", "w": "2", "g": "3", "G": "4"}
        e = [[sw.get(c, c) for c in r] for r in SPRITES["guy20"]]
        for y in (12, 13, 14):               # a black visor...
            for x in range(9, 15):
                e[y][x] = "1"
        e[12][10] = e[12][13] = "3"          # ...with two red eyes, slanted in
        e[11][9] = e[11][14] = "1"
        e[12][9] = "3"; e[12][14] = "3"
        if grin:                             # a wide pixel grin, and little horns
            e[13][9] = e[13][14] = "5"
            for x in range(10, 14):
                e[14][x] = "5"
            e[14][11] = "3"
            for y, x in [(6, 8), (7, 8), (7, 9), (6, 15), (7, 15), (7, 14)]:
                e[y][x] = "3"
        return ["".join(r) for r in e]
    return {"backstand20": back, "backgun20": gun, "evil20": evil(False), "evilgrin20": evil(True)}


SPRITES.update(_mirror_poses())
assert all(len(r) == 24 for n in ("backstand20", "backgun20") for r in SPRITES[n])


# a big chunky pistol, drawn on its own so it can be larger than his sprite box (grip at column 3, row 7)
SPRITES["pistol"] = ["...kkkkkkkkkkkkkkk",
                     "..khhhhhhhhhhhhhhk",
                     "..kHHHHHHHHHHHHHHk",
                     "..kHHkHHkHHHHHHHkk",
                     "..kddddddddkkkkkk.",
                     "..kddddkkddk......",
                     "..kdddk.kdk.......",
                     "..kdddk..kk.......",
                     ".kdddk............",
                     ".kdddk............",
                     "kdddk.............",
                     "kkkkk............."]


# ---- the trail rocket: Buzz's rocket cut to 12x20, with two flame frames that flicker
_TICK = ["....g", "...gg", "g.gg.", "ggg..", ".g..."]
_FLAMES = {"a": ["....yggy....", "....yggy....", ".....gg.....", ".....gg.....", "............"],
           "b": ["....gyyg....", "...gyggyg...", "....gggg....", ".....gg.....", ".....g......"]}


@lru_cache(maxsize=None)
def trail_rocket_uri(part: str = "body", right: bool = False) -> str:
    """"body", a flame frame ("a"/"b") or "tick". With right=True: body and flame together, on its side, flying right."""
    rows = {"body": _RK, "tick": _TICK}.get(part) or ["." * 12] * 15 + _FLAMES[part]
    if right:
        rows = _RK + _FLAMES[part]
        rows = ["".join(rows[len(rows) - 1 - x][y] for x in range(len(rows))) for y in range(12)]
    w, h = len(rows[0]), (20 if part == "body" and not right else len(rows))
    rects = "".join(f"<rect x='{x}' y='{y}' width='1.02' height='1.02' fill='{PALETTE['G' if part == 'tick' else c]}'/>"
                    for y, r in enumerate(rows) for x, c in enumerate(r) if c in PALETTE)
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' shape-rendering='crispEdges'>{rects}</svg>"
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def path_node_rects(x: int, y: int, fill: str, line: str, px: int = 3) -> str:
    """A 5x5 pixel waypoint for the trail, centred on (x, y), as SVG rects."""
    rows = [".kkk.", "kwwwk", "kwwwk", "kwwwk", ".kkk."]
    half = 5 * px // 2
    return "".join(f"<rect x='{x - half + c * px}' y='{y - half + r * px}' width='{px}' height='{px}' fill='{line if ch == 'k' else fill}'/>"
                   for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != ".")


# the finish line: a little browser window, and a pixel sparkle
SPRITES["browser"] = ["gggggggggg", "gkgkgggggg", "gggggggggg", "w........w", "w.www....w", "w........w", "w.wwwwww.w", "wwwwwwwwww"]
SPRITES["sparkle"] = ["..g..", "..g..", "ggggg", "..g..", "..g.."]


@lru_cache(maxsize=None)
def tight_uri(name: str) -> str:
    """A sprite with no padding around it."""
    rows = SPRITES[name]
    rects = "".join(f"<rect x='{x}' y='{y}' width='1.02' height='1.02' fill='{PALETTE[c]}'/>"
                    for y, r in enumerate(rows) for x, c in enumerate(r) if c in PALETTE)
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {len(rows[0])} {len(rows)}' shape-rendering='crispEdges'>{rects}</svg>"
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def svg_uri(raw: str) -> str:
    return "data:image/svg+xml;utf8," + raw.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


def star_tile(color: str, op: float) -> str:
    """One 18px tile of a staggered lattice of tiny four-point stars (like laurence.com's diamonds)."""
    shapes = []
    for cx, cy, r in [(9, 9, 3.2), (0, 0, 2.2), (18, 0, 2.2), (0, 18, 2.2), (18, 18, 2.2)]:
        q = r * .22
        shapes.append(f"<path d='M{cx} {cy - r} L{cx + q} {cy - q} L{cx + r} {cy} L{cx + q} {cy + q} L{cx} {cy + r} "
                      f"L{cx - q} {cy + q} L{cx - r} {cy} L{cx - q} {cy - q}Z' fill='{color}' fill-opacity='{op}'/>")
    svg = "<svg xmlns='http://www.w3.org/2000/svg' width='18' height='18'>" + "".join(shapes) + "</svg>"
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
