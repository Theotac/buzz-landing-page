"""BUZZ'S SHOW on the overview.

He says hello, hops along the heading, flies his rocket, climbs down to the moon, and falls into the black hole.
The later scenes have their own files: show_mirror.py and show_battle.py.
"""

from buzz.drawings import sprite_uri, star_tile, svg_uri
from buzz.show_battle import _duel_css
from buzz.show_mirror import _fall_css
from buzz.stage import (
    ABDUCT_T, BH, BW, CARD_T, DEP, DUEL_T, FLY_T, FS, HOP_T, HORN_Y, HOV_X, HOV_Y, IMP, INTRO_T, LAD_X, LAD_Y0,
    LAD_Y1, LP, M1, MOON_L, MOON_S, MW, PAD, PULL_DY, PULL_T, PY, RK_S, RK_X, RK_Y, SEAT, SLOW, SPOT, STAND_Y,
    STEPS_XY, STEP_W, TIP)
from looks.sizes import MAP_H, MINT, PIX_CORNERS, STAR_L, STAR_R
from settings import EPISODE

def _hero_css() -> str:
    import math
    import random
    pc = lambda t: f"{min(max(t, 0) / HOP_T * 100, 99.99):.3f}%"  # noqa: E731
    up, down = "cubic-bezier(.2,.7,.4,1)", "cubic-bezier(.6,0,.8,.4)"
    k, lands, waves, scopes = [], [], [], []
    sp = lambda x: (x, SPOT[x][1])  # noqa: E731

    def at(t, x, y, sx=1, sy=1, op=1, ease=None, rot=0):
        X, Y = x - BW / 2, y - BW + 6
        e = f"animation-timing-function:{ease};" if ease else ""
        k.append(f"{pc(t)}{{transform:translate({X:.0f}px,{Y:.0f}px) rotate({rot}deg) scale({sx},{sy});opacity:{op};{e}}}")

    scopes_ev = []

    def telescope(t, x):
        """Whip the telescope out of the backpack, set it down, lean in to look (a shooting star goes by),
        then flip it back in. About 4.2s."""
        y = SPOT[x][1]
        at(t, x, y)
        at(t + .25, x, y, 1.1, .88)              # a little crouch as he reaches back
        at(t + .55, x, y, .96, 1.05)
        at(t + 1.3, x, y)
        at(t + 1.9, x, y, rot=10)                 # lean in to the eyepiece
        at(t + 6.4, x, y, rot=10)
        at(t + 6.8, x, y, rot=-3)
        at(t + 7.05, x, y, 1.1, .88)
        at(t + 7.5, x, y)
        scopes_ev.append((t, x))
        return t + 7.9

    def hop(t, a, b, h=24, s=1.0):
        """Crouch, take off, arc over, land with a squash. Takes 0.78s; returns the landing time."""
        (xa, ya), (xb, yb) = a, b
        q = SLOW
        at(t, xa, ya, s, s)
        at(t + .1 * q, xa, ya, 1.12 * s, .84 * s)
        at(t + .18 * q, xa, ya, .92 * s, 1.1 * s, ease=up)
        at(t + .4 * q, (xa + xb) / 2, min(ya, yb) - h, s, s, ease=down)
        at(t + .6 * q, xb, yb, 1.16 * s, .82 * s)
        at(t + .78 * q, xb, yb, s, s)
        if b[0] in SPOT:
            lands.append((b[0], t + .6 * q))
        return t + .78 * SLOW

    def drop(t, x):
        X = x - BW / 2
        k.append(f"{pc(t)}{{transform:translate({X:.0f}px,-240px) rotate(0deg) scale(1,1);opacity:0;animation-timing-function:{down}}}")
        at(t + .05, x, -180, ease=down)
        at(t + .55, *sp(x), 1.18, .8)
        at(t + .78, *sp(x))
        lands.append((x, t + .55))
        return t + .78

    hangs, sits, lad_ev, rope_ev, fish_ev, moon_land, backs, backl, backr, sil_ev, lies = [], [], [], [], [], [], [], [], [], [], []

    def ladder_trip(t):
        """From the 't' down a long ladder, then down a string onto a little pixel moon, where he sits and fishes
        for stars for a while, like the kid on the DreamWorks moon. Then all the way back up. About 30s."""
        t_l = t
        x0, y0 = SPOT[443][0] and 443, SPOT[443][1]
        at(t, x0, y0); t += 1.4                                 # the ladder unrolls downwards
        t = hop(t, (x0, y0), (LAD_X, LAD_Y0), h=14)              # step across onto it
        n = 12
        for i in range(1, n + 1):                               # down, rung by rung, at a cruise
            ya, yb = LAD_Y0 + (LAD_Y1 - LAD_Y0) * (i - 1) / n, LAD_Y0 + (LAD_Y1 - LAD_Y0) * i / n
            at(t + .15, LAD_X, (ya + yb) / 2 - 3)
            at(t + .3, LAD_X, yb)
            t += .3
        at(t + .3, LAD_X, LAD_Y1)
        t_r = t                                                  # the moon swings down on its string
        t += 1.3
        # he grabs the string under the ladder and slides down it, hands over his head, back to us
        sy_top, sy_low = LAD_Y1 + 14, HORN_Y - 22
        backs.append((t, t + 1.4))
        at(t + .2, LAD_X, sy_top)
        at(t + 1.3, LAD_X, sy_low, ease="cubic-bezier(.45,0,.75,.6)")
        t += 1.4
        sx, sy = SEAT
        tx_, ty_ = TIP
        S_ = .56
        # he lets go of the string and drops onto the moon...
        at(t, LAD_X, sy_low, .95, 1.05, ease=down)
        at(t + .55, sx - 6, sy, .66 * S_ / .56, .44, ease="ease-out")
        moon_land.append(t + .55)
        at(t + .7, sx - 6, sy - 3, S_, S_)
        # ...wobbles, loses his balance towards the horn...
        at(t + .9, sx, sy, S_, S_, rot=16)
        at(t + 1.1, sx + 4, sy, S_, S_, rot=-18)
        at(t + 1.32, sx + 10, sy - 2, S_, S_, rot=26)
        # ...slips off the tip and catches it with both hands, back to us
        hy = ty_ + 33                                            # hanging: hands on the edge, feet below
        at(t + 1.55, tx_ + 2, hy + 6, S_, S_, rot=8, ease=down)
        t_hang = t + 1.55
        at(t + 1.75, tx_ + 2, hy, S_, S_, rot=-5)
        at(t + 2.0, tx_ + 2, hy + 2, S_, S_, rot=3)
        at(t + 2.3, tx_ + 2, hy, S_, S_)
        t += 2.3
        backs.append((t_hang, t + .5)); t += .5                   # hangs there a moment...
        backl.append((t, t + .6)); at(t + .6, tx_ + 2, hy, S_, S_); t += .6    # ...looks left...
        backr.append((t, t + .6)); at(t + .6, tx_ + 2, hy, S_, S_); t += .6    # ...and right...
        backs.append((t, t + 1.0))
        at(t + .6, tx_ + 2, hy - 18, S_, S_, ease="cubic-bezier(.5,0,.4,1)")   # ...pulls himself up...
        at(t + 1.0, tx_ - 4, ty_ - 1, S_, S_)
        t += 1.0
        at(t + .45, sx, sy, S_, S_, ease=up)                       # ...and shuffles back into the curve
        t += .5
        t_sit = t
        sil_ev.append((t_sit, None))
        px_ = 3 * S_                                             # one sprite pixel, on screen
        ax, ay = sx + 7 * px_, sy + 5 * px_                       # so his seat, not his feet, is on the moon
        at(t + .01, ax, ay, S_, S_)
        for k_ in range(2):                                      # sits in profile, fishing, a slow sway
            at(t + .9, ax, ay, S_, S_, rot=2, ease="ease-in-out")
            at(t + 1.8, ax, ay, S_, S_, rot=-1.5, ease="ease-in-out")
            t += 1.8
        fish_ev.append((t_sit + .8, t - .3))
        sits.append((t_sit, t))
        lies.append((t, t + 3.2))                               # then lies back in the curve, one knee up
        lx, ly = sx + 3 * px_, sy + 7 * px_
        at(t + .01, lx, ly, S_, S_, rot=-8)
        at(t + 3.2, lx, ly, S_, S_, rot=-8)
        t += 3.2
        sits.append((t, t + .5))
        at(t + .5, ax, ay, S_, S_)
        t += .5
        sil_ev[-1] = (t_sit, t + .1)
        # a jump back up onto the string, then hand over hand up to the ladder
        at(t + .15, sx, sy, .62, .5)
        at(t + .3, sx, sy, .52, .66, ease=up)
        at(t + .85, LAD_X, sy_low, 1, 1)
        t += .9
        backs.append((t, t + 1.5))
        for k_ in range(1, 7):
            at(t + .25 * k_, LAD_X, sy_low + (LAD_Y1 - sy_low) * k_ / 6 + (2 if k_ % 2 else 0))
        t += 1.5
        rope_ev.append((t_r, t + .3))
        for i in range(n - 1, -1, -1):                           # and up the ladder
            ya, yb = LAD_Y0 + (LAD_Y1 - LAD_Y0) * (i + 1) / n, LAD_Y0 + (LAD_Y1 - LAD_Y0) * i / n
            at(t + .16, LAD_X, (ya + yb) / 2 - 4)
            at(t + .32, LAD_X, yb)
            t += .32
        t = hop(t + .2, (LAD_X, LAD_Y0), (x0, y0), h=14)
        lad_ev.append((t_l, t))
        return t + .6

    FALL = {}
    bst, bgn = [], []

    def fall_trip(t):
        """He jumps on the 'r' of 'your', slips off its edge and tumbles down while the page goes dark. A black
        hole opens on the left, stops his fall and pulls him in, quicker and quicker, until a mirror appears in
        front of it and throws him back onto a long platform. He turns his back to us to look at it: his
        reflection is a black-and-red Buzz, who grins and grows and grows. He shoots the mirror, then slowly
        turns back to us, the dark lifts and he leaps back up onto the heading. About 50s, all of it slow."""
        x, y = 327, SPOT[327][1]
        t = hop(t + .2, sp(x), sp(x), h=26)
        t = hop(t + .4, sp(x), sp(x), h=34)
        t = hop(t + .4, sp(x), (x + 15, y), h=30)                   # the third one lands on the very edge...
        io = "ease-in-out"
        at(t + .4, x + 15, y, rot=12, ease=io)                       # ...he wobbles...
        at(t + .85, x + 16, y, rot=-10, ease=io)
        at(t + 1.3, x + 18, y, rot=22, ease=io)
        at(t + 1.6, x + 22, y + 4, rot=40, ease=down)                # ...and slips off
        t += 1.6
        FALL["dark"] = t
        at(t + 1.0, x + 34, 130, rot=170, ease="linear")             # tumbling down, through "landing page"...
        at(t + 2.2, x + 42, 222, rot=310, ease="cubic-bezier(.1,.6,.3,1)")
        FALL["bh"] = t + 1.5                                         # the black hole opens while he falls
        fx, fy = x + 46, 268
        at(t + 3.6, fx, fy, rot=380, ease=io)                        # ...slower and slower, until it holds him
        t += 3.6
        at(t + .6, fx + 3, fy - 5, rot=392, ease=io)                # floating, slowly turning towards it
        at(t + 1.2, fx, fy, rot=400)
        t += 1.2
        if EPISODE == "blackhole":                                  # swallowed whole, then back after a while
            dur = 4.0
            for j in range(1, 29):
                v = j / 28
                u = v ** 2.6
                at(t + dur * v, fx + (BH[0] - fx) * u, fy + (BH[1] - fy) * u - 40 * math.sin(math.pi * u),
                   1 - .92 * u, 1 - .92 * u, op=1 if v < .93 else 0, rot=400 + 1100 * u ** 1.4)
            t += dur
            FALL.update(short=True, hit=t + .1, collapse=t + 1.8)     # it gulps him down... then implodes
            FALL["light"] = FALL["collapse"] + 1.0                     # the dark lifts; the page is empty
            t = FALL["light"] + 6.0                                    # ...for a while
            at(t, BH[0], BH[1], .08, .08, op=0)
            tx_ = 264
            t = drop(t, tx_)                                           # and he drops back in from the sky
            return t, tx_
        mx, my = M1[0] + MW / 2 + 22, M1[1] - 78                    # the mirror's face, where he will hit it
        dur, rot0 = 4.0, 400                                        # pulled in, quicker and quicker, spinning
        for j in range(1, 29):
            v = j / 28
            u = v ** 2.6
            at(t + dur * v, fx + (mx - fx) * u, fy + (my - fy) * u - 34 * math.sin(math.pi * u),
               1 + .3 * u, 1 - .18 * u, rot=rot0 + 760 * u ** 1.4)
        FALL["mirror"] = t + dur - 1.4                               # the mirror appears just before he gets there
        t += dur
        FALL["hit"] = t
        rhit = rot0 + 760
        at(t + .14, mx + 6, my, .62, 1.22, rot=rhit + 6)             # flat against the glass...
        at(t + .3, mx + 10, my, 1, 1, rot=rhit, ease=up)
        at(t + 1.2, (mx + LP) / 2 + 30, my - 110, .9, .9, rot=rhit - 560, ease=down)   # ...flung back, spinning the other way
        at(t + 2.3, LP, PY, 1.14 * FS, .72 * FS)                    # ...and down onto the platform
        at(t + 2.65, LP, PY, FS, FS)
        FALL["plat"] = t + .6
        FALL["land"] = t + 2.3                                      # the floor cracks under him...
        FALL["collapse"] = t + 3.6                                  # ...and the black hole implodes, anime-style
        t += 2.65
        at(t + .8, LP, PY, FS, FS, rot=-9, ease=io)                  # dazed
        at(t + 1.6, LP, PY, FS, FS, rot=6, ease=io)
        at(t + 2.3, LP, PY, FS, FS)
        FALL["glide"] = (FALL["hit"] + .9, t + 1.2)                  # the mirror drifts down in front of him
        t += 2.3
        at(t + .45, LP, PY, .15 * FS, FS, ease="ease-in")            # turns his back to us, to face it
        bst.append((t + .45, None))
        at(t + .9, LP, PY, FS, FS, ease="ease-out")
        t += .9
        FALL["refl"] = t + .8                                        # in the glass: him, but black and red
        at(t + 3.0, LP, PY, FS, FS)
        FALL["grin"] = t + 3.4                                       # it grins...
        FALL["grow"] = (t + 4.0, t + 12.5)                           # ...and grows, and grows
        at(t + 7.0, LP - 3, PY, FS, FS, ease=io)                     # he takes a small step back
        at(t + 9.5, LP - 3, PY, FS, FS)
        for k_ in range(6):                                          # trembling a little
            at(t + 9.7 + .2 * k_, LP - 3 + (1 if k_ % 2 else -1), PY, FS, FS)
        at(t + 11.2, LP - 3, PY, FS, FS)
        t += 12.5
        bst[-1] = (bst[-1][0], t)                                    # draws the pistol
        bgn.append((t, None))
        at(t + 1.6, LP - 3, PY, FS, FS)
        FALL["shot"] = t + 1.8                                       # one shot
        at(t + 1.9, LP - 6, PY, FS, FS, rot=-5)                      # recoil
        at(t + 2.3, LP - 3, PY, FS, FS, ease=io)
        FALL["smash"] = FALL["shot"] + .9
        t = FALL["smash"] + 2.6
        bgn[-1] = (bgn[-1][0], t)
        FALL["gun"] = [bgn[-1]]
        bst.append((t, None))
        at(t + 1.4, LP - 3, PY, FS, FS)
        t += 1.4
        at(t + 1.1, LP - 3, PY, .12 * FS, FS, ease="ease-in")        # and slowly turns back to us
        bst[-1] = (bst[-1][0], t + 1.1)
        at(t + 2.2, LP - 3, PY, FS, FS, ease="ease-out")
        t += 2.2
        if EPISODE == "mirror":                                      # the end: the dark lifts, back up he goes
            FALL["light"] = t + .4
            at(t + 3.4, LP - 3, PY, FS, FS)
            t += 3.4
            tx_ = 264
            ty_ = SPOT[tx_][1]
            at(t + .3, LP - 3, PY, 1.15 * FS, .8 * FS)
            at(t + .55, LP - 3, PY, .9 * FS, 1.15 * FS, ease=up)
            at(t + 1.7, (LP + tx_) / 2, -70, 1, 1, ease=down)
            at(t + 2.6, tx_, ty_, 1.16, .82)
            at(t + 2.85, tx_, ty_)
            lands.append((tx_, t + 2.6))
            FALL["plat_off"] = t + 1.2
            return t + 2.85, tx_
        FALL["devil"] = t + .6                                       # it's calm... then the twin climbs back out
        at(t + 2.2, LP - 3, PY, FS, FS)                              # of the broken mirror, in red smoke
        at(t + 2.5, LP - 1, PY, .92 * FS, 1.06 * FS)                 # Buzz flinches
        at(t + 3.0, LP - 3, PY, FS, FS, ease=io)
        at(t + 4.2, LP - 3, PY, FS, FS)
        t += 4.2
        FALL["tall"] = t                                             # both of them grow longer and taller
        at(t + .7, LP - 3, PY, 1.04 * FS, 1.52 * FS, ease="cubic-bezier(.3,1.4,.5,1)")
        at(t + 1.1, LP - 3, PY, 1.04 * FS, 1.4 * FS)
        t += 2.4
        FALL["card"] = t                                             # the fight card, like a UFC main event
        t += CARD_T
        FALL["duel"] = t                                             # the duel itself
        at(t, LP - 3, PY, 1.04 * FS, 1.4 * FS)
        at(t + DUEL_T - 1.2, LP - 3, PY, 1.04 * FS, 1.4 * FS)
        at(t + DUEL_T - 1.1, LP - 3, PY, FS, FS)                     # (back to his own size, under the cover)
        t += DUEL_T
        FALL["light"] = t + .2                                       # back to normal life: the dark lifts
        at(t + 4.0, LP - 3, PY, FS, FS)
        t += 4.0
        tx_ = 264                                                    # one huge leap back up onto the heading
        ty_ = SPOT[tx_][1]
        at(t + .3, LP - 3, PY, 1.15 * FS, .8 * FS)
        at(t + .55, LP - 3, PY, .9 * FS, 1.15 * FS, ease=up)
        at(t + 1.7, (LP + tx_) / 2, -70, 1, 1, ease=down)
        at(t + 2.6, tx_, ty_, 1.16, .82)
        at(t + 2.85, tx_, ty_)
        lands.append((tx_, t + 2.6))
        FALL["plat_off"] = t + 1.2
        return t + 2.85, tx_

    def hold(t, x, secs):
        at(t, *sp(x))
        at(t + secs, *sp(x))
        return t + secs

    # ---- 1. the launch, once, in the first ~15 seconds
    t = drop(0, 417)
    for a_, b_ in [(417, 357), (357, 443), (443, 392)]:
        t = hop(t + .15, sp(a_), sp(b_), h=26)
    t = telescope(t, 392)
    t = hop(t, sp(392), sp(417), h=26)
    waves.append((t + .15, t + 2.0)); t = hold(t, 417, 2.2)
    t_build = t                            # now the stairs build themselves, block by block
    t = hold(t, 417, 1.9)
    pts = [sp(417)] + [(x + STEP_W / 2 + DEP[0] / 2, y + DEP[1] / 2) for x, y in STEPS_XY] + [(PAD[0] + 14, PAD[2] - 3)]
    for i in range(1, len(pts)):
        t = hop(t - .28, pts[i - 1], pts[i], h=14)
    px, py = pts[-1]
    at(t + .2, px, py)
    at(t + .55, px, py, .6, .6)
    at(t + .65, px, py, .66, .5)
    at(t + .72, px, py, .55, .66, ease=up)
    hx, hy = RK_X, RK_Y - 30               # the hatch, halfway up the rocket
    at(t + .95, (px + hx) / 2, min(py, hy) - 34, .5, .5, ease=down)
    at(t + 1.15, hx, hy + 12, .22, .22, op=0)
    t_in = t + 1.15
    t_go, t_gone = t_in + .7, t_in + .7 + ABDUCT_T
    at(t_gone + 1.5, hx, hy + 12, .22, .22, op=0)

    # ---- 2. back on the heading, just hanging around: hops, pauses, the odd wave or look through the telescope
    rnd = random.Random(7)
    xs = sorted(SPOT)
    x = 264
    t = drop(t_gone + 10, x)                # the sky stays empty for a while after the launch
    trips = 0
    while t < HOP_T - 4:
        r = rnd.random()
        if not FALL and trips >= 1 and t + 100 < HOP_T - 3:
            if x != 327:
                t = hop(t + .2, sp(x), sp(327), h=26); x = 327
            t, x = fall_trip(t)
        elif ((trips == 0 and t > t_gone + 16) or (trips == 1 and r < .12 and t > t_gone + 55)) and t + 46 < HOP_T - 3:
            if x != 443:
                t = hop(t + .2, sp(x), sp(443), h=26); x = 443
            t = ladder_trip(t); trips += 1
        elif r < .45:
            i = xs.index(x)
            j = min(len(xs) - 1, max(0, i + rnd.choice([-2, -1, 1, 1, 2])))
            t = hop(t + rnd.uniform(.1, .5), sp(x), sp(xs[j]), h=rnd.choice([18, 24, 30]))
            x = xs[j]
        elif r < .62:
            t = hop(t + .1, sp(x), sp(x), h=rnd.choice([20, 28]))         # a jump on the spot
        elif r < .72:
            t = telescope(t, x)
        elif r < .8:
            waves.append((t + .15, t + 1.9)); t = hold(t, x, 2.1)
        else:
            t = hold(t, x, rnd.uniform(1.2, 2.8))                           # idle
    # off he goes, up and out, to come back for the next launch
    at(t + .3, *sp(x))
    at(t + .48, *sp(x), .92, 1.1, ease=up)
    at(t + 1.2, x, -200, op=0)
    buddy = "@keyframes hb{" + "".join(k) + "}"

    def show(name, spans):
        fr = ["0%{opacity:0}"]
        for a_, b_ in spans:
            fr.append(f"{pc(a_ - .01)}{{opacity:0}}{pc(a_)}{{opacity:1}}{pc(b_)}{{opacity:1}}{pc(b_ + .01)}{{opacity:0}}")
        fr.append("100%{opacity:0}")
        return f"@keyframes {name}{{" + "".join(fr) + "}"
    still, prev = [], 0
    for a_, b_ in sorted(waves + hangs + sits + backs + backl + backr + lies + bst + bgn):
        still.append((prev, a_ - .01))
        prev = b_ + .01
    still.append((prev, HOP_T))
    poses = (show("p0", still) + show("p1", waves) + show("p2", sits) + show("p3", backs) + show("p4", backl)
             + show("p5", backr) + show("p6", lies) + show("p7", bst) + show("p8", bgn))
    # on the moon he goes dark, a silhouette like the DreamWorks kid
    sil = ["0%{filter:none}"]
    for a_, b_ in sil_ev:
        sil += [f"{pc(a_)}{{filter:none}}", f"{pc(a_ + .9)}{{filter:brightness(.32) saturate(0)}}",
                f"{pc(b_ - .4)}{{filter:brightness(.32) saturate(0)}}", f"{pc(b_ + .2)}{{filter:none}}"]
    sil.append("100%{filter:none}")
    poses += "@keyframes sil{" + "".join(sil) + "}"

    # the telescope: out of his backpack in a spinning arc, lands on its tripod beside him, back in later
    ts_k = ["0%{opacity:0;transform:translate(0,0) rotate(0) scale(.3)}"]
    sh_k = ["0%{opacity:0}"]
    impacts = []
    for t0, x in scopes_ev:
        y = SPOT[x][1]
        bx, by = x - 10 - 24, y - 30 - 24        # his back (telescope box is 48px, centred)
        # set it down beside him, standing on top of a letter (never sunk into one): his right if there's a
        # letter there, otherwise his left
        def floor(cx):
            tops = [SPOT[k_][1] for k_ in SPOT if abs(k_ - cx) < 20]
            return min(tops) if tops else None
        cx = x + 40 if floor(x + 40) is not None else x - 40
        fy0 = floor(cx) if floor(cx) is not None else y
        fx, fy = cx - 24, fy0 - 46
        tr = lambda X, Y, r, s_: f"transform:translate({X:.0f}px,{Y:.0f}px) rotate({r}deg) scale({s_})"  # noqa: E731
        ts_k += [f"{pc(t0 + .3)}{{opacity:0;{tr(bx, by, 0, .3)}}}",
                 f"{pc(t0 + .38)}{{opacity:1;{tr(bx, by, 0, .4)};animation-timing-function:{up}}}",
                 f"{pc(t0 + .8)}{{opacity:1;{tr((bx + fx) / 2, fy - 50, 200, .9)};animation-timing-function:{down}}}",
                 f"{pc(t0 + 1.2)}{{opacity:1;{tr(fx, fy, 360, 1)}}}",
                 f"{pc(t0 + 1.32)}{{opacity:1;{tr(fx, fy + 2, 360, 1)}}}",
                 f"{pc(t0 + 1.45)}{{opacity:1;{tr(fx, fy, 360, 1)}}}",
                 f"{pc(t0 + 6.7)}{{opacity:1;{tr(fx, fy, 360, 1)};animation-timing-function:{up}}}",
                 f"{pc(t0 + 7.0)}{{opacity:1;{tr((bx + fx) / 2, fy - 40, 220, .7)};animation-timing-function:{down}}}",
                 f"{pc(t0 + 7.3)}{{opacity:0;{tr(bx, by, 0, .3)}}}"]
        # the shooting star: streaks across the sky where the telescope points, just after he leans in
        # the shooting star: drifts across the sky where the telescope points and slams into the star field
        ss_ = t0 + 2.4
        sx0, sy0 = x + 110, -185
        sx1, sy1 = IMP[0] - 110, IMP[1]                  # the streak's head (its right end) hits IMP
        import math as _m
        ang = _m.degrees(_m.atan2(sy1 - sy0, sx1 - sx0))
        def at_(u):
            return sx0 + (sx1 - sx0) * u, sy0 + (sy1 - sy0) * u
        a1, a2 = at_(.12), at_(.85)
        sh_k += [f"{pc(ss_ - .01)}{{opacity:0;transform:translate({sx0:.0f}px,{sy0:.0f}px) rotate({ang:.1f}deg) scaleX(.2)}}",
                 f"{pc(ss_ + .6)}{{opacity:1;transform:translate({a1[0]:.0f}px,{a1[1]:.0f}px) rotate({ang:.1f}deg) scaleX(1)}}",
                 f"{pc(ss_ + 2.9)}{{opacity:1;transform:translate({a2[0]:.0f}px,{a2[1]:.0f}px) rotate({ang:.1f}deg) scaleX(1)}}",
                 f"{pc(ss_ + 3.4)}{{opacity:1;transform:translate({sx1:.0f}px,{sy1:.0f}px) rotate({ang:.1f}deg) scaleX(.25)}}",
                 f"{pc(ss_ + 3.45)}{{opacity:0;transform:translate({sx1:.0f}px,{sy1:.0f}px) rotate({ang:.1f}deg) scaleX(.1)}}"]
        impacts.append(ss_ + 3.4)
    ts_k.append("100%{opacity:0;transform:translate(0,0) rotate(0) scale(.3)}")
    sh_k.append("100%{opacity:0}")
    # the impact: a slow pixel burst where the star hits, and ripples rolling out through the star field
    boom_k, flash_k = ["0%{opacity:0;transform:scale(.2)}"], ["0%{opacity:0;transform:scale(.3)}"]
    rings = {k: ["0%{opacity:0;transform:scale(.04)}"] for k in (1, 2, 3)}
    for ti in impacts:
        boom_k += [f"{pc(ti - .01)}{{opacity:0;transform:scale(.2) rotate(0)}}", f"{pc(ti + .15)}{{opacity:1;transform:scale(.55) rotate(4deg)}}",
                   f"{pc(ti + 1.0)}{{opacity:1;transform:scale(1.35) rotate(14deg);animation-timing-function:ease-in}}",
                   f"{pc(ti + 2.2)}{{opacity:0;transform:scale(1.9) rotate(22deg)}}"]
        flash_k += [f"{pc(ti - .01)}{{opacity:0;transform:scale(.3)}}", f"{pc(ti + .25)}{{opacity:1;transform:scale(1)}}",
                    f"{pc(ti + 1.6)}{{opacity:0;transform:scale(1.5)}}"]
        for k, d0 in ((1, .2), (2, 1.1), (3, 2.0)):
            a_ = ti + d0
            rings[k] += [f"{pc(a_ - .01)}{{opacity:0;transform:scale(.04)}}", f"{pc(a_ + .5)}{{opacity:1;transform:scale(.16)}}",
                         f"{pc(a_ + 5.5)}{{opacity:0;transform:scale(1)}}"]
    boom_k.append("100%{opacity:0;transform:scale(.2)}")
    flash_k.append("100%{opacity:0}")
    impact_css = ("@keyframes boom{" + "".join(boom_k) + "}@keyframes bflash{" + "".join(flash_k) + "}"
                  + "".join(f"@keyframes rip{k}{{" + "".join(v + ["100%{opacity:0;transform:scale(.04)}"]) + "}" for k, v in rings.items())
                  + f".hero .boom{{animation:boom {HOP_T}s linear infinite}}.hero .bflash{{animation:bflash {HOP_T}s ease-out infinite}}"
                  + "".join(f".hero .rip{k}{{animation:rip{k} {HOP_T}s cubic-bezier(.2,.6,.3,1) infinite}}" for k in (1, 2, 3)))
    scope_css = (impact_css + "@keyframes ts{" + "".join(ts_k) + "}@keyframes shoot{" + "".join(sh_k) + "}"
                 f".hero .ts{{position:absolute;left:0;top:0;width:48px;height:48px;z-index:7;pointer-events:none;"
                 f"image-rendering:pixelated;transform-origin:50% 50%;opacity:0;animation:ts {HOP_T}s linear infinite}}"
                 ".hero .ts img{width:100%;height:100%;image-rendering:pixelated;display:block}"
                 f".hero .shoot{{position:absolute;left:0;top:0;width:110px;height:3px;border-radius:3px;z-index:2;"
                 "pointer-events:none;opacity:0;transform-origin:100% 50%;"
                 "background:linear-gradient(to right,rgba(104,220,175,0),rgba(104,220,175,.7) 70%,#E9FFF7);"
                 "box-shadow:0 0 8px rgba(47,217,168,.9),0 0 18px rgba(47,217,168,.5);"
                 f"animation:shoot {HOP_T}s linear infinite}}"
                 ".hero .shoot::after{content:'';position:absolute;right:-3px;top:-3px;width:9px;height:9px;border-radius:50%;"
                 "background:#E9FFF7;box-shadow:0 0 10px #2FD9A8,0 0 20px rgba(47,217,168,.8)}")

    def spans(name, ev, on=.01, off=.01, extra=""):
        fr = ["0%{opacity:0" + extra + "}"]
        for a_, b_ in ev:
            fr.append(f"{pc(a_ - .01)}{{opacity:0}}{pc(a_ + on)}{{opacity:1}}{pc(b_)}{{opacity:1}}{pc(b_ + off)}{{opacity:0}}")
        fr.append("100%{opacity:0}")
        return f"@keyframes {name}{{" + "".join(fr) + "}"
    lad_k = ["0%{clip-path:inset(0 0 100% 0)}"]
    for a_, b_ in lad_ev:
        lad_k += [f"{pc(a_)}{{clip-path:inset(0 0 100% 0)}}", f"{pc(a_ + 1.4)}{{clip-path:inset(0 0 0 0)}}",
                  f"{pc(b_)}{{clip-path:inset(0 0 0 0)}}", f"{pc(b_ + .8)}{{clip-path:inset(0 0 100% 0)}}"]
    lad_k.append("100%{clip-path:inset(0 0 100% 0)}")
    rope_k = ["0%{clip-path:inset(0 0 100% 0)}"]
    for a_, b_ in rope_ev:
        rope_k += [f"{pc(a_)}{{clip-path:inset(0 0 100% 0)}}", f"{pc(a_ + 1.2)}{{clip-path:inset(0 0 0 0)}}",
                   f"{pc(b_)}{{clip-path:inset(0 0 0 0)}}", f"{pc(b_ + .6)}{{clip-path:inset(0 0 100% 0)}}"]
    for tl in moon_land:
        rope_k += [f"{pc(tl - .01)}{{transform:translateY(0)}}", f"{pc(tl + .12)}{{transform:translateY(6px)}}",
                   f"{pc(tl + .4)}{{transform:translateY(-2px)}}", f"{pc(tl + .6)}{{transform:translateY(0)}}"]
    rope_k.append("100%{clip-path:inset(0 0 100% 0)}")
    trip_css = ("@keyframes lad{" + "".join(lad_k) + "}@keyframes rope{" + "".join(rope_k) + "}"
                + spans("fish", fish_ev, on=.8, off=.4)
                + spans("zzz", [(a_ + 1.0, b_ - .4) for a_, b_ in lies], on=.6, off=.5)
                + f".hero .zzz{{animation:zzz {HOP_T}s linear infinite}}"
                + ".hero .zzz b{position:absolute;left:0;top:0;font-weight:800;color:#16203B;opacity:0;"
                  "animation:zfloat 3.6s ease-out infinite}"
                + ".hero .zzz b:nth-child(2){animation-delay:1.2s}.hero .zzz b:nth-child(3){animation-delay:2.4s}"
                + "@keyframes zfloat{0%{opacity:0;transform:translate(0,0) scale(.6) rotate(-8deg)}"
                  "15%{opacity:.9}70%{opacity:.75}100%{opacity:0;transform:translate(26px,-46px) scale(1.25) rotate(10deg)}}"
                + f".hero .lad{{animation:lad {HOP_T}s linear infinite}}.hero .rope{{animation:rope {HOP_T}s linear infinite}}"
                + f".hero .fish{{animation:fish {HOP_T}s linear infinite}}"
                + ".hero .fish .bob{animation:bob 2.4s ease-in-out infinite}"
                + "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}")

    letter = ""
    for xi, (ci, _) in SPOT.items():
        ts = [t_ for x_, t_ in lands if x_ == xi]
        if not ts:
            continue
        letter += (f".hero .ch.c{ci}{{animation:ch{ci} {HOP_T}s linear infinite}}@keyframes ch{ci}{{0%{{transform:none}}"
                   + "".join(f"{pc(t_ - .02)}{{transform:none}}{pc(t_ + .02)}{{transform:scale(1.08,.8)}}"
                             f"{pc(t_ + .2)}{{transform:scale(.97,1.06)}}{pc(t_ + .34)}{{transform:none}}" for t_ in ts)
                   + "100%{transform:none}}")

    # rocket: on the pad from the start, rumbles once he's in, flies off with a trail; back on the pad near
    # the end. Plain transforms sampled from the flight curve, so every browser draws it the same.
    import math

    # The rocket takes a lazy loop over the heading, slows down and hovers. Then a wedge warship slides down
    # from the top right, catches it in a tractor beam, pulls it up inside and leaves the way it came.
    segs = [[(0, 0), (0, -20), (0, -40), (0, -55)],               # lift-off
            [(0, -55), (0, -80), (-70, -80), (-120, -62)],         # a turn to the left, over the stairs
            [(-120, -62), (-170, -50), (-150, -28), (-60, -40)],   # curling back round...
            [(-60, -40), (100, -58), (300, -80), (480, -70)],      # ...a long sweep over the roadmap...
            [(480, -70), (620, -62), (700, -40), (690, 0)],        # ...out past the Launch card...
            [(690, 0), (684, 28), (660, 38), (HOV_X, HOV_Y)]]      # ...and a slow settle into a hover
    def bez(u):
        u = min(max(u, 0), 1)
        i_ = min(int(u * len(segs)), len(segs) - 1)
        v = u * len(segs) - i_
        (x0_, y0_), (x1, y1), (x2, y2), (x3, y3) = segs[i_]
        m = 1 - v
        x_ = m ** 3 * x0_ + 3 * m * m * v * x1 + 3 * m * v * v * x2 + v ** 3 * x3
        y_ = m ** 3 * y0_ + 3 * m * m * v * y1 + 3 * m * v * v * y2 + v ** 3 * y3
        dx_ = 3 * m * m * (x1 - x0_) + 6 * m * v * (x2 - x1) + 3 * v * v * (x3 - x2)
        dy_ = 3 * m * m * (y1 - y0_) + 6 * m * v * (y2 - y1) + 3 * v * v * (y3 - y2)
        return x_, y_, math.degrees(math.atan2(dx_, -dy_))   # angle from straight up

    def fly_u(v):                           # gentle lift-off, cruising, then a long slow finish
        v = min(max(v, 0), 1) ** .8
        return v * v * (3 - 2 * v)
    T = lambda x_, y_, a_, s_=1: f"transform:translate({x_:.1f}px,{y_:.1f}px) rotate({a_:.1f}deg) scale({s_:.2f})"  # noqa: E731
    rk = [f"0%{{{T(0, 0, 0)};opacity:1}}",
          f"{pc(t_in + .05)}{{{T(0, 0, 0)}}}", f"{pc(t_in + .15)}{{{T(0, 1, -3)}}}", f"{pc(t_in + .3)}{{{T(0, 0, 3)}}}",
          f"{pc(t_in + .45)}{{{T(0, 1, -2)}}}", f"{pc(t_in + .6)}{{{T(0, 0, 2)}}}"]
    for j in range(61):                     # the flight
        v = j / 60
        x_, y_, a_ = bez(fly_u(v))
        if v > .92:                         # straightening up as it comes to a stop
            a_ *= (1 - v) / .08
        rk.append(f"{pc(t_go + FLY_T * v)}{{{T(x_, y_, a_)};opacity:1}}")
    hx_, hy_ = HOV_X, HOV_Y
    tc = t_go + FLY_T                       # hovering, bobbing gently, while the warship comes down
    for k_ in range(1, 5):
        rk.append(f"{pc(tc + .55 * k_)}{{{T(hx_, hy_ - (3 if k_ % 2 else 0), 0)};opacity:1}}")
    t_catch = tc + 2.4                      # beam on: it shudders
    for k_, da in enumerate([6, -5, 4, -3, 0]):
        rk.append(f"{pc(t_catch + .2 + .16 * k_)}{{{T(hx_, hy_ - 2 * (k_ % 2), da)};opacity:1}}")
    t_pull = t_catch + 1.1
    for j in range(1, 25):                  # pulled up the beam, turning slowly and shrinking into the hull
        v = j / 24
        e_ = v * v * (3 - 2 * v)
        rk.append(f"{pc(t_pull + PULL_T * v)}{{{T(hx_, hy_ - PULL_DY * e_, 8 * math.sin(v * 7), 1 - .8 * e_)};"
                  f"opacity:{1 if v < .9 else (1 - v) * 10:.2f}}}")
    t_gone = t_go + ABDUCT_T
    rk += [f"{pc(t_pull + PULL_T + .05)}{{{T(hx_, hy_ - PULL_DY, 0, .2)};opacity:0}}",
           f"100%{{{T(hx_, hy_ - PULL_DY, 0, .2)};opacity:0}}"]
    t_rk = t_build + 1.05                  # hidden until it drops onto the finished pad
    rk[0] = f"0%{{{T(0, -90, 0, .9)};opacity:0}}"
    rk.insert(1, f"{pc(t_rk - .01)}{{{T(0, -90, 0, .9)};opacity:0;animation-timing-function:cubic-bezier(.6,0,.8,.4)}}")
    rk.insert(2, f"{pc(t_rk + .35)}{{{T(0, 0, 0, 1)};opacity:1}}")
    rk.insert(3, f"{pc(t_rk + .45)}{{{T(0, 2, 0, 1)}}}")
    rk.insert(4, f"{pc(t_rk + .55)}{{{T(0, 0, 0, 1)}}}")

    # the warship: slides down from the top right, hovers, beams, then backs out the way it came
    sx0, sy0 = RK_X + hx_ - 90, RK_Y + hy_ - 45 - 34 - 132    # box corner so the emitter sits above the rocket
    t_arr = tc + .2
    t_leave = t_pull + PULL_T + .6
    ufo_css = (f".hero .ufo{{position:absolute;left:{sx0:.0f}px;top:{sy0:.0f}px;width:192px;height:192px;"
               f"z-index:6;pointer-events:none;opacity:0;animation:ufo {HOP_T}s linear infinite}}"
               ".hero .ufo img{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}"
               f"@keyframes ufo{{0%,{pc(t_arr - 2.6)}{{opacity:0;transform:translate(520px,-300px)}}"
               f"{pc(t_arr - 2.55)}{{opacity:1;transform:translate(520px,-300px);animation-timing-function:cubic-bezier(.2,.7,.3,1)}}"
               f"{pc(t_arr)}{{opacity:1;transform:translate(-6px,4px)}}"
               f"{pc(t_arr + .5)}{{opacity:1;transform:translate(0,0)}}"
               f"{pc(t_catch + .8)}{{opacity:1;transform:translate(0,-2px)}}{pc(t_leave)}{{opacity:1;transform:translate(0,0);"
               "animation-timing-function:cubic-bezier(.6,0,.9,.6)}"
               f"{pc(t_leave + 2.2)}{{opacity:1;transform:translate(560px,-320px)}}"
               f"{pc(t_leave + 2.25)},100%{{opacity:0;transform:translate(560px,-320px)}}}}"
               # the tractor beam, from the emitter down past the rocket
               f".hero .ufo .beam{{position:absolute;left:66px;width:48px;top:132px;height:{34 + 45 + 10}px;"
               "transform-origin:50% 0;opacity:0;clip-path:polygon(30% 0,70% 0,100% 100%,0 100%);"
               "background:linear-gradient(180deg,rgba(104,220,175,.85),rgba(104,220,175,.3) 70%,rgba(104,220,175,.06)),"
               "repeating-linear-gradient(180deg,rgba(255,255,255,.35) 0 2px,transparent 2px 7px);"
               f"animation:beam {HOP_T}s linear infinite,beamscan .6s linear infinite}}"
               f"@keyframes beam{{0%,{pc(t_catch - .1)}{{opacity:0;transform:scaleY(0)}}"
               f"{pc(t_catch + .3)}{{opacity:1;transform:scaleY(1)}}{pc(t_pull + PULL_T)}{{opacity:1;transform:scaleY(1)}}"
               f"{pc(t_pull + PULL_T + .4)},100%{{opacity:0;transform:scaleY(0)}}}}"
               "@keyframes beamscan{to{background-position:0 0,0 7px}}")
    rocket_extra = ufo_css
    # a plain on/off switch as well, so no browser can show the rocket before its pad exists
    rocket_extra += (f".hero .hr>img:first-child{{visibility:hidden;animation:hrvis {HOP_T}s step-end infinite}}"
                     f"@keyframes hrvis{{0%{{visibility:hidden}}{pc(t_rk)}{{visibility:visible}}"
                     f"{pc(t_pull + PULL_T + .1)}{{visibility:hidden}}100%{{visibility:hidden}}}}")
    rocket = (rocket_extra + "@keyframes hr{" + "".join(rk) + "}"
              + "@keyframes fire{0%{opacity:0}" + f"{pc(t_in + .1)}{{opacity:0}}{pc(t_in + .15)}{{opacity:1}}"
              f"{pc(t_go + FLY_T - .6)}{{opacity:1}}{pc(t_go + FLY_T)}{{opacity:0}}100%{{opacity:0}}}}")
    stairs_anim = ""
    for i in range(len(BLOCKS)):
        tb = t_build + .12 * i
        stairs_anim += (f".hero .blk{i}{{animation:blk{i} {HOP_T}s linear infinite}}"
                        f"@keyframes blk{i}{{0%,{pc(tb)}{{opacity:0;transform:translateY(14px) scaleY(.6)}}"
                        f"{pc(tb + .18)}{{opacity:1;transform:translateY(-3px) scaleY(1.06)}}"
                        f"{pc(tb + .3)}{{opacity:1;transform:none}}{pc(t_gone + .6 + .1 * i)}{{opacity:1;transform:none}}"
                        f"{pc(t_gone + 1.3 + .1 * i)}{{opacity:0;transform:translateY(10px)}}100%{{opacity:0}}}}")

    # trail: little mint dashes left along the curve as the rocket passes, fading behind it
    puffs = []
    n = 30
    for i in range(1, n + 1):
        v = i / (n + 1) * .95                    # dashes along the flight, dropped as it passes
        tp = t_go + FLY_T * v
        x_, y_, a_ = bez(fly_u(v))
        puffs.append(f".hero .tp{i}{{left:{RK_X + x_:.1f}px;top:{RK_Y + y_ + 4:.1f}px;transform:translate(-50%,-50%) "
                     f"rotate({a_ + 90:.0f}deg);animation:tp{i} {HOP_T}s linear infinite}}"
                     f"@keyframes tp{i}{{0%,{pc(tp + .05)}{{opacity:0}}{pc(tp + .1)}{{opacity:.9}}"
                     f"{pc(tp + 1.4)}{{opacity:0}}100%{{opacity:0}}}}")

    return (".hero h1{position:relative}"
            ".hero .ch{display:inline-block;transform-origin:50% 88%}"
            f".hero .hb{{position:absolute;left:0;top:0;width:{BW}px;height:{BW}px;z-index:5;pointer-events:none;"
            f"transform-origin:50% 91.7%;animation:hb {HOP_T}s linear infinite,sil {HOP_T}s linear infinite}}"
            f".hero .hb img{{position:absolute;inset:0;width:{BW}px;height:{BW}px;image-rendering:pixelated}}"
            f".hero .hb .p0{{animation:p0 {HOP_T}s linear infinite}}"
            f".hero .hb .p1{{animation:p1 {HOP_T}s linear infinite}}"
            f".hero .hb .p2{{animation:p2 {HOP_T}s linear infinite}}"
            f".hero .hb .p3{{animation:p3 {HOP_T}s linear infinite}}"
            f".hero .hb .p4{{animation:p4 {HOP_T}s linear infinite}}"
            f".hero .hb .p5{{animation:p5 {HOP_T}s linear infinite}}"
            f".hero .hb .p6{{animation:p6 {HOP_T}s linear infinite}}"
            f".hero .hb .p7{{animation:p7 {HOP_T}s linear infinite}}"
            f".hero .hb .p8{{animation:p8 {HOP_T}s linear infinite}}"
            ".hero .blk{position:absolute;background-size:100% 100%;image-rendering:pixelated;z-index:4;"
            "pointer-events:none;transform-origin:50% 100%;opacity:0}"
            f".hero .hr{{position:absolute;left:{RK_X - RK_S / 2:.0f}px;top:{RK_Y - RK_S + 15}px;width:{RK_S}px;height:{RK_S}px;"
            f"transform-origin:{RK_S / 2:.0f}px {RK_S - 15}px;z-index:3;pointer-events:none;opacity:0;animation:hr {HOP_T}s linear infinite}}"
            f".hero .hr img{{position:absolute;inset:0;width:{RK_S}px;height:{RK_S}px;image-rendering:pixelated}}"
            f".hero .hr .fire{{opacity:0;animation:fire {HOP_T}s linear infinite}}"
            f".hero .tp{{position:absolute;width:6px;height:3px;background:{MINT};opacity:0;z-index:2;pointer-events:none}}"
            + buddy + poses + letter + rocket + stairs_anim + scope_css + trip_css + "".join(puffs) + STARS_CSS
            + _fall_css(FALL, pc) + _duel_css(FALL, pc))


SX0, SY0, SW, SH = 450, -70, 170, 130   # the stairs drawing's box, in heading coordinates
BASE = 56                                # baseline of "first"


def _stairs_uri() -> str:
    """Subtle 3D steps rising towards the top right to a small launch pad, in soft greys."""
    top, front, side = "%23EAE7E0", "%23DEDAD2", "%23D2CDC3"
    line = "stroke='%2316203B' stroke-opacity='.22' stroke-width='1' stroke-linejoin='round'"
    dx, dy = DEP
    P = lambda pts: " ".join(f"{x - SX0:.1f},{y - SY0:.1f}" for x, y in pts)  # noqa: E731
    shapes = []
    for x, ty in STEPS_XY:
        x2 = x + STEP_W
        shapes.append(f"<polygon points='{P([(x2, ty), (x2 + dx, ty + dy), (x2 + dx, BASE + dy), (x2, BASE)])}' fill='{side}' {line}/>")
        shapes.append(f"<polygon points='{P([(x, ty), (x2, ty), (x2 + dx, ty + dy), (x + dx, ty + dy)])}' fill='{top}' {line}/>")
        shapes.append(f"<polygon points='{P([(x, ty), (x2, ty), (x2, BASE), (x, BASE)])}' fill='{front}' {line}/>")
    # the pad: a wider block at the top of the stairs, same soft 3D as the steps, mint edge on top
    x, x2, ty = PAD
    shapes.append(f"<polygon points='{P([(x2, ty), (x2 + dx, ty + dy), (x2 + dx, BASE + dy), (x2, BASE)])}' fill='{side}' {line}/>")
    shapes.append(f"<polygon points='{P([(x, ty), (x2, ty), (x2 + dx, ty + dy), (x + dx, ty + dy)])}' fill='{top}' {line}/>")
    shapes.append(f"<polygon points='{P([(x, ty), (x2, ty), (x2, BASE), (x, BASE)])}' fill='{front}' {line}/>")
    shapes.append(f"<line x1='{x - SX0 + 1}' y1='{ty - SY0 + 1}' x2='{x2 - SX0 - 1}' y2='{ty - SY0 + 1}' stroke='%2368DCAF' stroke-width='2'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {SW} {SH}'>" + "".join(shapes) + "</svg>")
    return "data:image/svg+xml;utf8," + svg.replace("<", "%3C").replace(">", "%3E")


PX = 3   # one pixel of the pixel art, in CSS px


def _block_uri(w: int, h: int, mint_top: bool = False) -> str:
    """A pixel-art 3D block: w x h pixels of front face, plus 2 pixels of depth towards the top right."""
    W, H = w + 2, h + 2
    g = [[None] * W for _ in range(H)]
    for y in range(2, H):                     # front
        for x in range(w):
            g[y][x] = "#E4E0D8"
    for x in range(2, w + 2):                 # top, stepped back one pixel per row
        g[0][x] = "#F2F0EB"
    for x in range(1, w + 1):
        g[1][x] = "#F2F0EB"
    for y in range(1, H - 1):                 # right side
        g[y][w] = "#D2CDC3"
    for y in range(0, H - 2):
        g[y][w + 1] = "#D2CDC3"
    if mint_top:
        for x in range(w):
            g[2][x] = "#68DCAF"
    out = [[c for c in row] for row in g]     # darker outline wherever a filled pixel touches empty space
    for y in range(H):
        for x in range(W):
            if g[y][x] and any(not (0 <= y + dy < H and 0 <= x + dx < W) or g[y + dy][x + dx] is None
                               for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "#A39D93" if out[y][x] != "#68DCAF" else "#3FBF8F"
    rects = "".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{c}'/>"
                    for y, row in enumerate(out) for x, c in enumerate(row) if c)
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' shape-rendering='crispEdges'>{rects}</svg>")
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


def _svg_px(cells: dict, W: int, H: int) -> str:
    rects = "".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{c}'/>" for (x, y), c in cells.items())
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' shape-rendering='crispEdges'>{rects}</svg>"
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


def _step_uri(w: int) -> str:
    """A floating space step: a thin navy-edged slab with a mint light strip underneath."""
    W, H = w + 2, 6
    c = {}
    for x in range(1, w + 1):
        c[(x, 0)] = "#16203B"; c[(x, 3)] = "#16203B"
        c[(x, 1)] = "#FFFFFF"; c[(x, 2)] = "#E4E0D8"
    for y in range(1, 3):
        c[(0, y)] = "#16203B"; c[(w + 1, y)] = "#16203B"
    for x in range(2, w, 2):                       # little lights underneath
        c[(x, 4)] = "#68DCAF"
    for x in range(3, w - 1, 4):
        c[(x, 5)] = "#BFF0DC"
    return _svg_px(c, W, H)


def _tower_uri(w: int, h: int) -> str:
    """The launch platform: a white deck with a navy rim, standing on a navy lattice tower."""
    W, H = w + 2, h
    c = {}
    for x in range(W):                             # deck
        c[(x, 0)] = "#16203B"; c[(x, 3)] = "#16203B"
    for x in range(1, W - 1):
        c[(x, 1)] = "#FFFFFF"; c[(x, 2)] = "#E4E0D8"
    c[(0, 1)] = c[(0, 2)] = c[(W - 1, 1)] = c[(W - 1, 2)] = "#16203B"
    for x in range(2, W - 2, 3):
        c[(x, 2)] = "#68DCAF"
    l, r = 3, W - 4                                # tower legs, a little in from the deck's ends
    for y in range(4, H):
        c[(l, y)] = "#16203B"; c[(r, y)] = "#16203B"
    span = r - l
    y = 4
    while y + span <= H:                           # X bracing
        for k in range(span + 1):
            c[(l + k, y + k)] = "#9AA3B8"; c[(r - k, y + k)] = "#9AA3B8"
        for x in range(l, r + 1):
            c[(x, y + span)] = "#16203B"
        y += span
    for x in range(l - 1, r + 2):                  # feet
        c[(x, H - 1)] = "#16203B"
    return _svg_px(c, W, H)


def _blocks():
    """(left, top, width, height, uri) of each floating step and the launch tower, in heading coordinates."""
    out = []
    for x, ty in STEPS_XY:
        w, h = STEP_W // PX, round((BASE - ty) / PX)
        top = BASE - h * PX - 2 * PX
        out.append((x, top, (w + 2) * PX, 6 * PX, _step_uri(w)))
    x, x2, ty = PAD
    w, h = (x2 - x) // PX, round((BASE - ty) / PX)
    top = BASE - h * PX - 2 * PX
    out.append((x, top, (w + 2) * PX, (h + 2) * PX, _tower_uri(w, h + 2)))
    return out


BLOCKS = None


def zzz_html() -> str:
    """Little z's drifting up off his helmet while he naps on the moon."""
    sx, sy = SEAT
    px_ = 3 * .56
    hx_, hy_ = sx + 3 * px_ - 8 * px_, sy + 7 * px_ - 14 * px_      # his helmet, lying down
    return (f'<i class="zzz" style="position:absolute;left:{hx_:.0f}px;top:{hy_:.0f}px;z-index:7;pointer-events:none;'
            f'opacity:0;width:1px;height:1px"><b style="font-size:11px">z</b><b style="font-size:14px">z</b>'
            f'<b style="font-size:18px">Z</b></i>')


def fish_html() -> str:
    """His fishing rod, DreamWorks-style: up and over the back of the moon, the line hanging down outside it."""
    import math
    sx, sy = SEAT
    px_ = 3 * .56
    ax, ay = sx + 7 * px_, sy + 5 * px_
    hx_, hy_ = ax + 1.5 * px_, ay - 10 * px_           # his forward mitten
    tx, ty = TIP[0] + 26, hy_ - 34                      # rod tip, out past the lower horn
    ln = math.hypot(tx - hx_, ty - hy_)
    ang = math.degrees(math.atan2(ty - hy_, tx - hx_))
    drop = sy + 70 - ty
    return (f'<i class="fish" style="position:absolute;left:0;top:0;z-index:6;pointer-events:none;opacity:0">'
            f'<i style="position:absolute;left:{hx_}px;top:{hy_}px;width:{ln:.0f}px;height:1.4px;background:rgba(22,32,59,.85);'
            f'transform:rotate({ang:.1f}deg);transform-origin:0 50%;border-radius:2px"></i>'
            f'<i style="position:absolute;left:{tx}px;top:{ty}px;width:1px;height:{drop}px;background:rgba(22,32,59,.55)"></i>'
            f'<b class="bob" style="position:absolute;left:{tx - 6}px;top:{ty + drop - 8}px;font-size:13px;color:#2FD9A8;'
            f'text-shadow:0 0 3px rgba(47,217,168,.6);font-weight:400">✦</b></i>')


def ladder_html() -> str:
    """A long wooden ladder (smooth, not pixel art), a real-looking brown string, and the pixel moon on it."""
    h = LAD_Y1 - LAD_Y0 + 10
    rungs = "".join(f"<line x1='4' y1='{y}' x2='20' y2='{y}'/>" for y in range(12, h - 4, 15))
    lad = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 {h}' width='24' height='{h}'>"
           f"<g stroke='#16203B' stroke-width='2.2' stroke-linecap='round'>{rungs}</g>"
           f"<g stroke='#16203B' stroke-width='2.8' stroke-linecap='round'><line x1='4' y1='2' x2='4' y2='{h - 2}'/>"
           f"<line x1='20' y1='2' x2='20' y2='{h - 2}'/></g>"
           f"</svg>")
    sl = HORN_Y - LAD_Y1 + 6
    string = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 {sl}' width='12' height='{sl}'>"
              f"<path d='M6 0 C4.6 {sl * .3:.0f} 7.4 {sl * .6:.0f} 6 {sl}' stroke='#8A5A30' stroke-width='1.6' "
              f"fill='none' stroke-linecap='round'/>"
              f"<path d='M6 0 C4.6 {sl * .3:.0f} 7.4 {sl * .6:.0f} 6 {sl}' stroke='#C08A55' stroke-width='.6' "
              f"stroke-dasharray='1.5 2.5' fill='none'/></svg>")
    sx, sy = SEAT
    u = lambda svg: "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")  # noqa: E731
    return (f'<i class="lad" style="position:absolute;left:{LAD_X - 12}px;top:{LAD_Y0 - 4}px;width:24px;height:{h}px;'
            f'background:url(&quot;{u(lad)}&quot;) no-repeat 0 0/100% 100%;z-index:4;pointer-events:none;'
            f'clip-path:inset(0 0 100% 0)"></i>'
            f'<div class="rope" style="position:absolute;left:{MOON_L}px;top:{LAD_Y1 - 2}px;width:{MOON_S}px;'
            f'z-index:3;pointer-events:none;clip-path:inset(0 0 100% 0)">'
            f'<img src="{u(string)}" alt="" style="display:block;width:12px;height:{sl}px;margin-left:{LAD_X - MOON_L - 6}px">'
            f'<img src="{sprite_uri("moon")}" alt="" style="display:block;width:{MOON_S}px;height:{MOON_S}px;'
            f'margin-top:-4px;image-rendering:pixelated"></div>'
            + fish_html() + zzz_html())


def stairs_html() -> str:
    n = len(BLOCKS) - 1
    out = ""
    for i, (l, t, w, h, u) in enumerate(BLOCKS):
        stand = ""
        if i == n:                       # the launch stand sits on the pad and rises and sinks with it
            sw = sh = 14 * 3                 # sprite_uri pads it to a square; the stand is its rows 4-9
            stand = (f'<img src="{sprite_uri("stand")}" alt="" style="position:absolute;left:{RK_X - l - sw / 2:.0f}px;'
                     f'top:{STAND_Y - t - 30 + 1}px;width:{sw}px;height:{sh}px;image-rendering:pixelated">')
        out += (f'<i class="blk blk{i}" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px;'
                f'background-image:url(&quot;{u}&quot;)">{stand}</i>')
    return out


STARS_CSS = (
    ".st-key-banner,.st-key-top{position:relative;z-index:1000;transform:translateZ(0)}"
    "@media (max-width:1320px){.st-key-map{zoom:.9}}@media (max-width:1190px){.st-key-map{zoom:.8}}"
    "@media (max-width:1060px){.st-key-map{zoom:.7}}"
    f".mapart .stars,.mapart .twinkles{{position:absolute;top:0;bottom:0;left:{STAR_L}px;"
    f"width:{STAR_R - STAR_L}px;pointer-events:none;"
    "-webkit-mask-image:radial-gradient(ellipse 58% 54% at 55% 50%,#000 35%,transparent 100%);"
    "mask-image:radial-gradient(ellipse 58% 54% at 55% 50%,#000 35%,transparent 100%)}"
    f".mapart .twinkles{{left:0;width:{STAR_R}px;-webkit-mask-image:none;mask-image:none}}"
    ".mapart .stars i{position:absolute;inset:0;background-repeat:repeat;background-size:18px 18px}"
    # turquoise light: a slow breathing tint over the whole lattice, plus a bright band (with a soft glow)
    # sweeping across it, like laurence.com's diamonds
    ".mapart .stars .tint{-webkit-mask-image:radial-gradient(ellipse 60% 55% at 60% 45%,#000 10%,transparent 80%);"
    "mask-image:radial-gradient(ellipse 60% 55% at 60% 45%,#000 10%,transparent 80%);animation:breathe 16s ease-in-out infinite}"
    "@keyframes breathe{0%,100%{opacity:.18}50%{opacity:.5}}"
    ".mapart .stars .glint{-webkit-mask-image:linear-gradient(120deg,transparent 40%,#000 50%,transparent 60%);"
    "mask-image:linear-gradient(120deg,transparent 40%,#000 50%,transparent 60%);opacity:.55;"
    "-webkit-mask-size:300% 300%;mask-size:300% 300%;animation:glint 18s ease-in-out infinite}"
    ".mapart .stars .glow,.cardstars .stars .glow{display:none}"
    "@keyframes glint{0%{-webkit-mask-position:100% 100%;mask-position:100% 100%}"
    "100%{-webkit-mask-position:0% 0%;mask-position:0% 0%}}"
    ".mapart .twinkles b{position:absolute;color:#2FD9A8;text-shadow:0 0 3px rgba(47,217,168,.5);font-size:13px;transform:translate(-50%,-50%);font-weight:400;"
    "pointer-events:none;animation:twinkle 4s ease-in-out infinite;opacity:0}"
    "@keyframes twinkle{0%,100%{opacity:0;transform:translate(-50%,-50%) scale(.3) rotate(0)}"
    "35%{opacity:1;transform:translate(-50%,-50%) scale(1.15) rotate(45deg)}"
    "50%{opacity:.5;transform:translate(-50%,-50%) scale(.8) rotate(70deg)}70%{opacity:0}}"
    # a big bright star that flares up once in a while: a quick burst of light, then gone again
    ".mapart .twinkles b.flare,.cardstars .twinkles b.flare{width:34px;height:34px;font-size:0;color:transparent;"
    "text-shadow:none;background:url(\"data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='-10 -10 20 20'%3E"
    "%3Cpath d='M0 -10 Q0 0 10 0 Q0 0 0 10 Q0 0 -10 0 Q0 0 0 -10Z' fill='%23B8FFE8'/%3E%3C/svg%3E\") no-repeat center/100% 100%;"
    "filter:drop-shadow(0 0 4px #2FD9A8) drop-shadow(0 0 12px rgba(47,217,168,.9)) drop-shadow(0 0 26px rgba(47,217,168,.6));"
    "animation-name:flare}"
    "@keyframes flare{0%,100%{opacity:0;transform:translate(-50%,-50%) scale(.2) rotate(0)}"
    "4%{opacity:1;transform:translate(-50%,-50%) scale(1.4) rotate(30deg)}"
    "9%{opacity:.9;transform:translate(-50%,-50%) scale(1) rotate(60deg)}"
    "16%{opacity:0;transform:translate(-50%,-50%) scale(.3) rotate(110deg)}}"
)


BLOCKS = _blocks()
HERO_CSS = _hero_css()


def _twinkles():
    """Bigger stars scattered over the field, each with its own size, speed and start."""
    import random
    rnd = random.Random(11)
    out = []
    while len(out) < 14:
        x, y = rnd.uniform(STAR_L + 20, STAR_R - 60), rnd.uniform(20, MAP_H - 20)
        if all(abs(x - a) + abs(y - b) > 70 for a, b, *_ in out):
            out.append((x, y, rnd.uniform(0, 5), rnd.uniform(2.6, 5.2), rnd.choice([9, 11, 13, 16])))
    return out


TWINKLES = _twinkles()


def stars_html() -> str:
    tw = "".join(f'<b style="left:{x:.0f}px;top:{y:.0f}px;font-size:{f}px;animation-delay:{d:.1f}s;'
                 f'animation-duration:{dur:.1f}s">✦</b>' for x, y, d, dur, f in TWINKLES)
    import random
    rf = random.Random(23)
    flares = "".join(f'<b class="flare" style="left:{rf.uniform(STAR_L + 80, STAR_R - 120):.0f}px;'
                     f'top:{rf.uniform(40, MAP_H - 40):.0f}px;animation-delay:{d:.1f}s;'
                     f'animation-duration:{rf.uniform(9, 13):.1f}s">✦</b>' for d in (3, 10))
    tw += flares
    return (f'<div class="stars"><i class="base" style="background-image:url(&quot;{star_tile("#8C92A0", .45)}&quot;)"></i>'
            f'<i class="tint" style="background-image:url(&quot;{star_tile("#3FCFA4", .55)}&quot;)"></i>'
            f'<i class="glow" style="background-image:url(&quot;{star_tile("#2FD9A8", 1)}&quot;)"></i>'
            f'<i class="glint" style="background-image:url(&quot;{star_tile("#1FC995", 1)}&quot;)"></i></div>'
            f'<div class="twinkles">{tw}</div>')


def impact_html() -> str:
    """Where the shooting star hits: a burst of pixel sparks and three slow ripples through the star field."""
    sparks = ""
    import math as _m
    for k in range(10):
        a = k * 36 + (8 if k % 2 else 0)
        r = 22 if k % 2 else 30
        sz = 6 if k % 2 else 9
        col = "#E9FFF7" if k % 3 == 0 else ("#68DCAF" if k % 3 == 1 else "#FFD58A")
        sparks += (f'<i style="position:absolute;left:{r * _m.cos(_m.radians(a)) - sz / 2:.0f}px;'
                   f'top:{r * _m.sin(_m.radians(a)) - sz / 2:.0f}px;width:{sz}px;height:{sz}px;background:{col};'
                   f'box-shadow:0 0 6px rgba(104,220,175,.8)"></i>')
    tile = star_tile("#1FC995", 1)
    rings = "".join(
        f'<i class="rip rip{k}" style="position:absolute;left:-460px;top:-460px;width:920px;height:920px;border-radius:50%;'
        f'opacity:0;background-image:url(&quot;{tile}&quot;);background-size:18px 18px;'
        f'-webkit-mask:radial-gradient(circle, transparent 0 48%, #000 60%, #000 70%, transparent 84%);'
        f'mask:radial-gradient(circle, transparent 0 48%, #000 60%, #000 70%, transparent 84%);'
        f'filter:drop-shadow(0 0 3px rgba(47,217,168,.9)) drop-shadow(0 0 8px rgba(47,217,168,.5))"></i>' for k in (1, 2, 3))
    return (f'<div class="impact" style="position:absolute;left:{IMP[0]}px;top:{IMP[1]}px;width:0;height:0;z-index:1;'
            f'pointer-events:none">{rings}'
            f'<i class="bflash" style="position:absolute;left:-60px;top:-60px;width:120px;height:120px;border-radius:50%;'
            f'opacity:0;background:radial-gradient(circle,#fff 0 12%,rgba(104,220,175,.7) 35%,rgba(104,220,175,0) 70%)"></i>'
            f'<span class="boom" style="position:absolute;left:0;top:0;opacity:0">{sparks}</span></div>')


def intro_html() -> str:
    """Buzz tears open space-time just after 'guide.', pops out, grows big, says hello, and slips back in."""
    cracks = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-40 -50 80 100'>"
              "<g fill='none' stroke='#68DCAF' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
              "<path d='M0 -22 L-4 -31 L1 -38 L-3 -47'/><path d='M0 22 L5 30 L0 37 L4 46'/>"
              "<path d='M-6 -10 L-16 -14 L-22 -9 L-33 -12'/><path d='M6 8 L16 12 L23 7 L34 10'/>"
              "<path d='M-6 12 L-15 19 L-24 17'/><path d='M6 -12 L14 -20 L24 -19'/></g></svg>")
    return (f'<span class="rift">'
            f'<i class="crack" style="background-image:url(&quot;{svg_uri(cracks)}&quot;)"></i>'
            f'<i class="flash"></i><i class="ring"></i>'
            f'<i class="tear"><i class="swirl"></i><i class="bhole"><i class="disk"></i><i class="core"></i></i><b>✦</b><b>✦</b><b>✦</b></i>'
            f'<i class="dof"></i>'
            f'<span class="bzi"><img src="{sprite_uri("guy20")}" alt=""><img class="sal" src="{sprite_uri("salute20")}" alt=""></span>'
            f'<span class="hello"><span class="bub"><span class="m1"><span class="hi">Hello there!</span> My name is Buzz '
            f'and I will be your tour guide today</span><span class="m2">Let\'s get started with '
            f'<span class="mm"><b></b><small>Mission 1</small>Inspire</span></span></span><i class="tail"></i></span></span>')


INTRO_CSS = f"""
.hero .gd {{ position:relative; white-space:nowrap; }}
/* the usual heading animation waits for the intro, then starts from its beginning */
.hero.intro *:not(.rift):not(.rift *):not(.zzz b) {{ animation-delay:{INTRO_T - .3}s; animation-fill-mode:backwards; }}
.hero.intro div.hbw.hbw {{ animation:hbwait {INTRO_T}s linear both !important; }}
@keyframes hbwait {{ 0%,95% {{ opacity:0; }} 100% {{ opacity:1; }} }}
.hero .rift {{ position:absolute; left:calc(100% + 26px); top:50%; width:0; height:0; z-index:40; pointer-events:none; }}
.hero .rift .tear {{ position:absolute; left:-68px; top:-140px; width:136px; height:280px; border-radius:50%; overflow:hidden;
  background:radial-gradient(ellipse at 50% 50%, #04060F 0 38%, #0B1433 64%, #1D3A5C 100%);
  box-shadow:0 0 0 4px #68DCAF, 0 0 34px 10px rgba(104,220,175,.75), 0 0 120px 40px rgba(104,220,175,.3),
    0 0 220px 80px rgba(104,220,175,.12), inset 0 0 30px 8px rgba(104,220,175,.4);
  transform:scale(0,0); animation:tear {INTRO_T}s cubic-bezier(.3,0,.2,1) forwards; }}
.hero .rift .swirl {{ position:absolute; left:50%; top:50%; width:250px; height:250px; margin:-125px 0 0 -125px;
  border-radius:50%; opacity:.9; filter:blur(1.5px);
  background:repeating-conic-gradient(from 0deg, rgba(104,220,175,.0) 0deg 14deg, rgba(104,220,175,.5) 20deg,
    rgba(120,160,255,.25) 26deg, rgba(104,220,175,0) 34deg 45deg);
  -webkit-mask:radial-gradient(circle, transparent 0 14%, #000 30%, #000 52%, transparent 70%);
          mask:radial-gradient(circle, transparent 0 14%, #000 30%, #000 52%, transparent 70%);
  animation:swirl 2.6s linear infinite; }}
@keyframes swirl {{ to {{ transform:rotate(-360deg); }} }}
.hero .rift .bhole {{ position:absolute; left:50%; top:50%; width:110px; height:110px; margin:-55px 0 0 -55px; }}
.hero .rift .bhole .disk {{ position:absolute; inset:-10px -32px; border-radius:50%;
  background:conic-gradient(from 0deg, rgba(255,190,110,0) 0deg, #FFC27A 50deg, rgba(255,140,60,.15) 120deg,
    #FFE2A8 200deg, rgba(255,160,80,.1) 280deg, rgba(255,190,110,0) 360deg);
  transform:rotateX(70deg) rotate(0); filter:blur(1.5px); animation:bhspin 2.2s linear infinite; }}
.hero .rift .bhole .core {{ position:absolute; left:50%; top:50%; width:52px; height:52px; margin:-26px 0 0 -26px;
  border-radius:50%; background:#000; box-shadow:0 0 0 3px rgba(255,210,150,.9), 0 0 24px 7px rgba(255,170,90,.65); }}
@keyframes bhspin {{ to {{ transform:rotateX(70deg) rotate(360deg); }} }}
.hero .rift .tear b {{ position:absolute; color:#fff; font-size:7px; font-weight:400; opacity:.85; }}
.hero .rift .tear b:nth-of-type(1) {{ left:30px; top:40px; font-size:10px; }} .hero .rift .tear b:nth-of-type(2) {{ left:88px; top:198px; font-size:7px; }}
.hero .rift .tear b:nth-of-type(3) {{ left:40px; top:222px; font-size:9px; color:#68DCAF; }}
/* a flash and a shockwave as it rips open */
.hero .rift .flash {{ position:absolute; left:-210px; top:-210px; width:420px; height:420px; border-radius:50%;
  background:radial-gradient(circle, rgba(255,255,255,.95) 0 18%, rgba(104,220,175,.55) 40%, rgba(104,220,175,0) 70%);
  opacity:0; animation:flash {INTRO_T}s ease-out forwards; }}
@keyframes flash {{ 0%,20% {{ opacity:0; transform:scale(.3); }} 22% {{ opacity:1; transform:scale(1); }}
  30%,100% {{ opacity:0; transform:scale(1.6); }} }}
.hero .rift .ring {{ position:absolute; left:-100px; top:-100px; width:200px; height:200px; border-radius:50%;
  border:4px solid #68DCAF; box-shadow:0 0 18px rgba(104,220,175,.6); opacity:0; animation:ring {INTRO_T}s ease-out forwards; }}
@keyframes ring {{ 0%,21.5% {{ opacity:0; transform:scale(.2); }} 22.5% {{ opacity:.9; }} 31%,100% {{ opacity:0; transform:scale(4.5); }} }}
/* camera focus: everything behind Buzz and his message goes soft */
.hero .rift .dof {{ position:absolute; left:-2400px; top:-1600px; width:4800px; height:3200px;
  background:rgba(239,237,232,.28); -webkit-backdrop-filter:blur(0); backdrop-filter:blur(0); opacity:0;
  animation:dof {INTRO_T}s ease forwards; }}
@keyframes dof {{ 0%,25% {{ opacity:0; -webkit-backdrop-filter:blur(0); backdrop-filter:blur(0); }}
  33%,82% {{ opacity:1; -webkit-backdrop-filter:blur(7px); backdrop-filter:blur(7px); }}
  90%,100% {{ opacity:0; -webkit-backdrop-filter:blur(0); backdrop-filter:blur(0); }} }}
.hero.intro {{ z-index:60; }}
/* the mission 1 card is soft like the rest, until Buzz says "Mission 1": then it turns sharp and lights up */
body:has(.hero.intro) .stop.s0 {{ animation:m1focus {INTRO_T}s ease forwards; }}
body:has(.hero.intro) .stop.s0 .sh {{ animation:m1ring {INTRO_T}s ease forwards; }}
@keyframes m1focus {{
  0%,55.9% {{ z-index:1; transform:translate(-50%,-50%); box-shadow:0 0 0 0 rgba(104,220,175,0); }}
  56% {{ z-index:9600; transform:translate(-50%,-50%); box-shadow:0 0 0 0 rgba(104,220,175,0); }}
  59.5% {{ z-index:9600; transform:translate(-50%,-50%) scale(1.22); box-shadow:0 0 60px 26px rgba(104,220,175,.85); }}
  70% {{ z-index:9600; transform:translate(-50%,-50%) scale(1.16); box-shadow:0 0 46px 16px rgba(104,220,175,.6); }}
  78% {{ z-index:9600; transform:translate(-50%,-50%) scale(1.2); box-shadow:0 0 60px 26px rgba(104,220,175,.85); }}
  85% {{ z-index:9600; transform:translate(-50%,-50%) scale(1.16); box-shadow:0 0 46px 16px rgba(104,220,175,.6); }}
  94% {{ z-index:9600; transform:translate(-50%,-50%); box-shadow:0 0 0 0 rgba(104,220,175,0); }}
  95%,100% {{ z-index:1; transform:translate(-50%,-50%); box-shadow:0 0 0 0 rgba(104,220,175,0); }} }}
@keyframes m1ring {{ 0%,56% {{ inset:0; transform:translate(0,6px); background:rgba(22,32,59,.26); }}
  59.5%,85% {{ inset:-6px; transform:translate(0,0); background:#68DCAF; }}
  94%,100% {{ inset:0; transform:translate(0,6px); background:rgba(22,32,59,.26); }} }}
body:has(.hero.intro) .st-key-banner, body:has(.hero.intro) .st-key-top {{ animation:barblur {INTRO_T}s ease forwards; }}
@keyframes barblur {{ 0%,25% {{ filter:none; }} 33%,82% {{ filter:blur(5px); }} 90%,100% {{ filter:none; }} }}
/* the heading shudders as space-time tears */
.hero.intro {{ animation:shudder {INTRO_T}s linear; }}
@keyframes shudder {{ 0%,19% {{ transform:none; }} 19.6% {{ transform:translate(-3px,1px); }} 20.2% {{ transform:translate(3px,-2px); }}
  20.8% {{ transform:translate(-2px,2px); }} 21.4% {{ transform:translate(4px,0); }} 22% {{ transform:translate(-4px,-1px); }}
  22.6% {{ transform:translate(2px,2px); }} 23.2% {{ transform:translate(-1px,-1px); }} 24%,100% {{ transform:none; }} }}
@keyframes tear {{
  0.0% {{ transform:scale(0,0); }}
  4.3% {{ transform:scale(.06,.15); }}
  8.6% {{ transform:scale(.08,1.05); }}                     /* a thin glowing slit... */
  10.8% {{ transform:scale(.06,.95) translateX(-2px); }}
  12.9% {{ transform:scale(.09,1) translateX(2px); }}
  17.2% {{ transform:scale(1.1,1.08); }}                     /* ...that rips wide open */
  19.4% {{ transform:scale(.95,1); }} 21.5%,87.1% {{ transform:scale(1,1); }}
  91.4% {{ transform:scale(.08,1); }} 95.7%,100.0% {{ transform:scale(0,0); }} }}
.hero .rift .crack {{ position:absolute; left:-170px; top:-212px; width:340px; height:424px; background-size:100% 100%;
  opacity:0; animation:crack {INTRO_T}s ease forwards; filter:drop-shadow(0 0 3px rgba(104,220,175,.8)); }}
@keyframes crack {{ 0.0%,14.3% {{ opacity:0; transform:scale(.6); }} 17.9% {{ opacity:1; transform:scale(1.05); }}
  21.5% {{ transform:scale(1); }} 84.2% {{ opacity:.8; }} 90.0%,100.0% {{ opacity:0; transform:scale(.7); }} }}
.hero .rift .bzi {{ position:absolute; left:-36px; top:-62px; width:72px; height:72px; transform-origin:50% 91.7%;
  opacity:0; animation:bzi {INTRO_T}s cubic-bezier(.3,0,.2,1) forwards; }}
.hero .rift .bzi img {{ position:absolute; inset:0; width:72px; height:72px; image-rendering:pixelated; }}
.hero .rift .bzi .sal {{ opacity:0; animation:bzsal {INTRO_T}s steps(1) forwards; }}
.hero .rift .bzi img:first-child {{ animation:bzno {INTRO_T}s steps(1) forwards; }}
@keyframes bzsal {{ 0.0%,33.0% {{ opacity:0; }} 33.7%,71.3% {{ opacity:1; }} 72.0%,100.0% {{ opacity:0; }} }}
@keyframes bzno {{ 0.0%,33.0% {{ opacity:1; }} 33.7%,71.3% {{ opacity:0; }} 72.0%,100.0% {{ opacity:1; }} }}
@keyframes bzi {{
  0.0%,17.2% {{ opacity:0; transform:translate(0,22px) scale(.15) rotate(360deg); }}
  17.9% {{ opacity:1; }}
  22.2% {{ transform:translate(46px,-70px) scale(1.25) rotate(120deg); }}   /* shoots out of the rift, spinning... */
  24.0% {{ transform:translate(70px,-30px) scale(1.1) rotate(20deg); }}
  25.1% {{ transform:translate(74px,24px) scale(1.15,.7) rotate(0); }}       /* ...lands hard... */
  30.1% {{ transform:translate(96px,34px) scale(2.3) rotate(-3deg); }}      /* ...and grows big */
  32.3% {{ transform:translate(96px,38px) scale(2.45,2.15); }}
  34.4%,41.6% {{ transform:translate(96px,36px) scale(2.3); }}
  74.2% {{ transform:translate(96px,30px) scale(2.3) rotate(2deg); }}
  78.5% {{ transform:translate(96px,36px) scale(2.3) rotate(-2deg); }}
  82.8% {{ transform:translate(96px,36px) scale(2.3); opacity:1; }}
  87.1% {{ transform:translate(60px,0) scale(1.05,.85); opacity:1; }}          /* back to his normal size... */
  89.2% {{ transform:translate(60px,-6px) scale(.9,1.12); opacity:1; }}
  95.0% {{ transform:translate(-40px,-340px) scale(1) rotate(-12deg); opacity:1; }}   /* ...and leaps up out of frame */
  97.1%,100.0% {{ transform:translate(-60px,-400px) scale(1); opacity:0; }} }}
/* a pixel speech bubble: stepped round corners and a stepped tail, one navy pixel outline around both */
.hero .rift .hello {{ position:absolute; left:158px; bottom:96px; transform-origin:0% 100%; white-space:normal;
  border-radius:9px; box-shadow:0 13px 18px rgba(22,32,59,.2);
  opacity:0; animation:hello {INTRO_T}s cubic-bezier(.3,1.4,.5,1) forwards; }}
.hero .rift .hello .bub {{ position:relative; display:grid; color:#16203B; padding:22px 28px 23px;
  font-size:22px; line-height:1.4; letter-spacing:-.005em; }}
.hero .rift .hello .bub::before, .hero .rift .hello .bub::after {{ content:""; position:absolute; inset:0; z-index:-1; background:#fff;
  clip-path:polygon(6px 0,calc(100% - 6px) 0,calc(100% - 6px) 3px,calc(100% - 3px) 3px,calc(100% - 3px) 6px,100% 6px,100% calc(100% - 6px),calc(100% - 3px) calc(100% - 6px),calc(100% - 3px) calc(100% - 3px),calc(100% - 6px) calc(100% - 3px),calc(100% - 6px) 100%,6px 100%,6px calc(100% - 3px),3px calc(100% - 3px),3px calc(100% - 6px),0 calc(100% - 6px),0 6px,3px 6px,3px 3px,6px 3px); }}
.hero .rift .hello .bub::before {{ inset:-3px; z-index:-2; background:#16203B; }}
.hero .rift .hello .tail {{ position:absolute; left:16px; bottom:-18px; width:21px; height:21px; }}
.hero .rift .hello .tail::before, .hero .rift .hello .tail::after {{ content:""; position:absolute; inset:0; z-index:-1; background:#fff;
  clip-path:polygon(0 0,21px 0,21px 3px,18px 3px,18px 6px,15px 6px,15px 9px,12px 9px,12px 12px,9px 12px,9px 15px,6px 15px,6px 18px,3px 18px,3px 21px,0 21px); }}
.hero .rift .hello .tail::before {{ inset:-3px; z-index:-2; background:#16203B; clip-path:polygon(0 0,27px 0,27px 9px,24px 9px,24px 12px,21px 12px,21px 15px,18px 15px,18px 18px,15px 18px,15px 21px,12px 21px,12px 24px,9px 24px,9px 27px,0 27px); }}
.hero .rift .hello .m1, .hero .rift .hello .m2 {{ grid-area:1/1; }}
.hero .rift .hello .m1 {{ width:360px; animation:m1 {INTRO_T}s ease forwards; }}
.hero .rift .hello .m2 {{ align-self:center; display:flex; align-items:center; gap:14px; white-space:nowrap; opacity:0; animation:m2 {INTRO_T}s ease forwards; }}
@keyframes m1 {{ 0%,57% {{ opacity:1; transform:none; }} 60%,100% {{ opacity:0; transform:translateY(-6px); }} }}
@keyframes m2 {{ 0%,59% {{ opacity:0; transform:translateY(6px); }} 62%,100% {{ opacity:1; transform:none; }} }}
.hero .rift .hello .hi {{ font-weight:800; }}
/* "Mission 1" is a small copy of the mission 1 card on the roadmap */
.hero .rift .hello .mm {{ flex:1; position:relative; isolation:isolate; margin:-3px 0 3px; padding:9px 12px 10px; text-align:center;
  font:600 20px/1.2 var(--pixel); font-variant-ligatures:none; letter-spacing:0; color:#16203B; }}
.hero .rift .hello .mm small {{ display:block; font:400 11px/14px var(--pixel-small); color:#8A90A0; }}
.hero .rift .hello .mm::before, .hero .rift .hello .mm::after, .hero .rift .hello .mm b {{ content:""; position:absolute; inset:0; z-index:-1;
  background:#16203B; clip-path:{PIX_CORNERS}; }}
.hero .rift .hello .mm::after {{ inset:3px; background:#fff; }}
.hero .rift .hello .mm b {{ z-index:-2; background:rgba(22,32,59,.26); transform:translate(0,6px); }}
@keyframes hello {{ 0.0%,31.5% {{ opacity:0; transform:scale(.4) translateY(10px); }} 35.1% {{ opacity:1; transform:none; }}
  82.8% {{ opacity:1; transform:none; }} 86.4%,100.0% {{ opacity:0; transform:scale(.85) translateY(6px); }} }}
"""
