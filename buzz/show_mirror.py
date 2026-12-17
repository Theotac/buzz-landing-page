"""THE FALL AND THE MIRROR: the dark, the black hole, the 3D platform, the mirror and the dark twin.

Everything sits in the heading's coordinates, like Buzz.
"""

import base64
import math

from buzz.drawings import sprite_uri, star_tile, svg_uri
from buzz.stage import BH, FS, HOP_T, LP, M1, M2, M2_S, MH, MW, PLAT_BOX, PY, plat_th, plat_uv, plat_xy
from settings import EPISODE

SHARDS = [(-34, 170, -260, 9), (-12, 230, 200, 7), (8, 200, -140, 11), (26, 250, 320, 6), (40, 180, -300, 8),
          (-48, 240, 180, 6), (18, 150, 240, 10), (-4, 260, -220, 5), (52, 220, 150, 7), (-24, 140, 290, 9)]
GUN_P = 3 * FS * 1.15                                    # one pistol pixel on screen: a big, chunky gun
HAND = (LP - 3 + 22, PY - 9)                             # his outstretched mitten, with him at LP - 3
GUN_XY = (HAND[0] - 3.5 * GUN_P, HAND[1] - 10.5 * GUN_P)  # the pistol image's corner (grip in the mitten)
SHOT_FROM = (GUN_XY[0] + 18 * GUN_P, GUN_XY[1] + 5.5 * GUN_P)   # the muzzle
SHOT_TO = (M2[0] - 4, M2[1] - MH + 94)                   # the twin's face, in the moved mirror


def devil_svg(grin: bool, scared: bool = False) -> str:
    """Buzz's dark twin: a black astronaut with a glossy helmet, red rim light and red slit eyes, standing in
    smoke. With the grin: a wide mouth of sharp teeth, horns through the helmet and glowing cracks."""
    def q(p0, c, p1, t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
    up_, lo_ = ((37, 58), (60, 70), (83, 58)), ((37, 58), (60, 88), (83, 58))
    teeth = ""
    n = 10
    for i in range(n):
        a, b = i / n, (i + 1) / n
        (x0, y0), (x1, y1) = q(*up_, a), q(*up_, b)
        teeth += f"<path d='M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} L{(x0 + x1) / 2:.1f} {(y0 + y1) / 2 + 5.5:.1f}Z'/>"
        if 0 < i < n - 1:
            (x0, y0), (x1, y1) = q(*lo_, a), q(*lo_, b)
            teeth += f"<path d='M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} L{(x0 + x1) / 2:.1f} {(y0 + y1) / 2 - 5:.1f}Z'/>"
    eye = "#FF2236" if grin else "#B3101F"
    if scared:                                   # being sucked into the black hole: pure terror
        face = ("<path d='M37 41 L54 34' stroke='#FF2236' stroke-width='1.4' filter='url(#gl)'/>"
                "<path d='M83 41 L66 34' stroke='#FF2236' stroke-width='1.4' filter='url(#gl)'/>"
                "<g filter='url(#gl)'><ellipse cx='46' cy='50' rx='8' ry='7.5' fill='#FF8A94'/>"
                "<ellipse cx='74' cy='50' rx='8' ry='7.5' fill='#FF8A94'/></g>"
                "<ellipse cx='46' cy='50' rx='6.2' ry='5.8' fill='#FFF1E6'/><ellipse cx='74' cy='50' rx='6.2' ry='5.8' fill='#FFF1E6'/>"
                "<circle cx='46' cy='50.5' r='1.5' fill='#E0101E'/><circle cx='74' cy='50.5' r='1.5' fill='#E0101E'/>"
                "<ellipse cx='60' cy='68' rx='9' ry='8.5' fill='#2A0005' stroke='#5A0A12' stroke-width='.8'/>"
                "<ellipse cx='60' cy='70.5' rx='5' ry='4' fill='#FF2236' opacity='.5' filter='url(#bl)'/>"
                "<g fill='#EFE6CF'><path d='M53 62 L55 65 L57 61.6Z'/><path d='M57.5 61.3 L59.5 64.6 L61.5 61.2Z'/>"
                "<path d='M62 61.4 L64 64.8 L66 61.8Z'/></g>")
        extra = ("<g fill='url(#horn)' stroke='#FF2A3C' stroke-width='.8'>"
                 "<path d='M38 26 Q20 16 16 -2 Q30 10 46 20Z'/><path d='M82 26 Q100 16 104 -2 Q90 10 74 20Z'/></g>")
        grin = False
    face = (f"<g filter='url(#gl)'><path d='M39 49 Q47 42 56 48 Q47 53 39 49Z' fill='{eye}'/>"
            f"<path d='M81 49 Q73 42 64 48 Q73 53 81 49Z' fill='{eye}'/></g>"
            "<ellipse cx='48' cy='48.3' rx='.9' ry='3' fill='#000'/><ellipse cx='72' cy='48.3' rx='.9' ry='3' fill='#000'/>") \
        if not scared else face
    extra = "" if not scared else extra
    if grin:
        face += ("<path d='M36 41 L55 45' stroke='#FF2236' stroke-width='1.2' filter='url(#gl)'/>"
                 "<path d='M84 41 L65 45' stroke='#FF2236' stroke-width='1.2' filter='url(#gl)'/>"
                 f"<path d='M37 58 Q60 70 83 58 Q60 88 37 58Z' fill='#2A0005'/>"
                 "<ellipse cx='60' cy='66' rx='16' ry='4' fill='#FF2236' opacity='.45' filter='url(#bl)'/>"
                 f"<g fill='#EFE6CF' stroke='#3B0A0A' stroke-width='.4'>{teeth}</g>")
        extra = ("<g fill='url(#horn)' stroke='#FF2A3C' stroke-width='.8'>"
                 "<path d='M38 26 Q20 16 16 -2 Q30 10 46 20Z'/><path d='M82 26 Q100 16 104 -2 Q90 10 74 20Z'/></g>"
                 "<g fill='none' stroke='#FF2A3C' stroke-width='.9' filter='url(#gl)'>"
                 "<path d='M70 16 L76 24 L72 30 L79 36'/><path d='M44 18 L40 25 L45 29'/></g>")
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 -6 120 156'>"
           "<defs>"
           "<radialGradient id='hg' cx='.38' cy='.3' r='.8'><stop offset='0' stop-color='#2C2E38'/>"
           "<stop offset='.5' stop-color='#0D0E13'/><stop offset='1' stop-color='#030304'/></radialGradient>"
           "<linearGradient id='rim' x1='0' x2='1'><stop offset='0' stop-color='#FF2A3C' stop-opacity='.35'/>"
           "<stop offset='.45' stop-color='#FF2A3C' stop-opacity='0'/><stop offset='1' stop-color='#FF2A3C'/></linearGradient>"
           "<linearGradient id='horn' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='#120306'/>"
           "<stop offset='1' stop-color='#5A0A12'/></linearGradient>"
           "<radialGradient id='au'><stop offset='0' stop-color='#7A0F1E' stop-opacity='.75'/>"
           "<stop offset='.6' stop-color='#3A0610' stop-opacity='.35'/><stop offset='1' stop-color='#000' stop-opacity='0'/></radialGradient>"
           "<filter id='gl' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='1.6' result='b'/>"
           "<feMerge><feMergeNode in='b'/><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
           "<filter id='bl'><feGaussianBlur stdDeviation='2.5'/></filter>"
           "<filter id='sm' x='-30%' y='-30%' width='160%' height='160%'>"
           "<feTurbulence type='fractalNoise' baseFrequency='.035' numOctaves='3' seed='4'>"
           "<animate attributeName='baseFrequency' values='.03;.046;.03' dur='9s' repeatCount='indefinite'/></feTurbulence>"
           "<feDisplacementMap in='SourceGraphic' scale='16'/><feGaussianBlur stdDeviation='1.2'/></filter>"
           "</defs>"
           "<ellipse cx='60' cy='86' rx='58' ry='66' fill='url(#au)' filter='url(#sm)'/>"
           "<path d='M14 150 Q30 128 60 134 Q90 128 106 150Z' fill='#050506' opacity='.8' filter='url(#sm)'/>"
           + extra +
           "<g fill='#0B0C10' stroke='url(#rim)' stroke-width='1.4'>"
           "<path d='M34 88 Q21 100 25 124 L32 124 Q32 106 41 95Z'/><path d='M86 88 Q99 100 95 124 L88 124 Q88 106 79 95Z'/>"
           "<path d='M41 126 L57 126 L57 146 Q49 150 39 146Z'/><path d='M63 126 L79 126 L81 146 Q71 150 63 146Z'/>"
           "<path d='M34 96 Q30 84 42 80 L78 80 Q90 84 86 96 L88 128 Q60 136 32 128Z'/></g>"
           "<rect x='51' y='98' width='18' height='10' rx='2' fill='#16030A' stroke='#5A0A12'/>"
           "<circle cx='56' cy='103' r='1.8' fill='#FF2236' filter='url(#gl)'/>"
           "<circle cx='60' cy='50' r='37' fill='url(#hg)' stroke='url(#rim)' stroke-width='2'/>"
           "<path d='M30 40 Q36 22 56 17' fill='none' stroke='#fff' stroke-opacity='.14' stroke-width='3' stroke-linecap='round'/>"
           "<path d='M31 52 Q31 29 60 29 Q89 29 89 52 Q89 76 60 78 Q31 76 31 52Z' fill='#000' stroke='#2A0A0E' stroke-width='1.5'/>"
           "<path d='M38 42 Q44 33 58 32' fill='none' stroke='#fff' stroke-opacity='.2' stroke-width='2.2' stroke-linecap='round'/>"
           + face + "</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def plat_svg(cracked: bool) -> str:
    """The platform: a long slab of dark stone floating in space, running away from us to the upper right, its
    edges converging on a vanishing point, its underside broken off in jagged rock. Cracked: fresh cracks
    spreading out across the floor from where he lands, glowing faintly red."""
    import random as _r
    W, H = PLAT_BOX[2], PLAT_BOX[3]
    L = lambda x, y: (x - PLAT_BOX[0], y - PLAT_BOX[1])  # noqa: E731   heading -> drawing coordinates
    pts = lambda ps: " ".join(f"{a:.1f},{b:.1f}" for a, b in (L(x, y) for x, y in ps))  # noqa: E731
    if cracked:
        rnd = _r.Random(5)
        ub, vb = plat_uv(LP, PY)
        paths = []
        for k in range(10):
            a = k / 10 * 2 * math.pi + rnd.uniform(-.25, .25)
            u, v = ub, vb
            seg = [plat_xy(u, v)]
            ln = rnd.uniform(.08, .2)
            for _ in range(7):
                u += math.cos(a) * ln / 7 + rnd.uniform(-.006, .006)
                v = min(max(v + math.sin(a) * ln * 1.4 / 7 + rnd.uniform(-.03, .03), .03), .97)
                seg.append(plat_xy(min(max(u, 0), 1), v))
            paths.append("M" + " L".join(f"{a_:.1f} {b_:.1f}" for a_, b_ in (L(x, y) for x, y in seg)))
        bx, by = L(LP, PY)
        body = ("<g fill='none' stroke-linecap='round' stroke-linejoin='round'>"
                + "".join(f"<path d='{d}' stroke='#FF4A3A' stroke-opacity='.6' stroke-width='3.4' filter='url(#g)'/>"
                          f"<path d='{d}' stroke='#07080C' stroke-width='1.5'/>" for d in paths)
                + f"</g><ellipse cx='{bx:.0f}' cy='{by:.0f}' rx='20' ry='5' fill='#07080C' opacity='.7'/>")
        defs = "<filter id='g' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='2'/></filter>"
    else:
        rnd = _r.Random(9)
        top = [plat_xy(0, 0), plat_xy(1, 0), plat_xy(1, 1), plat_xy(0, 1)]
        side = [plat_xy(0, 1), plat_xy(1, 1)]
        side += [(x, y + plat_th(u)) for (x, y), u in ((plat_xy(1, 1), 1), (plat_xy(0, 1), 0))]
        under = [plat_xy(0, 1)]
        u = 0.0
        while u < 1:                                              # the jagged rock under the front edge
            u = min(u + rnd.uniform(.025, .06), 1)
            x, y = plat_xy(u, 1)
            under.append((x, y + plat_th(u) + rnd.uniform(4, 70) * (1 - .8 * u)))
        under.append(plat_xy(1, 1))
        grid = ""
        for k in range(1, 16):                                    # floor tiles, crowding together into the distance
            u = 1 - (1 - k / 16) ** 1.35
            (a, b), (c, d) = L(*plat_xy(u, 0)), L(*plat_xy(u, 1))
            grid += f"<path d='M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}'/>"
        for v in (.34, .67):
            (a, b), (c, d) = L(*plat_xy(0, v)), L(*plat_xy(1, v))
            grid += f"<path d='M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}'/>"
        old = ""
        for _ in range(9):                                        # old hairline cracks
            u, v = rnd.uniform(.05, .95), rnd.uniform(.15, .85)
            seg = [plat_xy(u, v)]
            for _ in range(4):
                u += rnd.uniform(-.03, .03); v = min(max(v + rnd.uniform(-.15, .15), .05), .95)
                seg.append(plat_xy(min(max(u, 0), 1), v))
            old += "<path d='M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in (L(x, y) for x, y in seg)) + "'/>"
        (b0x, b0y), (b1x, b1y) = L(*plat_xy(0, 0)), L(*plat_xy(1, 0))
        (f0x, f0y), (f1x, f1y) = L(*plat_xy(0, 1)), L(*plat_xy(1, 1))
        body = (f"<polygon points='{pts(under)}' fill='url(#rk)'/>"
                f"<polygon points='{pts(side)}' fill='url(#sd)'/>"
                f"<polygon points='{pts(top)}' fill='url(#tp)'/>"
                f"<g fill='none' stroke='#10131C' stroke-width='1' opacity='.55'>{grid}</g>"
                f"<g fill='none' stroke='#0C0E15' stroke-width='1.1' stroke-linecap='round' opacity='.75'>{old}</g>"
                f"<path d='M{b0x:.1f} {b0y:.1f} L{b1x:.1f} {b1y:.1f}' stroke='#68DCAF' stroke-opacity='.6' stroke-width='1.3'/>"
                f"<path d='M{f0x:.1f} {f0y:.1f} L{f1x:.1f} {f1y:.1f}' stroke='#A9B3CF' stroke-opacity='.55' stroke-width='1.3'/>")
        (n0x, n0y), (n1x, n1y) = L(*plat_xy(0, .5)), L(*plat_xy(1, .5))
        defs = (f"<linearGradient id='tp' gradientUnits='userSpaceOnUse' x1='{n0x:.0f}' y1='{n0y:.0f}' x2='{n1x:.0f}' y2='{n1y:.0f}'>"
                "<stop offset='0' stop-color='#4C5576'/><stop offset='.6' stop-color='#323952'/><stop offset='1' stop-color='#1E2233'/></linearGradient>"
                "<linearGradient id='sd' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#262B3E'/>"
                "<stop offset='1' stop-color='#151826'/></linearGradient>"
                "<linearGradient id='rk' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#171A27'/>"
                "<stop offset='1' stop-color='#07080D'/></linearGradient>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>"
           f"<defs>{defs}</defs>{body}</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _speed_svg() -> str:
    """Anime speed lines bursting out from the black hole as it implodes."""
    import random as _r
    rnd = _r.Random(3)
    wedges = []
    for k in range(64):
        a = k / 64 * 2 * math.pi + rnd.uniform(-.03, .03)
        w, r0 = rnd.uniform(.006, .02), rnd.uniform(120, 220)
        p = [(math.cos(a - w) * r0, math.sin(a - w) * r0), (math.cos(a) * 900, math.sin(a) * 900),
             (math.cos(a + w) * r0, math.sin(a + w) * r0)]
        wedges.append("<path d='M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in p) + "Z'/>")
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-900 -900 1800 1800'><g fill='#FFFFFF' opacity='.85'>"
           + "".join(wedges) + "</g></svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _fall_css(F: dict, pc) -> str:
    if not F:
        return ""

    def kf(name, frames):
        frames = sorted(frames, key=lambda f: f[0])
        return (f"@keyframes {name}{{0%{{{frames[0][1]}}}" + "".join(f"{pc(t)}{{{d}}}" for t, d in frames)
                + f"100%{{{frames[-1][1]}}}}}")

    anim = lambda name, extra="": f"animation:{name} {HOP_T}s linear infinite{extra}"  # noqa: E731
    dk, bh, lt, hit, col = F["dark"], F["bh"], F["light"], F["hit"], F["collapse"]
    io, ein, eout = "ease-in-out", "cubic-bezier(.55,0,.9,.4)", "cubic-bezier(.1,.6,.3,1)"
    css = ["div.hero.hero{z-index:9500}"]

    # the dark: the whole page dims to deep space, a faint field of stars in it
    css.append(kf("fdark", [(dk - .01, "opacity:0"), (dk + 1.4, "opacity:.6"), (dk + 3.4, "opacity:.94"),
                            (lt, "opacity:.94"), (lt + 3.4, "opacity:0")]))
    css.append(".hero .hbw{position:relative;z-index:9033}"
               ".hero .fdark{position:fixed;inset:-40px;z-index:9030;pointer-events:none;opacity:0;"
               f"background:url(\"{star_tile('#FFFFFF', .22)}\") 0 0/18px 18px,"
               "radial-gradient(ellipse at 22% 62%,#1A0E2E 0,#090B18 45%,#03040A 100%);"
               + anim("fdark") + "}")

    # the black hole: tears open with a shock ring, holds him, pulls him in; when he has fallen onto the platform
    # it trembles, implodes to a point, and is gone in a white flash, a lens streak and a burst of speed lines
    css.append(kf("fbh", [(bh - .01, "opacity:0;transform:scale(0) rotate(-90deg)"),
                          (bh + .05, f"opacity:1;transform:scale(.05) rotate(-90deg);animation-timing-function:{eout}"),
                          (bh + 2.4, "opacity:1;transform:scale(1.08) rotate(0deg)"),
                          (bh + 3.6, f"opacity:1;transform:scale(1) rotate(0deg);animation-timing-function:{io}"),
                          (hit - 4, f"opacity:1;transform:scale(1) rotate(0deg);animation-timing-function:{io}"),
                          (hit, "opacity:1;transform:scale(1.16) rotate(0deg)"),
                          (col - 1.0, "opacity:1;transform:scale(1) rotate(0deg)")]
                         + [(col - .9 + .08 * k_, f"opacity:1;transform:translate({(-1) ** k_ * 4}px,{(-1) ** (k_ // 2) * 2}px) "
                                                   f"scale({1.02 + .01 * k_:.2f}) rotate(0deg)") for k_ in range(10)]
                         + [(col - .05, f"opacity:1;transform:scale(1.14) rotate(0deg);animation-timing-function:cubic-bezier(.7,0,.95,.5)"),
                            (col + .42, "opacity:1;transform:scale(.01) rotate(220deg)"),
                            (col + .46, "opacity:0;transform:scale(0) rotate(220deg)")]))
    css.append(kf("fshock", [(bh - .01, "opacity:0;transform:scale(.1)"), (bh + .1, "opacity:1;transform:scale(.2)"),
                             (bh + 2.2, "opacity:0;transform:scale(3.4)"),
                             (col + .4, "opacity:0;transform:scale(.05)"), (col + .45, "opacity:1;transform:scale(.1)"),
                             (col + 2.0, "opacity:0;transform:scale(6)")]))
    css.append(kf("fxflash", [(col + .38, "opacity:0;transform:scale(.1)"), (col + .48, "opacity:1;transform:scale(1)"),
                              (col + 1.5, "opacity:0;transform:scale(2.4)")]))
    css.append(kf("fxstreak", [(col + .4, "opacity:0;transform:scaleX(0) scaleY(1)"),
                               (col + .5, "opacity:1;transform:scaleX(1) scaleY(1)"),
                               (col + 1.6, "opacity:0;transform:scaleX(1.5) scaleY(.2)")]))
    css.append(kf("fxspeed", [(col + .42, "opacity:0;transform:scale(.5) rotate(0deg)"),
                              (col + .55, "opacity:.9;transform:scale(.8) rotate(4deg)"),
                              (col + 1.3, "opacity:0;transform:scale(1.5) rotate(10deg)")]))
    disk = ("background:conic-gradient(from 0deg,#FFF4DC,#FFB65C 40deg,rgba(255,110,40,.35) 110deg,#FFD9A0 170deg,"
            "#FFF4DC 200deg,#FF9A3C 260deg,rgba(200,60,40,.3) 320deg,#FFF4DC 360deg);"
            "-webkit-mask:radial-gradient(circle,transparent 0 27%,#000 31%,#000 50%,transparent 71%);"
            "mask:radial-gradient(circle,transparent 0 27%,#000 31%,#000 50%,transparent 71%);")
    css.append(
        f".hero .fbh,.hero .fbx{{position:absolute;left:{BH[0]}px;top:{BH[1]}px;width:0;height:0;z-index:9031;"
        "pointer-events:none}"
        f".hero .fbh{{opacity:0;{anim('fbh')}}}"
        ".hero .fbh>*,.hero .fbx>*{position:absolute;left:0;top:0}"
        ".hero .fbh .glow{width:760px;height:760px;margin:-380px 0 0 -380px;border-radius:50%;"
        "background:radial-gradient(circle,rgba(255,150,80,.38) 0,rgba(160,60,140,.22) 28%,rgba(40,20,80,.12) 48%,transparent 68%)}"
        ".hero .fbh .tilt{width:560px;height:560px;margin:-280px 0 0 -280px;transform:rotateX(76deg)}"
        ".hero .fbh .tilt.front{clip-path:inset(50% -30% -30% -30%)}"
        f".hero .fbh .tilt i{{position:absolute;inset:0;border-radius:50%;{disk}filter:blur(1px);"
        "animation:fbhspin 3.4s linear infinite}"
        ".hero .fbh .tilt i+i{inset:-10%;animation-duration:5.8s;opacity:.55;filter:blur(4px)}"
        "@keyframes fbhspin{to{rotate:360deg}}"
        ".hero .fbh .halo{width:232px;height:232px;margin:-116px 0 0 -116px;border-radius:50%;"
        "background:radial-gradient(circle,transparent 0 56%,#FFF6E4 59%,#FFB65C 62%,rgba(255,120,50,.4) 66%,transparent 74%);"
        "filter:blur(.6px);animation:fhalo 4s ease-in-out infinite}"
        "@keyframes fhalo{50%{transform:scale(1.04);filter:blur(1.4px)}}"
        ".hero .fbh .core{width:144px;height:144px;margin:-72px 0 0 -72px;border-radius:50%;background:#000;"
        "box-shadow:0 0 0 2px rgba(255,236,200,.95),0 0 26px 8px rgba(255,170,90,.7),0 0 90px 30px rgba(255,110,60,.3)}"
        ".hero .fbh .suck{width:0;height:0;animation:fbhspin 14s linear infinite reverse}"
        ".hero .fbh .suck b{position:absolute;left:-6px;top:-8px;color:#FFE9C8;font-size:12px;font-weight:400;"
        "text-shadow:0 0 6px #FFB65C;opacity:0;animation:fsuck 4.2s cubic-bezier(.5,0,.9,.5) infinite}"
        "@keyframes fsuck{0%{opacity:0;transform:rotate(var(--a)) translateX(var(--r)) scale(1)}"
        "15%{opacity:.95}100%{opacity:0;transform:rotate(calc(var(--a) + 200deg)) translateX(60px) scale(.2)}}"
        ".hero .fbx .shock{width:300px;height:300px;margin:-150px 0 0 -150px;border-radius:50%;opacity:0;"
        "box-shadow:0 0 0 3px #FFE2B0,0 0 30px 6px rgba(255,170,90,.8),inset 0 0 30px 6px rgba(255,170,90,.6);"
        f"{anim('fshock')}}}"
        ".hero .fbx .flash{width:360px;height:360px;margin:-180px 0 0 -180px;border-radius:50%;opacity:0;"
        "background:radial-gradient(circle,#fff 0 10%,rgba(255,240,220,.85) 22%,rgba(255,180,120,.3) 45%,transparent 70%);"
        f"{anim('fxflash')}}}"
        ".hero .fbx .streak{width:1500px;height:10px;margin:-5px 0 0 -750px;border-radius:50%;opacity:0;"
        "background:radial-gradient(ellipse,#fff 0,rgba(190,230,255,.9) 25%,rgba(104,220,175,.35) 55%,transparent 72%);"
        f"filter:blur(.5px);{anim('fxstreak')}}}"
        f".hero .fbx .speed{{width:1400px;height:1400px;margin:-700px 0 0 -700px;opacity:0;"
        f"background:url(\"{_speed_svg()}\") center/100% 100%;{anim('fxspeed')}}}")

    if F.get("short"):                              # the website's version: only the dark and the black hole
        return "".join(css)
    mir, (g0, g1), refl, grin, (w0, w1) = F["mirror"], F["glide"], F["refl"], F["grin"], F["grow"]
    shot, smash, p0, p1, land = F["shot"], F["smash"], F["plat"], F["plat_off"], F["land"]

    # the platform: spreads out from where he'll land just before he gets there; the floor cracks under his feet
    bxp = (LP - PLAT_BOX[0]) / PLAT_BOX[2] * 100
    byp = (PY - PLAT_BOX[1]) / PLAT_BOX[3] * 100
    css.append(kf("fplat", [(p0 - .01, f"opacity:0;clip-path:circle(0% at {bxp:.1f}% {byp:.1f}%)"),
                            (p0 + .05, f"opacity:1;clip-path:circle(0% at {bxp:.1f}% {byp:.1f}%);animation-timing-function:{eout}"),
                            (p0 + 1.6, f"opacity:1;clip-path:circle(120% at {bxp:.1f}% {byp:.1f}%)"),
                            (p1, f"opacity:1;clip-path:circle(120% at {bxp:.1f}% {byp:.1f}%)"),
                            (p1 + 1.6, f"opacity:0;clip-path:circle(120% at {bxp:.1f}% {byp:.1f}%)")]))
    css.append(kf("fcrk", [(land - .01, f"clip-path:circle(0% at {bxp:.1f}% {byp:.1f}%)"),
                           (land + .5, f"clip-path:circle(10% at {bxp:.1f}% {byp:.1f}%);animation-timing-function:ease-out"),
                           (land + 2.2, f"clip-path:circle(22% at {bxp:.1f}% {byp:.1f}%)")]))
    css.append(kf("fdust", [(land - .01, "opacity:0;transform:scale(.3,.3)"), (land + .05, "opacity:.9;transform:scale(.5,.5)"),
                            (land + 1.1, "opacity:0;transform:scale(1.6,1)")]))
    css.append(
        f".hero .fplat{{position:absolute;left:{PLAT_BOX[0]}px;top:{PLAT_BOX[1]}px;width:{PLAT_BOX[2]}px;height:{PLAT_BOX[3]}px;"
        f"z-index:9032;pointer-events:none;opacity:0;{anim('fplat')}}}"
        f".hero .fplat>i{{position:absolute;inset:0;background:center/100% 100% no-repeat}}"
        f".hero .fplat .base{{background-image:url(\"{plat_svg(False)}\");"
        "filter:drop-shadow(0 -2px 12px rgba(104,220,175,.22)) drop-shadow(0 22px 26px rgba(0,0,0,.6))}"
        f".hero .fplat .crk{{background-image:url(\"{plat_svg(True)}\");{anim('fcrk')}}}"
        f".hero .fplat .dust{{left:{LP - PLAT_BOX[0] - 40}px;top:{PY - PLAT_BOX[1] - 10}px;width:80px;height:20px;inset:auto;"
        "border-radius:50%;opacity:0;background:radial-gradient(ellipse,rgba(200,205,220,.7),rgba(200,205,220,0) 70%);"
        f"{anim('fdust')}}}")

    # the mirror: a free-standing oval mirror on two posts, its glass tilted back on its pivots, all in 3D.
    # It pops up in front of the hole turned towards him as he comes, shudders when he hits it, then drifts
    # up the platform ahead of him, swinging round to face him
    x1, y1 = M1[0] - MW / 2, M1[1] - MH
    x2, y2 = M2[0] - MW / 2, M2[1] - MH
    T = lambda x, y, s, r=0: f"transform:translate({x:.0f}px,{y:.0f}px) rotate({r}deg) scale({s})"  # noqa: E731
    mf = [(mir - .01, f"opacity:0;{T(x1, y1 + 30, .1, -10)}"),
          (mir + .1, f"opacity:1;{T(x1, y1 + 20, .2, -8)};animation-timing-function:{eout}"),
          (mir + .95, f"opacity:1;{T(x1, y1, 1.04, 1)}"), (mir + 1.3, f"opacity:1;{T(x1, y1, 1)}"),
          (hit, f"opacity:1;{T(x1, y1, 1)}"), (hit + .08, f"opacity:1;{T(x1 - 9, y1, 1, -3)}"),
          (hit + .25, f"opacity:1;{T(x1 + 5, y1, 1, 2)}"), (hit + .45, f"opacity:1;{T(x1 - 2, y1, 1)}"),
          (g0, f"opacity:1;{T(x1, y1, 1)};animation-timing-function:{io}"),
          (g1, f"opacity:1;{T(x2, y2, M2_S)}"),
          (smash, f"opacity:1;{T(x2, y2, M2_S)}")]
    for k_, (dx, r) in enumerate([(-7, -2), (6, 2), (-4, -1), (3, 1), (0, 0)]):
        mf.append((smash + .07 * (k_ + 1), f"opacity:1;{T(x2 + dx, y2, M2_S, r)}"))
    mf += [(smash + 1.6, f"opacity:1;{T(x2, y2, M2_S)};animation-timing-function:{ein}"),
           (smash + 3.0, f"opacity:0;{T(x2, y2 + 24, M2_S * .96)}")]
    css.append(kf("fmir", mf))
    css.append(kf("fmrot", [(g0, f"transform:rotateY(-44deg);animation-timing-function:{io}"), (g1, "transform:rotateY(34deg)")]))
    css.append(kf("fmtilt", [(hit - .01, "transform:rotateX(-16deg)"), (hit + .1, "transform:rotateX(-30deg)"),
                             (hit + .5, "transform:rotateX(-6deg)"), (hit + 1.0, "transform:rotateX(-19deg)"),
                             (hit + 1.5, "transform:rotateX(-16deg)")]))
    css.append(kf("fmflash", [(mir - .01, "opacity:0"), (mir + .3, "opacity:.9"), (mir + 1.2, "opacity:0"),
                              (hit - .01, "opacity:0"), (hit + .05, "opacity:.8"), (hit + .9, "opacity:0"),
                              (smash - .01, "opacity:0"), (smash + .04, "opacity:1"), (smash + 1.3, "opacity:0")]))
    # the twin: slowly there, the same size as him; then the grin, and it grows and grows into the glass
    BIG = 4.4                                       # drawn at full size, so it stays sharp as it grows
    RW, RH = 46 * BIG, 60 * BIG
    s0 = FS / M2_S * .9
    org = 6 + .64 * RH                              # where its face (the scaling origin) sits, before moving

    def tw(face_y, k):                              # put the face at face_y above the glass bottom, at scale k
        return f"transform:translateY({org - face_y:.0f}px) scale({k / BIG:.3f})"
    css.append(kf("frefl", [(refl - .01, f"opacity:0;filter:brightness(.3);{tw(50, s0)}"),
                            (refl + 2.6, f"opacity:1;filter:brightness(1);{tw(50, s0)}"),
                            (w0, f"opacity:1;filter:brightness(1);{tw(50, s0)};animation-timing-function:cubic-bezier(.4,0,.7,.6)"),
                            (w1, f"opacity:1;filter:brightness(1);{tw(84, 3.3)}"),
                            (smash, f"opacity:1;filter:brightness(1);{tw(84, 3.3)}"),
                            (smash + .12, f"opacity:1;filter:brightness(3);{tw(84, 3.5)}"),
                            (smash + 1.2, f"opacity:0;filter:brightness(1);{tw(74, 4.2)}")]))
    css.append(kf("fgrin", [(grin - .01, "opacity:0"), (grin + 1.6, "opacity:1")]))
    css.append(kf("fred", [(grin - .01, "opacity:0"), (w1, "opacity:1"), (smash, "opacity:1"), (smash + .8, "opacity:0")]))
    css.append(kf("fcrack", [(smash - .01, "opacity:0;transform:scale(.2)"), (smash + .12, "opacity:1;transform:scale(1)"),
                             (smash + 1.6, "opacity:1;transform:scale(1)"), (smash + 2.8, "opacity:0;transform:scale(1)")]))
    cracks = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-65 -90 130 200'><g fill='none' stroke='#FFFFFF' "
              "stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round' opacity='.95'>"
              "<path d='M0 0 L-14 -22 L-12 -40 L-30 -66 L-34 -90'/><path d='M0 0 L20 -16 L28 -38 L52 -50 L66 -70'/>"
              "<path d='M0 0 L26 8 L46 4 L66 18'/><path d='M0 0 L14 24 L10 52 L30 80 L34 110'/>"
              "<path d='M0 0 L-18 20 L-40 26 L-66 46'/><path d='M0 0 L-26 -4 L-48 -16 L-66 -12'/>"
              "<path d='M0 0 L-6 34 L-22 62 L-20 110'/>"
              "<path d='M-12 -18 L8 -12 L18 -4 L22 10 L10 20 L-8 22 L-20 8 Z' stroke-width='1.1'/>"
              "<path d='M-28 -40 L2 -34 L34 -30 L40 0 L30 34 L-2 44 L-36 30 L-42 -8 Z' stroke-width='.8' opacity='.6'/>"
              "</g><circle r='4' fill='#0A0B10'/></svg>")
    GX, GY, GW, GH = 16, 12, 92, 164                                 # the oval glass, in the mirror's box
    cy = GY + GH * .5
    wood = "linear-gradient(90deg,#1A1210,#4A3428 40%,#2A1D17 70%,#0E0A08)"
    css.append(
        f".hero .fmir{{position:absolute;left:0;top:0;width:{MW}px;height:{MH}px;z-index:9034;pointer-events:none;"
        f"transform-origin:50% 100%;opacity:0;{anim('fmir')}}}"
        ".hero .fmir .m3d{position:absolute;inset:0;perspective:640px;perspective-origin:30% 30%}"
        f".hero .fmir .slab{{position:absolute;inset:0;transform-style:preserve-3d;transform:rotateY(-44deg);{anim('fmrot')}}}"
        # two dark wooden posts with feet that stand out towards us and away from us
        f".hero .fmir .post{{position:absolute;top:30px;bottom:6px;width:8px;border-radius:4px 4px 1px 1px;background:{wood};"
        "box-shadow:0 0 0 1px #07080C}"
        ".hero .fmir .post.l{left:2px}.hero .fmir .post.r{right:2px}"
        ".hero .fmir .post::before{content:'';position:absolute;left:-2px;top:-8px;width:12px;height:12px;border-radius:50%;"
        "background:radial-gradient(circle at 35% 35%,#C9A86A,#6A4A20 70%);box-shadow:0 0 0 1px #07080C}"
        f".hero .fmir .foot{{position:absolute;bottom:0;width:70px;height:7px;margin-left:-35px;border-radius:4px;"
        f"background:{wood};box-shadow:0 0 0 1px #07080C;transform:rotateY(90deg)}}"
        ".hero .fmir .foot.l{left:6px}.hero .fmir .foot.r{left:calc(100% - 6px)}"
        # the oval glass, on pivots halfway up the posts, tilted back; a thick dark rim behind it gives it depth
        f".hero .fmir .glass{{position:absolute;left:{GX}px;top:{GY}px;width:{GW}px;height:{GH}px;"
        f"transform-style:preserve-3d;transform-origin:50% 50%;{anim('fmtilt')}}}"
        ".hero .fmir .glass .rim{position:absolute;inset:-6px;border-radius:50%;background:#0B0806}"
        ".hero .fmir .glass .rim.a{transform:translateZ(-2px)}.hero .fmir .glass .rim.b{transform:translateZ(-4px)}"
        ".hero .fmir .glass .rim.c{transform:translateZ(-6px);box-shadow:0 0 40px 12px rgba(190,215,255,.2)}"
        ".hero .fmir .face{position:absolute;inset:0;border-radius:50%;overflow:hidden;"
        "box-shadow:0 0 0 5px #2C1E16,0 0 0 6px #C9A86A,0 0 0 8px #07080C,inset 0 0 30px rgba(0,0,0,.5);"
        "background:radial-gradient(ellipse at 40% 30%,#9AA7C0 0,#55627E 35%,#232A3B 75%,#151926 100%)}"
        ".hero .fmir .face::before{content:'';position:absolute;inset:-40%;z-index:3;"
        "background:linear-gradient(112deg,transparent 40%,rgba(255,255,255,.34) 45%,transparent 50%,"
        "transparent 57%,rgba(255,255,255,.16) 60%,transparent 63%);animation:fsheen 9s ease-in-out infinite}"
        "@keyframes fsheen{0%,100%{transform:translateX(-26%)}50%{transform:translateX(26%)}}"
        f".hero .fmir .refl{{position:absolute;left:50%;bottom:6px;width:{RW}px;height:{RH}px;margin-left:-{RW / 2}px;"
        f"transform-origin:50% 36%;opacity:0;z-index:1;{anim('frefl')}}}"
        f".hero .fmir .refl img{{position:absolute;inset:0;width:{RW}px;height:{RH}px}}"
        f".hero .fmir .refl .grin{{opacity:0;{anim('fgrin', ',fbreath 3.2s ease-in-out infinite')}}}"
        "@keyframes fbreath{50%{filter:brightness(1.25) drop-shadow(0 0 2px rgba(255,34,54,.7))}}"
        ".hero .fmir .red{position:absolute;inset:0;z-index:2;opacity:0;"
        "background:radial-gradient(ellipse at 50% 44%,transparent 28%,rgba(224,40,60,.3) 68%,rgba(70,4,14,.85));"
        f"{anim('fred', ',fpulse 2.4s ease-in-out infinite')}}}"
        "@keyframes fpulse{50%{filter:brightness(1.4)}}"
        f".hero .fmir .crack{{position:absolute;inset:0;z-index:4;opacity:0;"
        f"background:url(\"{svg_uri(cracks)}\") center/100% 100%;"
        "filter:drop-shadow(0 0 2px rgba(255,255,255,.9));" + anim("fcrack") + "}"
        ".hero .fmir .flash{position:absolute;inset:-30px;z-index:5;opacity:0;border-radius:50%;"
        "background:radial-gradient(circle,#fff 0,rgba(255,255,255,.7) 30%,transparent 70%);" + anim("fmflash") + "}")
    for k_, (dx, dy, rot, sz) in enumerate(SHARDS):
        d = smash + .03 * k_
        css.append(kf(f"fsh{k_}", [(d - .01, "opacity:0;transform:translate(0,0) rotate(0)"),
                                   (d + .05, f"opacity:1;transform:translate({dx * .3:.0f}px,-6px) rotate(10deg);animation-timing-function:cubic-bezier(.4,0,.8,.6)"),
                                   (d + 1.9, f"opacity:0;transform:translate({dx * 2.2:.0f}px,{dy}px) rotate({rot}deg)")]))
        css.append(f".hero .fmir .sh{k_}{{position:absolute;left:{MW / 2 - sz / 2:.0f}px;top:{cy:.0f}px;width:{sz}px;"
                   f"height:{sz * 1.4:.0f}px;z-index:6;opacity:0;background:linear-gradient(135deg,#F4F8FF,#7D8AA6);"
                   "clip-path:polygon(50% 0,100% 70%,20% 100%);filter:drop-shadow(0 0 3px rgba(255,255,255,.8));"
                   f"{anim(f'fsh{k_}')}}}")

    # the pistol: big and chunky, in his outstretched mitten while he aims; it kicks when he fires
    gt = [(a_, b_) for a_, b_ in F["gun"]][0]
    gx, gy = GUN_XY
    gs = 18 * GUN_P
    css.append(kf("fgun", [(gt[0] - .01, "opacity:0;transform:rotate(0deg)"), (gt[0] + .3, "opacity:1;transform:rotate(-8deg)"),
                           (gt[0] + .9, "opacity:1;transform:rotate(0deg)"), (shot, "opacity:1;transform:rotate(0deg)"),
                           (shot + .08, "opacity:1;transform:translateX(-4px) rotate(-16deg)"),
                           (shot + .6, f"opacity:1;transform:rotate(0deg);animation-timing-function:{io}"),
                           (gt[1] - .01, "opacity:1;transform:rotate(0deg)"), (gt[1], "opacity:0;transform:rotate(0deg)")]))
    css.append(f".hero .fgun{{position:absolute;left:{gx:.1f}px;top:{gy:.1f}px;width:{gs:.1f}px;height:{gs:.1f}px;z-index:9034;"
               f"pointer-events:none;opacity:0;transform-origin:{3.5 / 18 * 100:.0f}% {10.5 / 18 * 100:.0f}%;"
               f"image-rendering:pixelated;filter:drop-shadow(0 0 3px rgba(160,190,255,.35));{anim('fgun')}}}")

    # the shot: a muzzle flash, and a slow glowing tracer into the twin's face
    (ax, ay), (bx, by) = SHOT_FROM, SHOT_TO
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    B = lambda x, y: f"transform:translate({x:.0f}px,{y:.0f}px) rotate({ang:.1f}deg)"  # noqa: E731
    css.append(kf("fbul", [(shot - .01, f"opacity:0;{B(ax, ay)}"), (shot + .02, f"opacity:1;{B(ax, ay)}"),
                           (smash - .02, f"opacity:1;{B(bx, by)}"), (smash, f"opacity:0;{B(bx, by)}")]))
    css.append(kf("fmuz", [(shot - .01, "opacity:0;transform:scale(.2)"), (shot + .06, "opacity:1;transform:scale(1.3)"),
                           (shot + .45, "opacity:0;transform:scale(.6)")]))
    css.append(
        ".hero .fbul{position:absolute;left:0;top:0;width:0;height:0;z-index:9035;pointer-events:none;opacity:0;"
        + anim("fbul") + "}"
        ".hero .fbul::before{content:'';position:absolute;right:-4px;top:-2px;width:52px;height:4px;border-radius:4px;"
        "background:linear-gradient(90deg,rgba(255,214,120,0),rgba(255,214,120,.8) 70%,#FFFBEA);"
        "box-shadow:0 0 8px #FFC861,0 0 18px rgba(255,170,60,.7)}"
        f".hero .fmuz{{position:absolute;left:{ax - 18:.0f}px;top:{ay - 18:.0f}px;width:36px;height:36px;z-index:9035;"
        "pointer-events:none;opacity:0;border-radius:50%;"
        "background:radial-gradient(circle,#FFFBEA 0,#FFD36B 30%,rgba(255,140,40,.5) 55%,transparent 72%);"
        + anim("fmuz") + "}")
    return "".join(css)


def fall_html() -> str:
    if not set(EPISODE) - {"rake"}:
        return ""
    if "blackhole" in EPISODE:
        return _fall_html_full().split('<div class="fplat">')[0]
    return _fall_html_full()


def _fall_html_full() -> str:
    stars = "".join(f'<b style="--a:{a}deg;--r:{r}px;animation-delay:{d:.1f}s">✦</b>'
                    for a, r, d in [(0, 300, 0), (40, 260, 1.3), (95, 320, 2.6), (140, 280, .7), (185, 310, 3.4),
                                    (230, 270, 1.9), (275, 330, .3), (320, 290, 2.9), (65, 350, 3.8), (210, 340, 1.1)])
    return ('<i class="fdark"></i>'
            f'<div class="fbh"><i class="glow"></i><span class="tilt"><i></i><i></i></span>'
            f'<i class="halo"></i><i class="core"></i><span class="tilt front"><i></i><i></i></span>'
            f'<span class="suck">{stars}</span></div>'
            '<div class="fbx"><i class="speed"></i><i class="shock"></i><i class="streak"></i><i class="flash"></i></div>'
            '<div class="fplat"><i class="base"></i><i class="crk"></i><i class="dust"></i></div>'
            '<div class="fmir"><div class="m3d"><div class="slab"><i class="foot l"></i><i class="foot r"></i>'
            '<i class="post l"></i><i class="post r"></i><div class="glass"><i class="rim c"></i><i class="rim b"></i>'
            '<i class="rim a"></i><div class="face">'
            f'<span class="refl"><img src="{devil_svg(False)}" alt=""><img class="grin" src="{devil_svg(True)}" alt=""></span>'
            '<i class="red"></i><i class="crack"></i></div></div></div></div><i class="flash"></i>'
            + "".join(f'<i class="sh{k}"></i>' for k in range(len(SHARDS))) +
            f'</div><img class="fgun" src="{sprite_uri("pistol")}" alt=""><i class="fbul"></i><i class="fmuz"></i>')
