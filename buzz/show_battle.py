"""THE BATTLE: the fight card with the wands, then the duel in the graveyard.

The twin climbs out of the mirror and wins, a black hole swallows him, and Buzz comes back out of a white hole.
"""

import base64
import math

from buzz.drawings import sprite_uri, star_tile
from buzz.show_mirror import _speed_svg, devil_svg
from buzz.stage import CARD_T, DUEL_T, HOP_T, M2
from settings import EPISODE

# the arena's "actors" plane: 1100 x 480, the floor along its bottom edge
AW, AH = 1100, 480
DV_X, BZ_X = 250, 850                     # where the twin (left) and Buzz (right) stand to fight
DV_W, DV_H, BZ_W, BZ_H = 150, 195, 140, 190
WAND_L = 130
TIP_Y = 429                               # both wand tips, raised, in the actors plane
TIP_L, TIP_R = 419, 671                   # the twin's tip, Buzz's tip
BH2_Y, WH = 230, (905, 205)               # the black hole's height as it slides in; the white hole


def wand_svg(kind: str, flip: bool = False) -> str:
    """A wand, handle on the left, tip on the right (or mirrored). 'holly': a slim, warm brown wand with a
    carved handle, like the hero's. 'bone': pale, knobbly, slightly bent, with a hooked claw for a pommel."""
    if kind == "holly":
        body = ("<defs><linearGradient id='w' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#D9A867'/>"
                "<stop offset='.5' stop-color='#A8713A'/><stop offset='1' stop-color='#6E4420'/></linearGradient></defs>"
                "<path d='M4 7 Q2 12 4 17 L62 15.5 L238 12.6 L238 11.4 L62 8.5Z' fill='url(#w)' stroke='#3E2410' stroke-width='.8'/>"
                "<g fill='#5A3518'><rect x='14' y='7' width='3' height='10' rx='1'/><rect x='30' y='7.3' width='2.4' height='9.4' rx='1'/>"
                "<rect x='46' y='7.6' width='3' height='8.8' rx='1'/><rect x='60' y='8' width='4' height='8' rx='1'/></g>"
                "<path d='M20 9 Q26 12 20 15 M36 9.3 Q42 12 36 14.7' stroke='#E8C18A' stroke-width='.8' fill='none'/>"
                "<path d='M66 10 L236 11.6' stroke='#F2D29E' stroke-opacity='.6' stroke-width='.8'/>"
                "<circle cx='120' cy='12.6' r='1.4' fill='#7A4B22'/><circle cx='172' cy='12.2' r='1.1' fill='#7A4B22'/>")
    else:
        body = ("<defs><linearGradient id='w' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#FFFBF0'/>"
                "<stop offset='.55' stop-color='#E2D8C3'/><stop offset='1' stop-color='#A89C84'/></linearGradient></defs>"
                "<path d='M30 6 Q130 2 238 11.2 L238 12.6 Q130 9 30 18 Q22 12 30 6Z' fill='url(#w)' stroke='#6E6450' stroke-width='.8'/>"
                "<path d='M32 6.5 Q14 2 6 9 Q2 15 8 20 Q12 15 10 11 Q16 8 30 17' fill='url(#w)' stroke='#6E6450' stroke-width='.8'/>"
                "<g fill='#B8AC94' stroke='#6E6450' stroke-width='.5'>"
                + "".join(f"<ellipse cx='{x}' cy='{12 - (x - 30) * .006:.1f}' rx='2.2' ry='{5.6 - (x - 30) * .018:.1f}'/>"
                          for x in (48, 74, 104, 140, 180)) +
                "</g><path d='M40 8 Q130 4 230 11' stroke='#fff' stroke-opacity='.6' stroke-width='.8' fill='none'/>")
    g = f"<g transform='translate(240 0) scale(-1 1)'>{body}</g>" if flip else body
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 24'>{g}</svg>"
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def beam_svg(color: str, glow: str, seed: int) -> str:
    """A spell: not a straight line but a crackling, writhing stream, like in the films. Four wavy shapes
    that it flickers between, several times a second."""
    import random as _r
    rnd = _r.Random(seed)
    W, H = TIP_R - TIP_L, 80

    def shape():
        pts, ph, ph2 = [], rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        for i in range(41):
            x = W * i / 40
            env = math.sin(math.pi * i / 40)
            y = H / 2 + env * (11 * math.sin(i * .55 + ph) + 5 * math.sin(i * 1.7 + ph2) + rnd.uniform(-3, 3))
            pts.append(f"{x:.1f} {y:.1f}")
        return "M" + " L".join(pts)
    shapes = [shape() for _ in range(4)]
    vals = ";".join(shapes + [shapes[0]])

    def path(stroke, w, op, filt=""):
        return (f"<path d='{shapes[0]}' fill='none' stroke='{stroke}' stroke-width='{w}' stroke-opacity='{op}' "
                f"stroke-linecap='round' stroke-linejoin='round' {filt}>"
                f"<animate attributeName='d' values='{vals}' dur='{.32 + seed * .03:.2f}s' repeatCount='indefinite'/></path>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' preserveAspectRatio='none'>"
           "<defs><filter id='b' x='-10%' y='-60%' width='120%' height='220%'><feGaussianBlur stdDeviation='5'/></filter>"
           "<filter id='b2'><feGaussianBlur stdDeviation='1.6'/></filter></defs>"
           + path(glow, 22, .5, "filter='url(#b)'") + path(color, 7, .95, "filter='url(#b2)'") + path("#FFFFFF", 2.4, 1)
           + "</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def mat_svg() -> str:
    """The duel's ground: a night graveyard. Dark earth and dead grass, a worn path between the two of them,
    sunken grave mounds and patches of low mist."""
    import random as _r
    rnd = _r.Random(12)
    W, H = 1100, 700
    tufts = "".join(f"<path d='M{x:.0f} {y:.0f} l-3 -9 M{x:.0f} {y:.0f} l1 -11 M{x:.0f} {y:.0f} l4 -8'/>"
                    for x, y in ((rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)) for _ in range(140)))
    mounds = "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='#1A1F17' stroke='#0C0F0B' stroke-width='2'/>"
                     for x, y, rx, ry in [(170, 150, 70, 30), (390, 110, 60, 26), (720, 120, 66, 28), (930, 170, 70, 30),
                                          (110, 560, 70, 30), (980, 560, 66, 28)])
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>"
           "<defs><radialGradient id='f' cx='.5' cy='.5' r='.62'><stop offset='0' stop-color='#262C22'/>"
           "<stop offset='.65' stop-color='#141811'/><stop offset='1' stop-color='#07090A' stop-opacity='0'/></radialGradient>"
           "<radialGradient id='m'><stop offset='0' stop-color='#B9D4C4' stop-opacity='.22'/>"
           "<stop offset='1' stop-color='#B9D4C4' stop-opacity='0'/></radialGradient>"
           "<filter id='b'><feGaussianBlur stdDeviation='14'/></filter></defs>"
           f"<ellipse cx='{W / 2}' cy='{H / 2}' rx='560' ry='350' fill='url(#f)'/>"
           f"<path d='M40 360 Q300 330 550 352 Q800 374 1060 340 L1060 368 Q800 400 550 378 Q300 356 40 388Z' fill='#2C2A22' opacity='.7'/>"
           + mounds +
           f"<g stroke='#3A4430' stroke-width='1.3' fill='none' opacity='.75'>{tufts}</g>"
           "<g filter='url(#b)'><ellipse cx='260' cy='300' rx='220' ry='60' fill='url(#m)'/>"
           "<ellipse cx='820' cy='420' rx='240' ry='70' fill='url(#m)'/><ellipse cx='560' cy='200' rx='260' ry='60' fill='url(#m)'/></g>"
           "</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def prop_svg(kind: str) -> str:
    """Graveyard pieces that stand up out of the ground: worn gravestones, a stone cross, a hooded reaper
    statue with a scythe, a dead tree."""
    stone = ("<defs><linearGradient id='s' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#6E7468'/>"
             "<stop offset='.5' stop-color='#454B42'/><stop offset='1' stop-color='#22261F'/></linearGradient></defs>")
    moss = "<g fill='#3F5A2E' opacity='.8'><ellipse cx='20' cy='{y}' rx='14' ry='4'/><ellipse cx='70' cy='{y2}' rx='10' ry='3'/></g>"
    if kind == "stone":
        vb, body = "0 0 100 140", (stone + "<path d='M8 140 L8 50 Q8 6 50 6 Q92 6 92 50 L92 140Z' fill='url(#s)' stroke='#14170F' stroke-width='3'/>"
                                   "<path d='M30 40 L70 40 M30 54 L64 54 M30 68 L58 68' stroke='#22261F' stroke-width='3' opacity='.7'/>"
                                   "<path d='M60 12 L54 30 L62 44 L56 60' stroke='#14170F' stroke-width='2' fill='none'/>"
                                   + moss.format(y=132, y2=136))
    elif kind == "cross":
        vb, body = "0 0 100 160", (stone + "<path d='M40 160 L40 70 L12 70 L12 46 L40 46 L40 8 L60 8 L60 46 L88 46 L88 70 L60 70 L60 160Z' "
                                   "fill='url(#s)' stroke='#14170F' stroke-width='3'/>"
                                   "<path d='M52 20 L46 40 L54 52' stroke='#14170F' stroke-width='2' fill='none'/>"
                                   + moss.format(y=152, y2=156))
    elif kind == "slab":
        vb, body = "0 0 100 110", (stone + "<path d='M10 110 L14 18 L30 6 L72 4 L90 20 L88 110Z' fill='url(#s)' stroke='#14170F' stroke-width='3'/>"
                                   "<path d='M34 36 L66 36 M38 50 L62 50' stroke='#22261F' stroke-width='3' opacity='.7'/>"
                                   + moss.format(y=104, y2=106))
    elif kind == "reaper":
        vb, body = "0 0 200 420", (stone +
                                   "<path d='M150 30 L150 410' stroke='#2A2E27' stroke-width='7'/>"
                                   "<path d='M150 34 Q90 10 40 60 Q86 36 146 52Z' fill='#5A6056' stroke='#14170F' stroke-width='3'/>"
                                   "<path d='M100 40 Q60 44 56 110 Q40 200 30 330 L24 380 L176 380 L166 320 Q158 200 140 110 Q138 46 100 40Z' "
                                   "fill='url(#s)' stroke='#14170F' stroke-width='3'/>"
                                   "<path d='M78 84 Q100 64 122 84 Q120 120 100 126 Q80 120 78 84Z' fill='#0A0C08'/>"
                                   "<path d='M136 150 Q150 170 150 190' stroke='#14170F' stroke-width='10' stroke-linecap='round'/>"
                                   "<path d='M70 170 L60 330 M100 160 L100 360 M126 170 L140 330' stroke='#22261F' stroke-width='2' opacity='.6'/>"
                                   "<rect x='14' y='378' width='172' height='42' fill='url(#s)' stroke='#14170F' stroke-width='3'/>")
    else:  # tree
        vb, body = "0 0 260 400", ("<g fill='none' stroke='#0E100C' stroke-linecap='round'>"
                                   "<path d='M130 400 Q124 300 132 220 Q140 150 118 90' stroke-width='22'/>"
                                   "<path d='M130 240 Q180 200 220 120 Q236 90 250 84' stroke-width='12'/>"
                                   "<path d='M126 260 Q80 220 40 160 Q24 136 8 130' stroke-width='12'/>"
                                   "<path d='M120 120 Q90 80 96 30' stroke-width='9'/><path d='M200 150 Q230 160 246 190' stroke-width='6'/>"
                                   "<path d='M60 186 Q40 210 20 214' stroke-width='6'/><path d='M100 60 Q120 40 140 34' stroke-width='5'/>"
                                   "<path d='M220 116 Q210 80 214 50' stroke-width='5'/></g>")
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}'>{body}</svg>"
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# graveyard pieces on the duel's ground: kind, x, depth (y on the ground; the fighters stand at 350), width, height
PROPS = [("tree", 80, 60, 230, 360), ("reaper", 560, 40, 150, 330), ("tree", 1010, 90, 210, 320),
         ("stone", 190, 150, 70, 98), ("cross", 380, 110, 64, 104), ("slab", 720, 125, 70, 78), ("stone", 930, 170, 66, 92),
         ("cross", 120, 250, 58, 92), ("slab", 990, 260, 66, 72), ("stone", 70, 560, 90, 126), ("cross", 1040, 600, 80, 128)]


def _bh_rules(sel: str, k: float) -> str:
    """The black hole's parts (glow, tilted disk, halo, core), at size k, under the selector sel."""
    disk = ("background:conic-gradient(from 0deg,#FFF4DC,#FFB65C 40deg,rgba(255,110,40,.35) 110deg,#FFD9A0 170deg,"
            "#FFF4DC 200deg,#FF9A3C 260deg,rgba(200,60,40,.3) 320deg,#FFF4DC 360deg);"
            "-webkit-mask:radial-gradient(circle,transparent 0 27%,#000 31%,#000 50%,transparent 71%);"
            "mask:radial-gradient(circle,transparent 0 27%,#000 31%,#000 50%,transparent 71%);")
    z = lambda n: f"width:{n * k:.0f}px;height:{n * k:.0f}px;margin:-{n * k / 2:.0f}px 0 0 -{n * k / 2:.0f}px"  # noqa: E731
    return (f"{sel}>*{{position:absolute;left:0;top:0}}"
            f"{sel} .glow{{{z(760)};border-radius:50%;"
            "background:radial-gradient(circle,rgba(255,150,80,.38) 0,rgba(160,60,140,.22) 28%,rgba(40,20,80,.12) 48%,transparent 68%)}"
            f"{sel} .tilt{{{z(560)};transform:rotateX(76deg)}}"
            f"{sel} .tilt.front{{clip-path:inset(50% -30% -30% -30%)}}"
            f"{sel} .tilt i{{position:absolute;inset:0;border-radius:50%;{disk}filter:blur(1px);animation:fbhspin 3.4s linear infinite}}"
            f"{sel} .tilt i+i{{inset:-10%;animation-duration:5.8s;opacity:.55;filter:blur(4px)}}"
            f"{sel} .halo{{{z(232)};border-radius:50%;"
            "background:radial-gradient(circle,transparent 0 56%,#FFF6E4 59%,#FFB65C 62%,rgba(255,120,50,.4) 66%,transparent 74%)}"
            f"{sel} .core{{{z(144)};border-radius:50%;background:#000;"
            "box-shadow:0 0 0 2px rgba(255,236,200,.95),0 0 26px 8px rgba(255,170,90,.7),0 0 90px 30px rgba(255,110,60,.3)}")


def _duel_css(F: dict, pc) -> str:
    if not F or "card" not in F:
        return ""

    def kf(name, frames):
        frames = sorted(frames, key=lambda f: f[0])
        return (f"@keyframes {name}{{0%{{{frames[0][1]}}}" + "".join(f"{pc(t)}{{{d}}}" for t, d in frames)
                + f"100%{{{frames[-1][1]}}}}}")

    def onoff(name, a, b, fin=.4, fout=.4, extra_on="", extra_off=""):
        return kf(name, [(a - .01, f"opacity:0;{extra_off}"), (a + fin, f"opacity:1;{extra_on}"),
                         (b, f"opacity:1;{extra_on}"), (b + fout, f"opacity:0;{extra_off}")])
    anim = lambda name, extra="": f"animation:{name} {HOP_T}s linear infinite{extra}"  # noqa: E731
    io, eout, slam = "ease-in-out", "cubic-bezier(.1,.6,.3,1)", "cubic-bezier(.2,1.5,.4,1)"
    dv, tall, C, D = F["devil"], F["tall"], F["card"], F["duel"]
    css = []

    # ---- on the page: the twin climbs back out of the broken mirror, in red smoke, and both grow taller
    dx, dy = M2[0], M2[1]
    css.append(kf("fdev", [(dv - .01, "opacity:0;filter:brightness(4) blur(3px);transform:translateY(16px) scale(.6,.1)"),
                           (dv + .5, "opacity:.6;filter:brightness(2) blur(1px);transform:translateY(6px) scale(.8,.6)"),
                           (dv + 1.8, f"opacity:1;filter:none;transform:none;animation-timing-function:{io}"),
                           (dv + 2.4, "opacity:.55;filter:none;transform:none"), (dv + 2.55, "opacity:1;filter:none;transform:none"),
                           (tall, "opacity:1;filter:none;transform:none"),
                           (tall + .7, "opacity:1;filter:none;transform:scale(1.06,1.5)"),
                           (tall + 1.1, "opacity:1;filter:none;transform:scale(1.06,1.4)"),
                           (C + 1.0, "opacity:1;filter:none;transform:scale(1.06,1.4)"),
                           (C + 1.05, "opacity:0;filter:none;transform:scale(1.06,1.4)")]))
    css.append(kf("fdevs", [(dv - .01, "opacity:0;transform:scale(.3)"), (dv + .6, "opacity:1;transform:scale(1)"),
                            (dv + 3.5, "opacity:0;transform:scale(1.6) translateY(-30px)")]))
    css.append(f".hero .fdev{{position:absolute;left:{dx - 26}px;top:{dy - 10 - 68}px;width:52px;height:68px;z-index:9034;"
               f"pointer-events:none;opacity:0;transform-origin:50% 100%;{anim('fdev')}}}"
               ".hero .fdev img{width:100%;height:100%;display:block;filter:drop-shadow(0 0 6px rgba(255,34,54,.6))}"
               f".hero .fdevs{{position:absolute;left:{dx - 70}px;top:{dy - 130}px;width:140px;height:140px;z-index:9033;"
               "pointer-events:none;opacity:0;border-radius:50%;"
               "background:radial-gradient(circle,rgba(255,40,60,.55),rgba(120,0,20,.35) 40%,transparent 70%);"
               f"filter:blur(6px);{anim('fdevs')}}}")

    # ---- the fight card
    css.append(kf("fcard", [(C - .01, "opacity:0;visibility:hidden"), (C, "opacity:0;visibility:visible"),
                            (C + .5, "opacity:1;visibility:visible"), (C + CARD_T - .5, "opacity:1;visibility:visible"),
                            (C + CARD_T, "opacity:0;visibility:visible"), (C + CARD_T + .01, "opacity:0;visibility:hidden")]))
    css.append(kf("fc_top", [(C + .3, "opacity:0;letter-spacing:1.6em"), (C + 1.4, "opacity:1;letter-spacing:.42em")]))
    css.append(kf("fc_l", [(C + 1.0, "opacity:0;transform:translateX(-60vw) skewX(-12deg)"),
                           (C + 1.5, f"opacity:1;transform:translateX(2vw) skewX(4deg);animation-timing-function:{eout}"),
                           (C + 1.8, "opacity:1;transform:none;filter:brightness(1)"),
                           (C + 6.2, "opacity:1;transform:none;filter:brightness(1)"),
                           (C + 6.8, "opacity:1;transform:translateX(-2vw);filter:brightness(.32)")]))
    css.append(kf("fc_r", [(C + 2.4, "opacity:0;transform:translateX(60vw) skewX(12deg)"),
                           (C + 2.9, f"opacity:1;transform:translateX(-2vw) skewX(-4deg);animation-timing-function:{eout}"),
                           (C + 3.2, "opacity:1;transform:none;filter:brightness(1)"),
                           (C + 6.2, "opacity:1;transform:none;filter:brightness(1)"),
                           (C + 6.8, "opacity:1;transform:translateX(2vw);filter:brightness(.32)")]))
    css.append(kf("fc_nl", [(C + 1.6, "opacity:0;transform:translateY(30px)"), (C + 2.0, "opacity:1;transform:none"),
                            (C + 6.2, "opacity:1;transform:none"), (C + 6.6, "opacity:0;transform:none")]))
    css.append(kf("fc_nr", [(C + 3.0, "opacity:0;transform:translateY(30px)"), (C + 3.4, "opacity:1;transform:none"),
                            (C + 6.2, "opacity:1;transform:none"), (C + 6.6, "opacity:0;transform:none")]))
    css.append(kf("fc_vs", [(C + 3.9, "opacity:0;transform:scale(4) rotate(-8deg)"),
                            (C + 4.15, f"opacity:1;transform:scale(.9) rotate(-8deg);animation-timing-function:{slam}"),
                            (C + 4.5, "opacity:1;transform:scale(1) rotate(-8deg)"),
                            (C + 6.2, "opacity:1;transform:scale(1.04) rotate(-8deg)"), (C + 6.5, "opacity:0;transform:scale(1.4) rotate(-8deg)")]))
    css.append(kf("fc_boom", [(C + 4.1, "opacity:0;transform:scale(.2)"), (C + 4.2, "opacity:1;transform:scale(.5)"),
                              (C + 5.2, "opacity:0;transform:scale(2.6)")]))
    css.append(kf("fc_shake", [(C + 4.12, "transform:none")] + [(C + 4.14 + .05 * k, f"transform:translate({(-1) ** k * (12 - k)}px,{(-1) ** (k // 2) * (8 - k * .6):.0f}px)") for k in range(12)]
                  + [(C + 4.8, "transform:none")]))
    css.append(kf("fc_wl", [(C + 6.6, "opacity:0;transform:translateX(-40vw) rotate(-30deg)"),
                            (C + 7.6, f"opacity:1;transform:none;animation-timing-function:{io}"),
                            (C + 12.6, "opacity:1;transform:scale(1.1) translateY(-1vh)")]))
    css.append(kf("fc_wr", [(C + 7.2, "opacity:0;transform:translateX(40vw) rotate(30deg)"),
                            (C + 8.2, f"opacity:1;transform:none;animation-timing-function:{io}"),
                            (C + 12.6, "opacity:1;transform:scale(1.1) translateY(-1vh)")]))
    css.append(kf("fc_gl", [(C + 7.9, "transform:translateX(-120%)"), (C + 8.8, "transform:translateX(120%)"),
                            (C + 8.81, "transform:translateX(-120%)"), (C + 10.6, "transform:translateX(-120%)"),
                            (C + 11.5, "transform:translateX(120%)")]))
    css.append(kf("fc_gr", [(C + 8.4, "transform:translateX(-120%)"), (C + 9.3, "transform:translateX(120%)"),
                            (C + 9.31, "transform:translateX(-120%)"), (C + 11.0, "transform:translateX(-120%)"),
                            (C + 11.9, "transform:translateX(120%)")]))
    css.append(kf("fc_tip", [(C + 9.4, "opacity:0;transform:scale(.2)"), (C + 10.0, "opacity:1;transform:scale(1)"),
                             (C + 12.8, "opacity:1;transform:scale(1.5)"), (C + 13.0, "opacity:0;transform:scale(2)")]))
    css.append(kf("fc_wf", [(C + 12.9, "opacity:0"), (C + 13.25, "opacity:1"), (C + 13.9, "opacity:1"), (C + 14.4, "opacity:0")]))
    css.append(
        ".hero .fcard{position:fixed;inset:0;z-index:9060;pointer-events:none;opacity:0;visibility:hidden;overflow:hidden;"
        "font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:#fff;"
        "background:radial-gradient(ellipse at 25% 50%,rgba(170,10,30,.55),transparent 55%),"
        "radial-gradient(ellipse at 75% 50%,rgba(20,80,220,.55),transparent 55%),"
        "linear-gradient(100deg,#2A0006 0,#0B0105 47%,#01040F 53%,#001335 100%);" + anim("fcard") + "}"
        ".hero .fcard .shk{position:absolute;inset:0;" + anim("fc_shake") + "}"
        ".hero .fcard .beam{position:absolute;top:-10vh;width:30vw;height:120vh;opacity:.5;mix-blend-mode:screen;"
        "background:linear-gradient(180deg,rgba(255,255,255,.5),transparent 80%);clip-path:polygon(44% 0,56% 0,100% 100%,0 100%);"
        "transform-origin:50% 0;animation:fcsweep 6s ease-in-out infinite}"
        ".hero .fcard .beam.l{left:8vw}.hero .fcard .beam.r{right:8vw;animation-delay:-3s}"
        "@keyframes fcsweep{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(14deg)}}"
        ".hero .fcard .top{position:absolute;top:7vh;left:0;right:0;text-align:center;font-weight:800;font-size:2.2vh;"
        "letter-spacing:.42em;color:#F2C96B;text-shadow:0 0 20px rgba(242,201,107,.6);" + anim("fc_top") + "}"
        ".hero .fcard .top small{display:block;margin-top:1.2vh;font-size:1.4vh;letter-spacing:.5em;color:#fff;opacity:.75}"
        ".hero .fcard .fl,.hero .fcard .fr{position:absolute;bottom:9vh;height:66vh;opacity:0}"
        ".hero .fcard .fl{left:9vw;width:51vh;" + anim("fc_l") + "}"
        ".hero .fcard .fr{right:11vw;width:44vh;" + anim("fc_r") + "}"
        ".hero .fcard .fl img{width:100%;height:100%;filter:drop-shadow(0 0 30px rgba(255,30,50,.8)) drop-shadow(0 0 4px #FF2A3C)}"
        ".hero .fcard .fr img{width:100%;height:100%;image-rendering:pixelated;"
        "filter:drop-shadow(0 0 30px rgba(60,140,255,.85)) drop-shadow(0 0 3px #7FB4FF)}"
        ".hero .fcard .nm{position:absolute;bottom:5vh;font-style:italic;opacity:0}"
        ".hero .fcard .nm b{display:block;font-weight:800;font-size:8vh;line-height:.9;letter-spacing:-.02em;text-transform:uppercase}"
        ".hero .fcard .nm span{display:inline-block;margin-top:1.4vh;padding:.5vh 1.2vh;font-size:1.6vh;font-weight:700;"
        "letter-spacing:.22em;font-style:normal}"
        ".hero .fcard .nm.l{left:5vw;" + anim("fc_nl") + "}.hero .fcard .nm.l b{text-shadow:0 0 30px #FF2A3C}"
        ".hero .fcard .nm.l span{background:#C8102E}"
        ".hero .fcard .nm.r{right:5vw;text-align:right;" + anim("fc_nr") + "}.hero .fcard .nm.r b{text-shadow:0 0 30px #3D8BFF}"
        ".hero .fcard .nm.r span{background:#1D5BD6}"
        ".hero .fcard .vs{position:absolute;left:50%;top:44%;margin:-10vh 0 0 -14vh;width:28vh;text-align:center;font-weight:800;"
        "font-style:italic;font-size:20vh;line-height:1;opacity:0;color:transparent;"
        "background:linear-gradient(180deg,#FFFFFF 0,#D9DEE8 45%,#7C8496 52%,#F4F6FA 100%);-webkit-background-clip:text;"
        "background-clip:text;-webkit-text-stroke:2px rgba(255,255,255,.6);"
        "filter:drop-shadow(0 0 24px rgba(255,255,255,.55)) drop-shadow(0 6px 0 #000);" + anim("fc_vs") + "}"
        ".hero .fcard .boom{position:absolute;left:50%;top:44%;width:80vh;height:80vh;margin:-40vh 0 0 -40vh;border-radius:50%;"
        "opacity:0;box-shadow:0 0 0 6px rgba(255,255,255,.9),0 0 60px 20px rgba(255,255,255,.5);" + anim("fc_boom") + "}"
        ".hero .fcard .wl,.hero .fcard .wr{position:absolute;top:56vh;width:38vw;height:3.8vw;opacity:0;overflow:hidden}"
        ".hero .fcard .wl{left:6vw;" + anim("fc_wl") + "}.hero .fcard .wr{right:6vw;" + anim("fc_wr") + "}"
        ".hero .fcard .wl img,.hero .fcard .wr img{width:100%;height:100%;display:block}"
        ".hero .fcard .wl img{filter:drop-shadow(0 0 14px rgba(120,255,160,.55))}"
        ".hero .fcard .wr img{filter:drop-shadow(0 0 14px rgba(255,90,90,.55))}"
        ".hero .fcard .wl i,.hero .fcard .wr i{position:absolute;inset:0;transform:translateX(-120%);"
        "background:linear-gradient(100deg,transparent 35%,rgba(255,255,255,.95) 50%,transparent 65%);mix-blend-mode:overlay}"
        ".hero .fcard .wl i{" + anim("fc_gl") + "}.hero .fcard .wr i{" + anim("fc_gr") + "}"
        ".hero .fcard .tg{position:absolute;top:56vh;width:3.8vw;height:3.8vw;margin-top:0;border-radius:50%;opacity:0;"
        "mix-blend-mode:screen;" + anim("fc_tip", ",fdpulse .18s ease-in-out infinite alternate") + "}"
        ".hero .fcard .tg.l{left:calc(44vw - 1.9vw);background:radial-gradient(circle,#fff 0 12%,#38FF7A 32%,transparent 70%)}"
        ".hero .fcard .tg.r{right:calc(44vw - 1.9vw);background:radial-gradient(circle,#fff 0 12%,#FF4A4A 32%,transparent 70%)}"
        ".hero .fcard .wt{position:absolute;top:63vh;font-size:1.7vh;font-weight:700;letter-spacing:.3em;opacity:0}"
        ".hero .fcard .wt.l{left:6vw;color:#8CFFB0;" + anim("fc_wl") + "}"
        ".hero .fcard .wt.r{right:6vw;text-align:right;color:#FF9A9A;" + anim("fc_wr") + "}"
        ".hero .fcard .cf{position:absolute;width:3vh;height:3vh;border-radius:50%;background:#fff;opacity:0;"
        "box-shadow:0 0 30px 14px rgba(255,255,255,.8);animation:fcflash 2.6s linear infinite}"
        "@keyframes fcflash{0%,92%,100%{opacity:0}94%{opacity:1}}"
        ".hero .fcard .wf{position:absolute;inset:0;background:#fff;opacity:0;" + anim("fc_wf") + "}")

    # ---- the duel
    tR = D + 7.6                               # Buzz casts first (red)...
    tG = D + 7.95                              # ...the twin answers (green), they meet
    tM = D + 8.3
    tWin = D + 15.4                            # the green pushes all the way through
    clash = [(tM, .5), (tM + 1.1, .64), (tM + 2.2, .42), (tM + 3.2, .62), (tM + 4.0, .36), (tM + 5.0, .58),
             (tM + 5.9, .48), (tWin - .4, .56)]
    css.append(kf("fduel", [(D - .01, "opacity:0;visibility:hidden"), (D, "opacity:0;visibility:visible"),
                            (D + .9, "opacity:1;visibility:visible"), (D + DUEL_T - 1.4, "opacity:1;visibility:visible"),
                            (D + DUEL_T - .2, "opacity:0;visibility:visible"), (D + DUEL_T - .19, "opacity:0;visibility:hidden")]))
    css.append(kf("fd_wf", [(D - .01, "opacity:1"), (D + .9, "opacity:0"),
                            (D + DUEL_T - 2.6, "opacity:0"), (D + DUEL_T - 1.6, "opacity:.85"), (D + DUEL_T - .2, "opacity:.85")]))
    hi = "translateY(70px) rotateX(46deg) rotateZ(-36deg) scale(.8)"
    fr = "translateY(225px) rotateX(72deg) rotateZ(0deg) scale(1.45)"
    css.append(kf("fd_cam", [(D, f"transform:{hi.replace('scale(.8)', 'scale(.7)')}"), (D + 4.2, f"transform:{hi};animation-timing-function:{io}"),
                             (D + 7.0, f"transform:{fr}")]))
    jit = [(tM - .01, "transform:none")]
    for k in range(70):
        tt = tM + k * (tWin - tM) / 70
        a = 3 + 3 * (k % 7 == 0)
        jit.append((tt, f"transform:translate({(-1) ** k * a}px,{(-1) ** (k // 2) * a * .6:.1f}px)"))
    jit += [(tWin + .05, "transform:translate(14px,-8px)"), (tWin + .2, "transform:translate(-10px,6px)"),
            (tWin + .4, "transform:translate(5px,-2px)"), (tWin + .6, "transform:none"),
            (D + 23.3, "transform:none"), (D + 23.4, "transform:translate(10px,6px)"), (D + 23.55, "transform:translate(-8px,-4px)"),
            (D + 23.8, "transform:none")]
    css.append(kf("fd_jit", jit))
    # the fighters walk in and square up (wobbly, heavy steps), wands come up
    def walk(name, x0, x1, extra_frames):
        fr_ = [(D, f"transform:translateX({x0 - x1}px)")]
        n = 8
        for k in range(1, n + 1):
            xx = (x0 - x1) * (1 - k / n)
            fr_.append((D + .4 + 3.6 * (k - .5) / n, f"transform:translate({xx + (x0 - x1) / n / 2:.0f}px,-10px) rotate({(-1) ** k * 3}deg)"))
            fr_.append((D + .4 + 3.6 * k / n, f"transform:translate({xx:.0f}px,0) rotate(0deg)"))
        return kf(name, fr_ + extra_frames)
    css.append(walk("fd_dv", 90, DV_X, [
        (tWin + 1.0, "transform:none"),
        (tWin + 1.2, "transform:translateY(-8px)"), (tWin + 1.4, "transform:none"), (tWin + 1.6, "transform:translateY(-8px)"),
        (tWin + 1.8, "transform:none"), (tWin + 2.0, "transform:translateY(-8px)"), (tWin + 2.2, "transform:none"),
        (D + 20.0, "transform:none"), (D + 20.6, "transform:translateX(-20px) rotate(-12deg)"),
        (D + 21.0, "transform:translateX(-10px) rotate(-6deg);animation-timing-function:cubic-bezier(.6,0,.9,.5)"),
        (D + 22.0, f"transform:translate({(550 - DV_X) * .5:.0f}px,-{(AH - BH2_Y - DV_H / 2) * .5:.0f}px) rotate(260deg) scale(1.3,.7)"),
        (D + 22.9, f"transform:translate({550 - DV_X}px,-{AH - BH2_Y - DV_H / 2:.0f}px) rotate(900deg) scale(.05,.02)"),
        (D + 22.95, f"transform:translate({550 - DV_X}px,-{AH - BH2_Y - DV_H / 2:.0f}px) scale(0)")]))
    css.append(walk("fd_bz", 1010, BZ_X, [
        (tWin, "transform:none;opacity:1;filter:none"),
        (tWin + .15, "transform:translate(30px,-20px) rotate(14deg);opacity:1;filter:brightness(2) drop-shadow(0 0 20px #2BD96B)"),
        (tWin + 1.2, "transform:translate(260px,-200px) rotate(70deg) scale(.6);opacity:0;filter:brightness(3) drop-shadow(0 0 20px #2BD96B)"),
        (D + 24.9, f"transform:translate({WH[0] - BZ_X}px,-{AH - WH[1] - BZ_H / 2:.0f}px) scale(0) rotate(-540deg);opacity:0;filter:brightness(3)"),
        (D + 25.0, f"transform:translate({WH[0] - BZ_X}px,-{AH - WH[1] - BZ_H / 2:.0f}px) scale(.1) rotate(-540deg);opacity:1;filter:brightness(3);"
                   "animation-timing-function:cubic-bezier(.2,.6,.4,1)"),
        (D + 26.2, "transform:translate(30px,-90px) scale(.75,.56) rotate(-20deg);opacity:1;filter:brightness(1.4);animation-timing-function:cubic-bezier(.6,0,.8,.4)"),
        (D + 26.7, "transform:scale(.86,.46);opacity:1;filter:none"), (D + 27.0, "transform:scale(.75,.56);opacity:1;filter:none"),
        (D + 27.4, "transform:translateY(-22px) scale(.75,.56);opacity:1;filter:none"),
        (D + 27.8, "transform:scale(.75,.56);opacity:1;filter:none")]))
    css.append(kf("fd_wd", [(D, "transform:rotate(55deg)"), (D + 4.6, f"transform:rotate(55deg);animation-timing-function:{io}"),
                            (D + 5.6, "transform:rotate(-8deg)"), (tWin + 1.0, "transform:rotate(-8deg)"),
                            (tWin + 1.4, "transform:rotate(-50deg)")]))
    css.append(kf("fd_wb", [(D, "transform:rotate(-55deg)"), (D + 4.8, f"transform:rotate(-55deg);animation-timing-function:{io}"),
                            (D + 5.8, "transform:rotate(8deg)")]))
    # bubbles
    css.append(kf("fd_bb", [(tR - .5, "opacity:0;transform:scale(.2) rotate(-6deg)"),
                            (tR - .2, f"opacity:1;transform:scale(1.1) rotate(-3deg);animation-timing-function:{slam}"),
                            (tR, "opacity:1;transform:scale(1) rotate(-3deg)"), (tR + 2.6, "opacity:1;transform:scale(1) rotate(-3deg)"),
                            (tR + 3.0, "opacity:0;transform:scale(.9) rotate(-3deg)")]))
    css.append(kf("fd_bd", [(tG - .5, "opacity:0;transform:scale(.2) rotate(5deg)"),
                            (tG - .2, f"opacity:1;transform:scale(1.15) rotate(3deg);animation-timing-function:{slam}"),
                            (tG, "opacity:1;transform:scale(1) rotate(3deg)"), (tG + 2.8, "opacity:1;transform:scale(1) rotate(3deg)"),
                            (tG + 3.2, "opacity:0;transform:scale(.9) rotate(3deg)")]))
    css.append(onoff("fd_bl", tWin + 1.0, tWin + 3.8, .3, .4))
    # the spells: red from Buzz's tip, green from the twin's, meeting and shoving back and forth
    red = [(tR - .01, "clip-path:inset(0 0 0 100%);opacity:1"), (tR + .35, "clip-path:inset(0 0 0 50%);opacity:1")]
    grn = [(tG - .01, "clip-path:inset(0 100% 0 0);opacity:1"), (tG + .35, "clip-path:inset(0 50% 0 0);opacity:1")]
    ball = [(tM - .01, "opacity:0;transform:translateX(0) scale(.2)"), (tM, "opacity:1;transform:translateX(0) scale(1.4)")]
    W = TIP_R - TIP_L
    for tt, c in clash:
        e = f";animation-timing-function:{io}"
        red.append((tt, f"clip-path:inset(0 0 0 {c * 100:.0f}%);opacity:1{e}"))
        grn.append((tt, f"clip-path:inset(0 {100 - c * 100:.0f}% 0 0);opacity:1{e}"))
        ball.append((tt, f"opacity:1;transform:translateX({(c - .5) * W:.0f}px) scale(1){e}"))
    red += [(tWin, "clip-path:inset(0 0 0 99%);opacity:1"), (tWin + .05, "clip-path:inset(0 0 0 100%);opacity:0")]
    grn += [(tWin, "clip-path:inset(0 0% 0 0);opacity:1"), (tWin + .9, "clip-path:inset(0 0% 0 0);opacity:1"),
            (tWin + 1.3, "clip-path:inset(0 0% 0 0);opacity:0")]
    ball += [(tWin, f"opacity:1;transform:translateX({W / 2:.0f}px) scale(2.6)"), (tWin + .6, f"opacity:0;transform:translateX({W / 2:.0f}px) scale(4)")]
    css.append(kf("fd_red", red) + kf("fd_grn", grn) + kf("fd_ball", ball))
    css.append(kf("fd_tipr", [(tR - .3, "opacity:0;transform:scale(.3)"), (tR, "opacity:1;transform:scale(1)"),
                              (tWin, "opacity:1;transform:scale(1)"), (tWin + .1, "opacity:0;transform:scale(.3)")]))
    css.append(kf("fd_tipg", [(tG - .3, "opacity:0;transform:scale(.3)"), (tG, "opacity:1;transform:scale(1)"),
                              (tWin + 1.0, "opacity:1;transform:scale(1)"), (tWin + 1.4, "opacity:0;transform:scale(.3)")]))
    css.append(kf("fd_gflash", [(tWin - .01, "opacity:0;transform:scale(.3)"), (tWin + .1, "opacity:1;transform:scale(1)"),
                                (tWin + 1.4, "opacity:0;transform:scale(2.2)")]))
    css.append(kf("fd_sface", [(D + 19.6, "opacity:0"), (D + 20.0, "opacity:1")]))      # it sees the hole coming...
    css.append(kf("fd_gface", [(D + 19.6, "opacity:1"), (D + 20.0, "opacity:0")]))      # ...and the grin is gone
    # the black hole slides in from the left to the middle, swallows him, and implodes
    css.append(kf("fd_bh", [(D + 17.8, "opacity:0;transform:translateX(-900px) scale(.6)"),
                            (D + 18.0, f"opacity:1;transform:translateX(-900px) scale(.6);animation-timing-function:{eout}"),
                            (D + 20.0, "opacity:1;transform:translateX(0) scale(.6)"),
                            (D + 22.9, "opacity:1;transform:translateX(0) scale(.72);animation-timing-function:cubic-bezier(.7,0,.95,.5)"),
                            (D + 23.3, "opacity:1;transform:translateX(0) scale(.005) rotate(200deg)"),
                            (D + 23.35, "opacity:0;transform:translateX(0) scale(0)")]))
    css.append(kf("fd_bx", [(D + 23.25, "opacity:0;transform:scale(.1)"), (D + 23.35, "opacity:1;transform:scale(1)"),
                            (D + 24.4, "opacity:0;transform:scale(2.4)")]))
    # ...and a white hole opens on the other side, and lets him out
    css.append(kf("fd_wh", [(D + 24.0, "opacity:0;transform:scale(0) rotate(0deg)"),
                            (D + 24.9, f"opacity:1;transform:scale(1) rotate(90deg);animation-timing-function:{io}"),
                            (D + 26.4, "opacity:1;transform:scale(1) rotate(200deg)"),
                            (D + 27.2, "opacity:0;transform:scale(0) rotate(300deg)")]))
    css.append(
        ".hero .fduel{position:fixed;inset:0;z-index:9055;pointer-events:none;opacity:0;visibility:hidden;overflow:hidden;"
        "background:radial-gradient(circle at 78% 16%,#E9F4D8 0 4.5vh,rgba(200,230,180,.35) 6vh,rgba(120,170,120,.12) 16vh,transparent 30vh),"
        f"url(\"{star_tile('#CFE8D0', .12)}\") 0 0/18px 18px,"
        "linear-gradient(180deg,#05090A 0,#0B1712 45%,#16241B 70%,#070A08 100%);" + anim("fduel") + "}"
        ".hero .fduel .fog{position:absolute;left:-20%;right:-20%;height:38vh;pointer-events:none;mix-blend-mode:screen;"
        "background:radial-gradient(ellipse at 30% 50%,rgba(190,215,200,.22),transparent 60%),"
        "radial-gradient(ellipse at 75% 60%,rgba(190,215,200,.18),transparent 55%);filter:blur(12px);"
        "animation:fdfog 24s ease-in-out infinite alternate}"
        ".hero .fduel .fog.a{bottom:-6vh}.hero .fduel .fog.b{bottom:18vh;opacity:.6;animation-duration:31s;animation-direction:alternate-reverse}"
        "@keyframes fdfog{from{transform:translateX(-8%)}to{transform:translateX(8%)}}"
        ".hero .fduel .prop{position:absolute;transform-origin:50% 100%;transform:rotateX(-90deg);"
        "background:center bottom/100% 100% no-repeat;filter:drop-shadow(0 0 10px rgba(150,200,160,.15))}"
        ".hero .fduel .crow{position:absolute;top:22vh;left:-10vw;width:3vh;height:1.4vh;"
        "background:#020302;clip-path:polygon(0 30%,40% 60%,50% 20%,60% 60%,100% 30%,55% 100%,45% 100%);"
        "animation:fdcrow 14s linear infinite}.hero .fduel .crow.b{top:30vh;animation-delay:-6s;animation-duration:18s}"
        "@keyframes fdcrow{to{transform:translateX(130vw) translateY(-6vh)}}"
        ".hero .fduel .jit{position:absolute;inset:0;" + anim("fd_jit") + "}"
        ".hero .fduel .cam{position:absolute;inset:0;perspective:1300px;perspective-origin:50% 30%}"
        ".hero .fduel .floor{position:absolute;left:50%;top:50%;width:1100px;height:700px;margin:-350px 0 0 -550px;"
        f"transform-style:preserve-3d;background:url(\"{mat_svg()}\") center/100% 100%;" + anim("fd_cam") + "}"
        f".hero .fduel .actors{{position:absolute;left:0;top:{350 - AH}px;width:{AW}px;height:{AH}px;transform-origin:50% 100%;"
        "transform:rotateX(-90deg)}"
        ".hero .fduel .actors>*{position:absolute}"
        f".hero .fduel .dv{{left:{DV_X - DV_W / 2}px;bottom:0;width:{DV_W}px;height:{DV_H}px;transform-origin:50% 50%;{anim('fd_dv')}}}"
        f".hero .fduel .bz{{left:{BZ_X - BZ_W / 2}px;bottom:0;width:{BZ_W}px;height:{BZ_H}px;transform-origin:50% 100%;{anim('fd_bz')}}}"
        ".hero .fduel .dv>img,.hero .fduel .bz>img{position:absolute;inset:0;width:100%;height:100%}"
        ".hero .fduel .dv>img{filter:drop-shadow(0 0 16px rgba(255,30,50,.7))}"
        ".hero .fduel .dv>img.g{" + anim("fd_gface") + "}.hero .fduel .dv>img.s{opacity:0;" + anim("fd_sface") + "}"
        ".hero .fduel .bz>img{image-rendering:pixelated;filter:drop-shadow(0 0 14px rgba(120,170,255,.6))}"
        f".hero .fduel .wd{{position:absolute;left:115px;top:{162 - 6.5}px;width:{WAND_L}px;height:13px;transform-origin:0 50%;{anim('fd_wd')}}}"
        f".hero .fduel .wb{{position:absolute;left:{20 - WAND_L}px;top:{157 - 6.5}px;width:{WAND_L}px;height:13px;"
        f"transform-origin:100% 50%;{anim('fd_wb')}}}"
        ".hero .fduel .wd img,.hero .fduel .wb img{width:100%;height:100%;display:block}"
        f".hero .fduel .beam{{left:{TIP_L}px;top:{TIP_Y - 40}px;width:{W}px;height:80px;opacity:0}}"
        ".hero .fduel .beam img{width:100%;height:100%;display:block;animation:fdflick .09s steps(2) infinite}"
        "@keyframes fdflick{50%{opacity:.82}}"
        ".hero .fduel .beam.r{" + anim("fd_red") + "}.hero .fduel .beam.g{" + anim("fd_grn") + "}"
        f".hero .fduel .ball{{left:{TIP_L + W / 2 - 40}px;top:{TIP_Y - 40}px;width:80px;height:80px;opacity:0;{anim('fd_ball')}}}"
        ".hero .fduel .ball::before{content:'';position:absolute;inset:0;border-radius:50%;"
        "background:radial-gradient(circle,#fff 0 18%,#FFF3B0 30%,rgba(255,200,90,.6) 48%,transparent 70%);"
        "animation:fdpulse .12s ease-in-out infinite alternate}"
        "@keyframes fdpulse{to{transform:scale(1.25)}}"
        ".hero .fduel .ball i{position:absolute;left:40px;top:39px;width:16px;height:2px;border-radius:2px;"
        "background:var(--c);box-shadow:0 0 6px var(--c);transform-origin:0 50%;opacity:0;"
        "animation:fdspk .55s cubic-bezier(.2,.6,.4,1) infinite}"
        "@keyframes fdspk{0%{opacity:1;transform:rotate(var(--r)) translateX(4px) scaleX(.4)}"
        "100%{opacity:0;transform:rotate(var(--r)) translateX(var(--d)) scaleX(1.4)}}"
        ".hero .fduel .tip{width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;opacity:0}"
        f".hero .fduel .tip.r{{left:{TIP_R}px;top:{TIP_Y}px;background:radial-gradient(circle,#fff 0 15%,#FF4A4A 35%,transparent 70%);"
        + anim("fd_tipr") + "}"
        f".hero .fduel .tip.g{{left:{TIP_L}px;top:{TIP_Y}px;background:radial-gradient(circle,#fff 0 15%,#38FF7A 35%,transparent 70%);"
        + anim("fd_tipg") + "}"
        f".hero .fduel .gflash{{left:{BZ_X - 260}px;top:{TIP_Y - 260}px;width:520px;height:520px;border-radius:50%;opacity:0;"
        "background:radial-gradient(circle,#E8FFF0 0 10%,rgba(56,255,122,.8) 30%,rgba(20,180,80,.3) 50%,transparent 70%);"
        + anim("fd_gflash") + "}"
        ".hero .fduel .bub{padding:14px 22px 15px;background:#fff;border:4px solid #0A0B10;border-radius:18px;"
        "font:italic 800 30px/1 'Plus Jakarta Sans',system-ui,sans-serif;letter-spacing:.01em;white-space:nowrap;opacity:0;"
        "box-shadow:6px 6px 0 #0A0B10}"
        ".hero .fduel .bub::after{content:'';position:absolute;bottom:-20px;width:22px;height:22px;background:#fff;"
        "border-right:4px solid #0A0B10;border-bottom:4px solid #0A0B10;transform:skewX(30deg) rotate(45deg)}"
        f".hero .fduel .bub.b{{right:{AW - BZ_X - 60}px;top:{AH - BZ_H - 120}px;color:#E0283C;transform-origin:80% 100%;{anim('fd_bb')}}}"
        ".hero .fduel .bub.b::after{right:44px}"
        f".hero .fduel .bub.d{{left:{DV_X - 70}px;top:{AH - DV_H - 120}px;color:#16B850;transform-origin:20% 100%;{anim('fd_bd')}}}"
        ".hero .fduel .bub.d::after{left:44px}"
        f".hero .fduel .bub.l{{left:{DV_X - 40}px;top:{AH - DV_H - 110}px;color:#0A0B10;font-size:26px;{anim('fd_bl')}}}"
        ".hero .fduel .bub.l::after{left:40px}"
        f".hero .fduel .dbh{{left:550px;top:{BH2_Y}px;width:0;height:0;opacity:0;{anim('fd_bh')}}}"
        + _bh_rules(".hero .fduel .dbh", 1.0) +
        f".hero .fduel .dbx{{left:400px;top:{BH2_Y - 150}px;width:300px;height:300px;border-radius:50%;opacity:0;"
        "background:radial-gradient(circle,#fff 0 12%,rgba(255,230,200,.8) 26%,rgba(255,160,90,.25) 50%,transparent 70%);"
        + anim("fd_bx") + "}"
        f".hero .fduel .dwh{{left:{WH[0] - 130}px;top:{WH[1] - 130}px;width:260px;height:260px;opacity:0;{anim('fd_wh')}}}"
        ".hero .fduel .dwh::before{content:'';position:absolute;inset:-60%;border-radius:50%;"
        f"background:url(\"{_speed_svg()}\") center/100% 100%;opacity:.5;animation:fbhspin 18s linear infinite}}"
        ".hero .fduel .dwh::after{content:'';position:absolute;inset:0;border-radius:50%;"
        "background:radial-gradient(circle,#fff 0 30%,#E6F6FF 40%,rgba(150,210,255,.75) 52%,rgba(104,220,175,.3) 64%,transparent 72%);"
        "box-shadow:0 0 80px 30px rgba(200,235,255,.6)}"
        ".hero .fduel .wf{position:absolute;inset:0;background:#fff;" + anim("fd_wf") + "}")
    return "".join(css)


def duel_html() -> str:
    if "battle" not in EPISODE:
        return ""
    import random as _r
    rnd = _r.Random(8)
    sparks = "".join(f'<i style="--r:{rnd.uniform(0, 360):.0f}deg;--d:{rnd.uniform(40, 110):.0f}px;'
                     f'--c:{rnd.choice(["#FF4A4A", "#38FF7A", "#FFF3B0", "#FFFFFF", "#FFC861"])};'
                     f'animation-delay:-{rnd.uniform(0, .55):.2f}s"></i>' for _ in range(22))
    flashes = "".join(f'<i class="cf" style="left:{x}vw;top:{y}vh;animation-delay:-{d}s"></i>'
                      for x, y, d in [(12, 20, .3), (86, 26, 1.1), (30, 12, 1.9), (70, 14, .7), (48, 22, 2.2), (92, 60, 1.5)])
    card = ('<div class="fcard"><div class="shk"><i class="beam l"></i><i class="beam r"></i>' + flashes +
            '<div class="top">Main event<small>For the fate of your landing page</small></div>'
            f'<div class="fl"><img src="{devil_svg(True)}" alt=""></div>'
            f'<div class="fr"><img src="{sprite_uri("guy")}" alt=""></div>'
            '<div class="nm l"><b>The Void</b><span>RED CORNER · ∞ WINS</span></div>'
            '<div class="nm r"><b>Buzz</b><span>BLUE CORNER · 7 MISSIONS</span></div>'
            '<i class="boom"></i><div class="vs">VS</div>'
            f'<div class="wl"><img src="{wand_svg("bone")}" alt=""><i></i></div>'
            f'<div class="wr"><img src="{wand_svg("holly", True)}" alt=""><i></i></div>'
            '<i class="tg l"></i><i class="tg r"></i>'
            '<div class="wt l">BONE WAND · CURSED CORE · 13½″</div><div class="wt r">HOLLY WAND · STAR CORE · 11″</div>'
            '</div><i class="wf"></i></div>')
    bh = ('<span class="dbh"><i class="glow"></i><span class="tilt"><i></i><i></i></span><i class="halo"></i>'
          '<i class="core"></i><span class="tilt front"><i></i><i></i></span></span>')
    props = "".join(f'<i class="prop" style="left:{x - w / 2:.0f}px;top:{y - h}px;width:{w}px;height:{h}px;'
                    f'background-image:url(&quot;{prop_svg(k)}&quot;)"></i>' for k, x, y, w, h in PROPS)
    duel = ('<div class="fduel"><i class="crow"></i><i class="crow b"></i><div class="jit"><div class="cam"><div class="floor">'
            + props + '<div class="actors">'
            + bh +
            f'<div class="dv"><img class="g" src="{devil_svg(True)}" alt=""><img class="s" src="{devil_svg(True, True)}" alt=""><span class="wd"><img src="{wand_svg("bone")}" alt=""></span></div>'
            f'<div class="bz"><img src="{sprite_uri("guy")}" alt=""><span class="wb"><img src="{wand_svg("holly", True)}" alt=""></span></div>'
            f'<span class="beam g"><img src="{beam_svg("#38FF7A", "#0FD45A", 1)}" alt=""></span>'
            f'<span class="beam r"><img src="{beam_svg("#FF4A4A", "#E0101E", 2)}" alt=""></span>'
            f'<i class="tip g"></i><i class="tip r"></i><span class="ball">{sparks}</span><i class="gflash"></i>'
            '<i class="dbx"></i><i class="dwh"></i>'
            '<span class="bub b">EXPELLIARMUS!</span><span class="bub d">AVADA KEDAVRA!</span><span class="bub l">HA. HA. HA.</span>'
            '</div></div></div><i class="fog b"></i><i class="fog a"></i></div><i class="wf"></i></div>')
    return ('<div class="fdevs"></div>'
            f'<div class="fdev"><img src="{devil_svg(True)}" alt=""></div>' + card + duel)
