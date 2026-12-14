"""Tiny pixel-art icons for the exercise tiles, drawn as character grids and rendered to SVG.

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
    rects = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in PALETTE:
                rects.append(f"<rect x='{x}' y='{y + top}' width='1.02' height='1.02' fill='{PALETTE[ch]}'/>")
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
_RK = ["....kkkk....",
       "...kwwwwk...",
       "..kwwwwwwk..",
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
