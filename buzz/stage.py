"""THE STAGE: how long each scene of Buzz's show takes, and where everything stands."""

from buzz.drawings import MOON_HORN, MOON_SEAT, MOON_TIP

INTRO_T = 15.4     # seconds the opening rift-and-hello takes (unhurried, with a long hello)
HOP_T = 225.0                   # one full loop: the launch in the first ~15s, then he just hangs around
# the mirror scene: he slips off the heading, a black hole on the left pulls him in, a mirror throws him back
BH = (10, 330)                  # the black hole's centre, in heading coordinates
MW, MH = 124, 214               # the mirror: a free-standing oval mirror on two posts (a cheval mirror)
M1 = (196, 430)                 # where the mirror appears (bottom centre), between him and the hole
M2, M2_S = (478, 366), 1.0      # where it drifts to: up the platform, ahead of him and to his right
LP, FS = 300, .82               # where he lands on the platform, and how small he is down there
# the platform runs away from us to the upper right: its back and front edges are straight lines that
# converge towards a vanishing point; it starts off-screen at the lower left
PLAT_X = (-180, 800)
PLAT_BACK = lambda x: 560 - .3291 * (x + 180)   # noqa: E731
PLAT_FRONT = lambda x: 640 - .3797 * (x + 180)  # noqa: E731


def plat_xy(u: float, v: float):
    """A point on the platform's top: u from its near end (0) to its far end (1), v from back (0) to front (1)."""
    x = PLAT_X[0] + (PLAT_X[1] - PLAT_X[0]) * u
    return x, PLAT_BACK(x) + (PLAT_FRONT(x) - PLAT_BACK(x)) * v


def plat_uv(x: float, y: float):
    u = (x - PLAT_X[0]) / (PLAT_X[1] - PLAT_X[0])
    return u, (y - PLAT_BACK(x)) / (PLAT_FRONT(x) - PLAT_BACK(x))


def plat_th(u: float) -> float:
    return 34 * (1 - .65 * u)                     # the slab's thickness, thinner into the distance


PY = round(plat_xy(plat_uv(LP, 0)[0], .55)[1])  # his feet: a bit in front of the middle of the floor
PLAT_BOX = (-180, 226, 1000, 470)               # the platform drawing's box: left, top, width, height
CARD_T, DUEL_T = 14.0, 29.5
BW = 72                         # astronaut sprite box (24x24 pixels of 3px); his feet are 6px above its bottom
SLOW = 1.3                      # he cruises: every hop takes this much longer than a snappy one
LAD_X, LAD_Y0, LAD_Y1 = 470, 14, 292      # a long ladder, straight down beside the 't' of 'first', past the text
MOON_S = 108                              # the DreamWorks-style pixel moon hanging on its string below the ladder
MOON_L = LAD_X - MOON_HORN[0] * 3 - 1     # the string is tied to the tip of its upper horn
MOON_TOP = LAD_Y1 + 46 - MOON_HORN[1] * 3
HORN_Y = MOON_TOP + MOON_HORN[1] * 3
SEAT = (MOON_L + MOON_SEAT[0] * 3 + 1, MOON_TOP + MOON_SEAT[1] * 3)   # where he sits, low in the curve
TIP = (MOON_L + MOON_TIP[0] * 3 + 1, MOON_TOP + MOON_TIP[1] * 3)     # the lower horn's tip, where he catches himself
# letters he can stand on, in "Launch your first": centre x -> (letter index, top of the letter)
SPOT = {15: (0, 9), 81: (2, 22), 185: (5, 9), 264: (8, 21), 327: (10, 22), 357: (12, 9), 392: (14, 22),
        417: (15, 21), 443: (16, 14)}
STEPS_XY = [(462, 8), (480, -6), (498, -20), (516, -34)]          # 3D stair treads: front-left x, top
STEP_W, DEP = 18, (8, -6)                                          # tread width, depth offset (towards top right)
PAD = (534, 600, -48)                                              # launch pad block: from x, to x, top
RK_S = 60                       # pixel rocket sprite box (20x20 pixels of 3px); body is 45px tall
IMP = (700, -46)                 # where the shooting star hits, in heading coordinates (out in the star field)
FLY_T = 8.5                      # the rocket's lazy loop, from lift-off to a hover
PULL_T = 2.2                     # being pulled up the tractor beam
ABDUCT_T = FLY_T + 2.6 + 1.1 + PULL_T + 3.2   # lift-off until the warship has gone again
HOV_X, HOV_Y = 633, 37           # where it hovers, relative to the pad: the corner right of the Launch card
PULL_DY = 72                     # how far the beam lifts it, up into the hull
RK_X, RK_Y = 582, -67           # where the rocket stands (its base), up on its launch stand above the pad
STAND_Y = -51                   # the pad's top surface
FLY = [(0, 0), (0, -70), (100, -170), (300, -250)]   # flight: straight up off the pad, then away north-east
