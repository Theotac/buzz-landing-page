"""HOW BIG, WHERE, WHICH COLOUR: the measurements that the pages share."""

from buzz.drawings import path_node_rects, trail_rocket_uri
from looks.ripple import PX as RIP_PX
from missions.words import STEPS

CARD_H = 650  # the big card and the rail share this height so the connector lines up

# Start page: a launch path. The rocket climbs a dashed trail from Spark (bottom) to Launch (top).
NAVY, MINT, MINT_DARK = "#16203B", "#68DCAF", "#227E65"
MAP_W, MAP_H = 1200, 726
TRAIL_X = 880                    # the trail runs straight up here
STAR_L, STAR_R = 380, MAP_W + 120          # the star field runs from under "rst" to past the right edge
PAD_Y, TOP_Y = 700, 62           # launch pad at the bottom, end of the trail at the top
STOP_W, STOP_H = 212, 84
# the rippling background around a card, in drawn pixels: 20 of them (40px) on every side
RIP_W, RIP_H = STOP_W // RIP_PX + 40, STOP_H // RIP_PX + 40
# a box with stepped pixel corners
PIX_CORNERS = ("polygon(9px 0,calc(100% - 9px) 0,calc(100% - 9px) 3px,calc(100% - 3px) 3px,calc(100% - 3px) 9px,100% 9px,"
               "100% calc(100% - 9px),calc(100% - 3px) calc(100% - 9px),calc(100% - 3px) calc(100% - 3px),"
               "calc(100% - 9px) calc(100% - 3px),calc(100% - 9px) 100%,9px 100%,9px calc(100% - 3px),3px calc(100% - 3px),"
               "3px calc(100% - 9px),0 calc(100% - 9px),0 9px,3px 9px,3px 3px,9px 3px)")
TICK_URI = trail_rocket_uri("tick")
NODE_URI, NODE_ON_URI = ("data:image/svg+xml;utf8," + (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 15 15' shape-rendering='crispEdges'>"
    + path_node_rects(7, 7, fill_, line_) + "</svg>").replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
    for fill_, line_ in (("#FFFFFF", "#B4B7C4"), (MINT, MINT_DARK)))
NODE_Y = [676 - i * 91 for i in range(7)]  # one node per stop, bottom to top
# Cards alternate right/left of the trail, starting on the right.
STOPS = [(TRAIL_X + 44 + STOP_W // 2 if i % 2 == 0 else TRAIL_X - 44 - STOP_W // 2, y) for i, y in enumerate(NODE_Y)]

FLY_S = 0.9  # seconds the rocket takes to fly between stops on the overview
CHIP_H = 44
LOOP_S = 1.6  # seconds for the rail rocket's loop between cards
RR_W, RR_H = 38, 24  # the small rocket on the exercise screen's connector
CHIP_W = 172
CHIP_Y = [round(28 + i * (CARD_H - 56 - CHIP_H) / (len(STEPS) - 1)) for i in range(len(STEPS))]
