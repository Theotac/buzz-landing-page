"""THE RAKE: Buzz steps on a rake, it hits him in the face, and that's the end of him. Almost.

His hollow self floats out of his body (like in Doctor Strange), wanders around the page while the body lies there,
and makes a deal with an angel. One touch on the head, and he slowly falls back into himself.
"""

import math

from buzz.drawings import svg_uri, tight_uri
from buzz.stage import BW, HOP_T, SPOT
from looks.sizes import PIX_CORNERS
from settings import EPISODE

GY = 418                         # the ground he walks on, in heading coordinates (under the heading's text)
GX0, GX1 = -14, 496              # ...from here to here
RAKE_X = 262                     # where the rake's comb lies
BODY = (112, GY - 17)            # where his body ends up, flat on its back
TALK_X = 206                     # where his hollow self stands to talk
ANGEL_X = 336                    # where the angel comes down
LINES = [("a", "You stepped on a rake"), ("g", "I noticed. Can I go back?"), ("a", "What do I get?"),
         ("g", "I'll finish all 7 missions"), ("a", "And look where you step?"), ("g", "Deal!")]
SAY = 2.5                        # seconds per line
IO = "ease-in-out"


def rake_trip(t, at, hop, dead, R):
    """Moves Buzz's body through the scene and notes in R when everything else has to happen. Starts on the 'L'."""
    x, y = 15, SPOT[15][1]
    R["ground"] = t
    at(t + 2.2, x, y)                                            # the ground and the rake arrive; he has a look
    at(t + 2.45, x, y, 1.14, .8)
    at(t + 2.6, x, y, .92, 1.12, ease="cubic-bezier(.2,.7,.4,1)")
    at(t + 3.1, 44, y - 46, ease="cubic-bezier(.6,0,.8,.5)")
    at(t + 4.0, 76, GY, 1.2, .76)
    at(t + 4.25, 76, GY)
    t += 4.6
    R["tune"] = (t, t + 4.0)                                     # off he goes, whistling, not looking down
    for a, b in ((76, 118), (118, 160), (160, 204)):
        t = hop(t + .15, (a, GY), (b, GY), h=16)
    at(t + .3, 204, GY)
    at(t + .65, 226, GY - 12, rot=-7, ease=IO)                   # one big careless step...
    at(t + .95, RAKE_X - 14, GY - 8, rot=4)
    t += .95
    R["step"] = t                                                # ...right onto the teeth
    at(t + .42, RAKE_X - 14, GY - 4)
    hit = R["hit"] = t + .56
    at(hit, RAKE_X - 14, GY - 3, .86, 1.06, rot=-6)
    bx, by = BODY
    at(hit + .4, 200, GY - 74, rot=-230, ease="cubic-bezier(.5,0,.9,.6)")     # he goes flying
    at(hit + .8, bx + 24, by, 1, 1, rot=-450)
    at(hit + 1.0, bx + 10, by - 14, rot=-450, ease="cubic-bezier(.5,0,.9,.6)")
    at(hit + 1.2, bx, by, rot=-450)
    down = R["down"] = hit + 1.2
    out = R["out"] = down + 1.5                                  # his hollow self leaves
    R["what"] = (out + 3.6, out + 6.2)
    R["roam"] = out + 8.4
    R["angel"] = R["roam"] + 13.6
    R["talk"] = R["angel"] + 3.2
    R["joy"] = R["talk"] + SAY * len(LINES) + .2
    R["touch"] = R["joy"] + 4.4
    R["back"] = R["touch"] + 7.2                                 # in again
    t = R["back"]
    at(t, bx, by, rot=-450)
    at(t + .12, bx, by, 1.12, 1.08, rot=-450)                    # a jolt goes through him
    at(t + .4, bx, by, rot=-450)
    at(t + .9, bx, by, rot=-450)
    dead.append((hit, t + .7))
    at(t + 1.5, bx - 6, GY - 6, rot=-405, ease=IO)               # he sits up, gets to his feet
    at(t + 2.1, bx - 10, GY, 1.08, .9, rot=-360)
    at(t + 2.4, bx - 10, GY, rot=-360)
    R["alive"] = (t + 2.5, t + 4.7)
    t += 2.6
    at(t, bx - 10, GY, rot=-360)
    at(t + .01, bx - 10, GY)
    for _ in range(2):
        t = hop(t + .1, (bx - 10, GY), (bx - 10, GY), h=26)
    t = hop(t + .2, (bx - 10, GY), (158, GY), h=18)
    at(t + .9, 158, GY, rot=7, ease=IO)                          # a long, careful look at the rake...
    at(t + 1.5, 158, GY)
    tx, ty = 264, SPOT[264][1]                                   # ...and then he'd rather go back up
    at(t + 1.7, 158, GY, 1.18, .76)
    at(t + 1.85, 158, GY, .88, 1.16, ease="cubic-bezier(.15,.7,.4,1)")
    at(t + 2.8, 224, -64, ease="cubic-bezier(.6,0,.8,.5)")
    at(t + 3.3, tx, ty, 1.18, .8)
    at(t + 3.55, tx, ty)
    R["end"] = t + 2.4
    return t + 3.55, tx


def _ghost_path(R) -> list:
    """(time, x, y, rotation, opacity) of his hollow self: feet position, like Buzz."""
    out, bx, by = R["out"], *BODY
    k = [(out, bx, by, -90, 0), (out + .6, bx, by, -90, .9), (out + 1.2, bx, by - 5, -88, .9)]

    def glide(t0, t1, a, b, lift=0, r0=0, r1=0, n=12, op=.9):
        for j in range(1, n + 1):
            v = j / n
            u = v * v * (3 - 2 * v)
            k.append((t0 + (t1 - t0) * v, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - lift * math.sin(math.pi * u),
                      r0 + (r1 - r0) * u, op))

    def float_(t0, secs, p, amp=4):
        n = max(2, round(secs / .55))
        for j in range(1, n + 1):
            k.append((t0 + secs * j / n, p[0], p[1] + (amp * math.sin(math.pi * j) if j == n else (amp if j % 2 else -amp)), 0, .9))

    def walk(t0, t1, a, b, steps, h=9):
        for j in range(steps):
            p0, p1 = (tuple(a[i] + (b[i] - a[i]) * (j + m) / steps for i in (0, 1)) for m in (0, 1))
            d = (t1 - t0) / steps
            k.append((t0 + d * (j + .5), (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - h, 6 if j % 2 else -6, .9))
            k.append((t0 + d * (j + 1), *p1, 0, .9))
    over = (bx + 6, GY - 62)
    glide(out + 1.2, out + 3.4, (bx, by - 5), over, 0, -88, 0)             # drifts up out of himself, upright
    float_(out + 3.4, 3.0, over)                                           # "is that me?"
    glide(out + 6.4, out + 7.0, over, (bx - 14, GY - 14), 0, 0, -40, 6)     # tries to dive back in: no chance
    glide(out + 7.0, out + 8.2, (bx - 14, GY - 14), over, 14, -40, 0, 8)
    r = R["roam"]                                                         # a walk around the world
    glide(r, r + 2.0, over, (40, 4), 10)
    walk(r + 2.0, r + 4.6, (40, 4), (430, 10), 8)
    glide(r + 4.6, r + 6.8, (430, 10), (904, -156), 30)                     # up onto "Your page"
    float_(r + 6.8, .8, (904, -156), 3)
    glide(r + 7.6, r + 9.2, (904, -156), (1054, 291), 20)                   # down to the Audience card
    walk(r + 9.2, r + 10.2, (1030, 291), (1092, 291), 3)
    glide(r + 10.2, r + 11.6, (1092, 291), (754, 200), 60)                  # over to Promise
    glide(r + 11.6, R["angel"] + .4, (754, 200), (TALK_X, GY), 40)            # and home again
    j = R["joy"]
    k.append((j, TALK_X, GY, 0, .9))
    t = j                                                                 # jumps for joy
    for a, b, h, spin in ((TALK_X, 168, 40, 0), (168, 222, 48, 0), (222, 180, 44, 360), (180, 270, 40, 0)):
        for m in range(1, 9):
            v = m / 8
            k.append((t + .82 * v, a + (b - a) * v, GY - h * 4 * v * (1 - v), spin * v, .9))
        if spin:
            k.append((t + .83, b, GY, 0, .9))
        t += .9
    T = R["touch"]
    k += [(T, 270, GY, 0, .9), (T + .7, 270, GY, 0, 1), (T + 1.0, 262, GY - 2, -8, 1)]
    glide(T + 1.0, R["back"] - .7, (262, GY - 2), (bx, by - 10), 58, -8, -90, 18, .95)     # slowly, slowly backwards
    k += [(R["back"], bx, by, -90, .8), (R["back"] + .25, bx, by, -90, 0)]
    return k


def _rake_css(R: dict, pc) -> str:
    if not R:
        return ""

    def kf(name, frames):
        frames = sorted(frames, key=lambda f: f[0])
        return (f"@keyframes {name}{{0%{{{frames[0][1]}}}" + "".join(f"{pc(t)}{{{d}}}" for t, d in frames)
                + f"100%{{{frames[-1][1]}}}}}")

    def onoff(name, a, b, fin=.25, fout=.25, off="", on=""):
        return kf(name, [(a - .01, f"opacity:0;{off}"), (a + fin, f"opacity:1;{on}"), (b, f"opacity:1;{on}"), (b + fout, f"opacity:0;{off}")])
    anim = lambda name: f"animation:{name} {HOP_T}s linear infinite"  # noqa: E731
    g0, step, hit, down, out, back, end = (R[n] for n in ("ground", "step", "hit", "down", "out", "back", "end"))
    css = ["div.hero.hero{z-index:9500}.hero .hbw{position:relative;z-index:9035}"
           ".hero .rk{position:absolute;pointer-events:none;opacity:0}.hero .rk img{display:block;width:100%;height:100%;image-rendering:pixelated}"]

    # the ground rolls out from the left, and rolls up again at the end; it shakes when he lands
    css.append(kf("rkg", [(g0, "opacity:1;clip-path:inset(-20px 100% -20px 0);transform:none"),
                          (g0 + 1.3, "opacity:1;clip-path:inset(-20px 0% -20px 0);transform:none"),
                          (hit + .79, "opacity:1;transform:none"), (hit + .85, "opacity:1;transform:translateY(4px)"),
                          (hit + .95, "opacity:1;transform:translateY(-2px)"), (hit + 1.05, "opacity:1;transform:none"),
                          (end, "opacity:1;clip-path:inset(-20px 0% -20px 0);transform:none"),
                          (end + 1.2, "opacity:1;clip-path:inset(-20px 100% -20px 0);transform:none")]))
    css.append(f".hero .rkg{{left:{GX0}px;top:{GY - 9}px;width:{GX1 - GX0}px;height:27px;z-index:9032;{anim('rkg')}}}")

    # the rake: lying there, then up it comes (the standing picture takes over halfway), and it topples back down
    lie = lambda d, o=1: f"opacity:{o};transform:rotate({d}deg)"  # noqa: E731
    fall = hit + .75
    css.append(kf("rkl", [(g0 + 1.2, "opacity:0;transform:translateY(-190px) rotate(-14deg);animation-timing-function:cubic-bezier(.6,0,.9,.5)"),
                          (g0 + 1.3, "opacity:1;transform:translateY(-190px) rotate(-14deg);animation-timing-function:cubic-bezier(.6,0,.9,.5)"),
                          (g0 + 1.75, "opacity:1;transform:translateY(0) rotate(0deg)"),
                          (g0 + 1.87, "opacity:1;transform:translateY(0) rotate(-6deg)"), (g0 + 2.0, lie(0)),
                          (step, lie(0)), (step + .1, lie(-3)), (step + .42, lie(-5)), (hit - .07, lie(-50)), (hit - .06, lie(-50, 0)),
                          (fall + .32, lie(-40, 0)), (fall + .33, lie(-40)), (fall + .5, lie(0)), (fall + .6, lie(-5)), (fall + .7, lie(0)),
                          (end, lie(0)), (end + .25, lie(0)), (end + .5, lie(0, 0))]))
    css.append(kf("rku", [(hit - .08, lie(40, 0)), (hit - .07, lie(38)), (hit, lie(-17)), (hit + .12, lie(-9)), (hit + .28, lie(-3)),
                          (hit + .45, lie(3)), (fall, f"{lie(4)};animation-timing-function:ease-in"), (fall + .32, lie(50)), (fall + .33, lie(50, 0))]))
    css.append(f".hero .rkl{{left:{RAKE_X - 20}px;top:{GY - 21}px;width:126px;height:21px;z-index:9034;transform-origin:20px 100%;{anim('rkl')}}}"
               f".hero .rku{{left:{RAKE_X - 22}px;top:{GY - 96}px;width:45px;height:96px;z-index:9036;transform-origin:50% 100%;{anim('rku')}}}")

    # BONK: a burst where the wood meets the helmet
    css.append(kf("rkb", [(hit - .01, "opacity:0;transform:translate(-50%,-50%) scale(.2) rotate(-16deg)"),
                          (hit + .08, "opacity:1;transform:translate(-50%,-50%) scale(1.25) rotate(-8deg)"),
                          (hit + .2, "opacity:1;transform:translate(-50%,-50%) scale(1) rotate(-8deg)"),
                          (hit + 1.1, "opacity:1;transform:translate(-50%,-50%) scale(1.04) rotate(-6deg)"),
                          (hit + 1.4, "opacity:0;transform:translate(-50%,-50%) scale(1.2) rotate(-6deg)")]))
    burst = ",".join(f"{50 + (50 if i % 2 else 36) * math.cos(i * math.pi / 12):.0f}% {50 + (50 if i % 2 else 34) * math.sin(i * math.pi / 12):.0f}%"
                     for i in range(24))
    css.append(f".hero .rkb{{left:{RAKE_X + 34}px;top:{GY - 104}px;width:132px;height:84px;z-index:9040;{anim('rkb')}}}"
               f".hero .rkb::before,.hero .rkb::after{{content:'';position:absolute;inset:0;background:#16203B;clip-path:polygon({burst})}}"
               ".hero .rkb::after{inset:6px;background:#F6C945}"
               ".hero .rkb b{position:absolute;inset:0;z-index:1;display:flex;align-items:center;justify-content:center;"
               "font:700 23px/1 var(--pixel);letter-spacing:.02em;color:#16203B}")
    # whistling on his way there
    for n, (dt, x) in enumerate(((.5, 100), (1.6, 142), (2.7, 186))):
        a = R["tune"][0] + dt
        css.append(kf(f"rkn{n}", [(a, "opacity:0;transform:translate(0,0) rotate(-10deg)"), (a + .25, "opacity:1;transform:translate(3px,-8px) rotate(8deg)"),
                                  (a + 1.5, "opacity:0;transform:translate(14px,-42px) rotate(-8deg)")]))
        css.append(f".hero .rkn{n}{{left:{x}px;top:{GY - 72}px;font:700 19px/1 system-ui,sans-serif;letter-spacing:0;color:#227E65;z-index:9036;{anim(f'rkn{n}')}}}")

    # the other side: the page goes quiet and blue while he is out of his body
    css.append(kf("rkd", [(out - .4, "opacity:0"), (out + 2.2, "opacity:1"), (back, "opacity:1"), (back + 2.0, "opacity:0")]))
    css.append(f".hero .rkd{{position:fixed;inset:-40px;z-index:9030;background:radial-gradient(ellipse at 34% 70%,rgba(24,52,84,.74),rgba(10,16,38,.84) 70%);{anim('rkd')}}}")

    # his hollow self, with two fainter copies trailing behind him
    path = _ghost_path(R)
    for n, (lag, fade) in enumerate(((0, 1), (.13, .34), (.26, .17))):
        css.append(kf(f"rkh{n}", [(t + lag, f"opacity:{o * fade:.2f};transform:translate({x - BW / 2:.1f}px,{y - BW + 6:.1f}px) rotate({r:.1f}deg)")
                                  for t, x, y, r, o in path]))
        css.append(f".hero .rkh{n}{{left:0;top:0;width:{BW}px;height:{BW}px;transform-origin:50% 91.7%;z-index:{9039 - n};{anim(f'rkh{n}')}}}")
    css.append(".hero .rkh0::before{content:'';position:absolute;left:-24px;top:-10px;width:120px;height:120px;border-radius:50%;"
               "background:radial-gradient(circle,rgba(127,233,198,.42),rgba(127,233,198,.12) 45%,transparent 70%)}.hero .rkh0 img{position:relative}")

    # the angel comes down in a beam of light, bobs while they talk, leans in for the touch, and leaves again
    an, tch = R["angel"], R["touch"]
    A = lambda dx, dy, o=1: f"opacity:{o};transform:translate({dx}px,{dy}px)"  # noqa: E731
    bob, t = [], an + 2.6
    while t < tch - 1.2:
        bob.append((t, f"{A(0, -4 if len(bob) % 2 else 3)};animation-timing-function:{IO}"))
        t += 1.1
    gone = back + 1.0
    css.append(kf("rka", [(an, f"{A(0, -330, 0)};animation-timing-function:cubic-bezier(.2,.6,.3,1)"), (an + .5, f"{A(0, -280)};animation-timing-function:cubic-bezier(.2,.6,.3,1)")]
                  + bob + [(tch - .5, f"{A(0, 0)};animation-timing-function:{IO}"), (tch, A(-4, 0)), (tch + 1.2, f"{A(-4, 0)};animation-timing-function:{IO}"),
                           (tch + 2.2, A(0, -3)), (gone - 1, A(0, 2)), (gone, f"{A(0, -2)};animation-timing-function:cubic-bezier(.6,0,.9,.6)"),
                           (gone + 2, A(0, -330, 0))]))
    css.append(f".hero .rka{{left:{ANGEL_X - 39}px;top:{GY - 81}px;width:78px;height:69px;z-index:9037;{anim('rka')}}}"
               ".hero .rka::before{content:'';position:absolute;left:-46px;top:-50px;width:170px;height:170px;border-radius:50%;"
               "background:radial-gradient(circle,rgba(255,238,170,.5),rgba(255,238,170,.14) 45%,transparent 70%)}"
               ".hero .rka>img{position:relative}")
    css.append(kf("rkr", [(tch - .6, "opacity:0;transform:scaleX(.2)"), (tch - .5, f"opacity:1;transform:scaleX(.2);animation-timing-function:{IO}"),
                          (tch, "opacity:1;transform:scaleX(1)"), (tch + 1.1, f"opacity:1;transform:scaleX(1);animation-timing-function:{IO}"),
                          (tch + 1.6, "opacity:1;transform:scaleX(.2)"), (tch + 1.65, "opacity:0;transform:scaleX(.2)")]))
    css.append(f".hero .rkr{{left:-10px;top:34px;width:33px;height:12px;transform-origin:100% 50%;z-index:2;{anim('rkr')}}}")
    css.append(onoff("rkbeam", an - .6, gone + .6, 1.4, 1.4, "transform:scaleX(.3)", "transform:scaleX(1)"))
    css.append(f".hero .rkbeam{{left:{ANGEL_X - 95}px;top:-420px;width:190px;height:{GY + 420}px;z-index:9031;clip-path:polygon(34% 0,66% 0,100% 100%,0 100%);"
               f"background:linear-gradient(180deg,rgba(255,240,180,.05),rgba(255,240,180,.34));{anim('rkbeam')}}}")
    # the touch: rings of light from his forehead; and a flash when he is back in his body
    for n, (a, x, y) in enumerate(((tch + .05, 270, GY - 34), (tch + .45, 270, GY - 34), (back, BODY[0] - 22, BODY[1]))):
        css.append(kf(f"rkp{n}", [(a - .01, "opacity:0;transform:scale(.1)"), (a + .1, "opacity:1;transform:scale(.25)"), (a + 1.5, "opacity:0;transform:scale(1.5)")]))
        css.append(f".hero .rkp{n}{{left:{x - 60}px;top:{y - 60}px;width:120px;height:120px;border-radius:50%;z-index:9040;"
                   f"box-shadow:0 0 0 3px #FFF4C8,0 0 26px 6px rgba(255,238,170,.8),inset 0 0 26px 6px rgba(127,233,198,.7);{anim(f'rkp{n}')}}}")

    # what they say
    css.append(".hero .rks{z-index:9042;padding:9px 14px 10px;white-space:nowrap;font:600 16px/1.3 'Plus Jakarta Sans',system-ui,sans-serif;"
               "letter-spacing:-.005em;color:#16203B;transform-origin:20% 100%}"
               f".hero .rks::before,.hero .rks::after{{content:'';position:absolute;inset:0;z-index:-1;background:#fff;clip-path:{PIX_CORNERS}}}"
               ".hero .rks::before{inset:-3px;z-index:-2;background:#16203B}"
               ".hero .rks i{position:absolute;left:22px;bottom:-9px;width:12px;height:9px;background:#16203B}"
               ".hero .rks i::after{content:'';position:absolute;left:3px;top:-3px;width:6px;height:9px;background:#fff}")
    side = lambda x: f"left:{x}px" if x >= 0 else f"right:calc(100% - {-x}px);transform-origin:80% 100%"  # noqa: E731
    for n, (a, b, x, y, _) in enumerate(_lines(R)):
        if x < 0:                                                 # his own bubbles open to the left, clear of the angel
            css.append(f".hero .rks{n} i{{left:auto;right:30px}}")
        css.append(onoff(f"rks{n}", a, b - .25, .2, .2, "transform:scale(.6) translateY(6px)", "transform:none"))
        css.append(f".hero .rks{n}{{{side(x)};bottom:calc(100% - {y}px);{anim(f'rks{n}')}}}")
    return "".join(css)


def _lines(R) -> list:
    """(from, to, left, bottom, words) of every speech bubble; a minus means its right edge."""
    say = [(*R["what"], BODY[0] - 14, GY - 124, "Wait... is that me?")]
    for n, (who, words) in enumerate(LINES):
        a = R["talk"] + SAY * n
        say.append((a, a + SAY, ANGEL_X - 30 if who == "a" else -(TALK_X + 36), GY - 100 if who == "a" else GY - 62, words))
    return say + [(*R["alive"], BODY[0] - 40, GY - 78, "I'm back!")]


def _ground_uri() -> str:
    """A slab of ground in Buzz's pixels: mint turf on a white slab with a navy edge, floating like his launch steps."""
    w = (GX1 - GX0) // 3
    c = {}
    for x in range(w):
        edge = x in (0, w - 1)
        c[x, 3] = "#16203B" if edge else "#68DCAF"
        c[x, 4] = "#16203B" if edge else ("#3FB98B" if x % 5 in (1, 2) else "#68DCAF")
        c[x, 5] = "#16203B" if edge else "#FFFFFF"
        c[x, 6] = "#16203B" if edge else "#E4E0D8"
        if not edge:
            c[x, 7] = "#16203B"
            if x % 4 == 2:
                c[x, 8] = "#68DCAF"
        if x % 11 in (3, 5) and not edge:                         # tufts of grass
            c[x, 2] = "#3FB98B"
        if x % 11 == 4 and not edge:
            c[x, 1] = c[x, 2] = "#68DCAF"
    rects = "".join(f"<rect x='{x}' y='{y}' width='1.02' height='1.02' fill='{f}'/>" for (x, y), f in c.items())
    return svg_uri(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} 9' preserveAspectRatio='none' shape-rendering='crispEdges'>{rects}</svg>")


def rake_html() -> str:
    if "rake" not in EPISODE:
        return ""
    from buzz.drawings import sprite_uri
    none = dict(what=(0, 0), talk=0, alive=(0, 0))
    return ('<i class="rk rkd"></i><i class="rk rkbeam"></i>'
            f'<i class="rk rkg"><img src="{_ground_uri()}" alt=""></i>'
            f'<i class="rk rkl"><img src="{tight_uri("rakedown")}" alt=""></i><i class="rk rku"><img src="{tight_uri("rakeup")}" alt=""></i>'
            + "".join(f'<i class="rk rkn{n}">{c}</i>' for n, c in enumerate("♪♫♪")) +
            '<i class="rk rkb"><b>BONK!</b></i>'
            + "".join(f'<i class="rk rkh{n}"><img src="{sprite_uri("ghost20")}" alt=""></i>' for n in (2, 1, 0)) +
            f'<span class="rk rka"><img src="{tight_uri("angel")}" alt=""><i class="rk rkr"><img src="{tight_uri("angelarm")}" alt=""></i></span>'
            + "".join(f'<i class="rk rkp{n}"></i>' for n in range(3))
            + "".join(f'<span class="rk rks rks{n}">{words}<i></i></span>' for n, (*_, words) in enumerate(_lines(none))))
