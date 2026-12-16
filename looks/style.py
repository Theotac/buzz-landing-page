"""HOW IT LOOKS: every colour, font, box, button and hover effect on the website (CSS)."""

import math
import random

from looks.ripple import FRAMES as RIP_N, PX as RIP_PX, ripple_strip
from looks.sizes import (
    CARD_H, CHIP_H, CHIP_W, CHIP_Y, LOOP_S, MAP_H, MAP_W, MINT, MINT_DARK, NAVY, NODE_ON_URI, NODE_URI,
    PIX_CORNERS, RIP_H, RIP_W, RR_H, RR_W, STOPS, STOP_H, STOP_W, TICK_URI)
from missions.words import STEPS
from settings import PIXEL_FONT, PIXEL_FONTS

RAIN_W, RAIN_H = STOP_W + 72, STOP_H + 132      # the patch around a card where the diamonds fall


def _stairs(rx: float, ry: float, n: int = 9) -> str:
    """An oval with a staircase edge, as a clip-path (radii in % of the box), so the ripple opens in blocks."""
    quarter = []
    for k in range(n):
        a, b = (math.pi / 2 * (k + j) / n for j in (0, 1))
        quarter += [(math.cos(a), math.sin(a)), (math.cos(a), math.sin(b))]
    pts = quarter + [(-x, y) for x, y in quarter[::-1]] + [(-x, -y) for x, y in quarter] + [(x, -y) for x, y in quarter[::-1]]
    return "polygon(" + ",".join(f"{50 + x * rx:.1f}% {50 + y * ry:.1f}%" for x, y in pts) + ")"


def _rain_uri(seed: int) -> str:
    """A tile of little pixel diamonds on their way down, each with a tail that fades out above it."""
    rnd = random.Random(seed)
    cols = rnd.sample(range(RAIN_W // 12), 6)
    out = ""
    for k, c in enumerate(cols):
        x, y = c * 12 + 6, round((k + rnd.uniform(.1, .7)) * RAIN_H / 6)
        for n, (ink, op) in enumerate([(NAVY, 1), (MINT, .95), (MINT, .6), (MINT, .3), (MINT, .12)]):
            cy = y - n * 11
            for yy in (cy, cy + RAIN_H):                        # a tail that leaves at the top comes back at the bottom
                out += f"<path d='M{x} {yy - 5}l3.5 5l-3.5 5l-3.5-5z' fill='{ink}' fill-opacity='{op}'/>"
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{RAIN_W}' height='{RAIN_H}'>{out}</svg>"
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


def _hover_css() -> str:
    """Overview: the background around a card starts to ripple and diamonds fall past it; leaving lets it close up again, outside first.
    Exercise list: the card just pops out towards you."""
    css = []
    for i in range(len(STEPS)):
        on = f".st-key-map:has(.st-key-stop{i} button:is(:hover,:focus-visible))"
        css.append(f"{on} .wave.c{i}{{animation-play-state:running;clip-path:{_stairs(72, 72)};opacity:1;"
                   "transition:clip-path 2.2s cubic-bezier(.12,.6,.25,1),opacity .2s}"
                   f"{on} .rain.c{i}{{opacity:1;transition:opacity .35s ease-out}}{on} .rain.c{i} i{{animation-play-state:running}}"
                   f"{on} .stop.s{i}{{--line:{NAVY};--face:#fff;animation:slam .9s ease-out both}}"
                   f"{on} .stop.s{i} .sh{{transform:translate(0,3px)}}{on} .stop.s{i} .t{{color:{NAVY}}}")
        on = f".st-key-rail:has(.st-key-chip{i} button:is(:hover,:focus-visible))"
        css.append(f"{on} .chip.c{i}{{--line:{NAVY};--face:#fff;--drop:rgba(22,32,59,.2);color:{NAVY};transform:translate(-6px,-3px)}}"
                   f"{on} .chip.c{i} .sh{{transform:translate(3px,9px)}}")
    return "".join(css)


HOVER_CSS = _hover_css()


def page_style(view: str) -> str:
    """The style sheet. `view` is the page you're on: "map" (overview) or "card" (exercises)."""
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&family=Pixelify+Sans:wght@400;500;600;700&family=Silkscreen&family=Inter:wght@400;600;700&family=Nunito:wght@700;900&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap');
@font-face {{ font-family:'Geist Pixel'; font-weight:100 900; font-display:swap;
  src:url('https://cdn.jsdelivr.net/npm/geist@1.10.0/dist/fonts/geist-pixel/GeistPixel-Square.woff2') format('woff2'); }}
/* Geist Pixel's plain 0, without the slash */
:is(.stop, .chip, .goal, .hello .mm), :is(.stop, .chip, .goal, .hello .mm) * {{ font-feature-settings:'ss09' !important; }}
:root {{ --pixel:{PIXEL_FONTS[PIXEL_FONT][0]},'Plus Jakarta Sans',system-ui,sans-serif; --pixel-small:{PIXEL_FONTS[PIXEL_FONT][1]},'Plus Jakarta Sans',system-ui,sans-serif; }}

#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"] {{ display: none !important; }}

.stApp {{
  background:
    radial-gradient(1200px 600px at 30% -10%, #FFFFFF 0%, rgba(255,255,255,0) 60%),
    #EFEDE8;
  font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  color: #1C1B19;
}}
.block-container {{ max-width: 1640px; padding: 0 3rem 1.5rem 3rem; }}

/* top bar */
.topbar {{ display:flex; align-items:baseline; justify-content:space-between; margin: 0 0 1.8rem 0; }}
.brand {{ font-weight:600; letter-spacing:-0.01em; font-size: 15px; }}
.brand {{ color:{NAVY}; font-size:16px; font-weight:700; }}
.brand span {{ color:#8A857C; font-weight:400; margin-left:.5rem; }}

/* the big card */
.st-key-card {{
  height: {CARD_H}px !important; min-height: {CARD_H}px; max-height: {CARD_H}px;
  box-sizing: border-box; flex: none !important;
  overflow-y: auto;
  scrollbar-width: none;
  background: #FFFFFF;
  border-radius: 26px;
  padding: 44px 52px 36px 52px;
  border: 1px solid rgba(0,0,0,0.04);
  box-shadow:
    0 1px 0 rgba(255,255,255,0.9) inset,
    0 1px 2px rgba(28,27,25,0.046),
    0 4px 8px rgba(28,27,25,0.046),
    0 16px 32px rgba(28,27,25,0.08),
    0 40px 80px rgba(28,27,25,0.092);
  gap: 0.75rem;
}}
.st-key-card::-webkit-scrollbar {{ display:none; }}

.eyebrow {{ font-size:12px; letter-spacing:.14em; text-transform:uppercase; color:#8A857C; font-weight:500; }}
.title {{ font-family:'Plus Jakarta Sans', system-ui, sans-serif; font-size:40px; font-weight:700; line-height:1.1; letter-spacing:-0.035em; margin:0 0 16px 0; }}
.why {{ color:#5F5A52; font-size:15.5px; line-height:1.55; max-width: 560px; margin-bottom: .6rem; }}
.lbl {{ font-size:13px; font-weight:600; color:#8A857C; margin:.5rem 0 -.25rem 0; }}

/* inputs */
.stApp button, .stApp button p, .stApp input, .stApp textarea {{ font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important; }}
.st-key-card input, .st-key-card textarea {{
  background:#FAF9F7 !important; border-radius:12px !important; font-size:15px !important;
}}
.st-key-card [data-baseweb="input"], .st-key-card [data-baseweb="textarea"] {{
  border-radius:12px !important; border:1px solid #E7E3DC !important; background:#FAF9F7 !important;
}}
.st-key-card [data-baseweb="input"]:focus-within, .st-key-card [data-baseweb="textarea"]:focus-within {{
  border-color:#1C1B19 !important;
}}

/* pills: white, selected = ink */
.st-key-card button[kind^="pills"] {{ background:#FFFFFF; border:1px solid #E2DED6; color:#3A3731; }}
.st-key-card button[kind^="pills"]:hover {{ border-color:#1C1B19; color:#1C1B19; }}
.st-key-card button[kind*="Active"] {{ background:#1C1B19 !important; border-color:#1C1B19 !important; color:#FFFFFF !important; }}
.st-key-card button[kind*="Active"] p {{ color:#FFFFFF !important; }}

/* buttons: every one gives a little physical press */
.stApp button {{ transition: transform .09s ease, box-shadow .12s ease, background .15s ease, border-color .15s ease !important; }}
.stApp button:active {{ transform: translateY(1px) scale(.97); }}
.stButton button:active {{ transform: scale(.96); }}
.st-key-card button[kind^="pills"]:active {{ transform: scale(.94); }}
.st-key-example button, .st-key-example button:active,
[class*="st-key-nav_"] button, [class*="st-key-nav_"] button:active {{ box-shadow:none !important; }}
/* invisible overlay buttons press the thing they sit on */
{''.join(f'.st-key-rail:has(.st-key-chip{i} button:active) .chip.c{i} {{ transform:scale(.96); }}' for i in range(len(STEPS)))}
{''.join(f'.st-key-map:has(.st-key-stop{i} button:active) .stop.s{i} {{ transform:translate(-50%,-50%) scale(.95); }}' for i in range(len(STEPS)))}
.st-key-cardnext button:active, [class*="st-key-chip"] button:active, [class*="st-key-stop"] button:active {{ transform:none; }}

/* buttons */
.stButton button {{
  border-radius: 999px; padding: .5rem 1.3rem; font-weight:500; font-size:14px;
  border:1px solid #E2DED6; background:#FFFFFF; color:#1C1B19; box-shadow:none;
}}
.stButton button:hover {{ border-color:#1C1B19; color:#1C1B19; }}
.stButton button[kind="primary"] {{ background:#1C1B19; border-color:#1C1B19; color:#fff; }}
.stButton button[kind="primary"]:hover {{ background:#000; color:#fff; }}
/* card buttons, like learneai.com's pills: navy at rest, mint on hover */
.st-key-nav {{ margin-top:16px; }}
.st-key-nav .stButton button {{ padding:.55rem 1.6rem; min-height:44px; font-size:15px; font-weight:700; letter-spacing:-0.01em;
  border:1.5px solid #DCD8D0; background:#fff; color:{NAVY}; box-shadow:none !important;
  transition: background .2s ease, border-color .2s ease, color .2s ease, transform .09s ease !important; }}
.st-key-nav .stButton button p {{ font-size:15px; font-weight:700; color:inherit !important; }}
.st-key-nav .stButton button[kind="primary"] {{ background:{NAVY}; border-color:{NAVY}; color:#fff; }}
.st-key-nav .stButton button:hover, .st-key-nav .stButton button[kind="primary"]:hover {{
  background:{MINT}; border-color:{MINT}; color:{NAVY}; }}
.st-key-nav .stButton button:active {{ transform:scale(.96); }}
.st-key-nav .st-key-example button, .st-key-nav .st-key-example button:hover {{ background:transparent; border:none; padding:0;
  font-size:13px; font-weight:500; }}
.st-key-nav .st-key-example button p {{ font-size:13px; font-weight:500; color:#8A857C !important; }}
.st-key-nav .st-key-example button:hover p {{ color:{NAVY} !important; }}
.st-key-example {{ margin-left:auto; }}
.st-key-example button {{ border:none; background:transparent; color:#8A857C; padding:0; font-size:13px; }}
.st-key-example button:hover {{ color:#1C1B19; background:transparent; }}

/* rail */
.rail {{ position:relative; height:{CARD_H}px; margin-left:-2rem; }}
.rail .wire {{ position:absolute; left:0; right:{CHIP_W + 6 + RR_W + 4}px; top:0; height:{CARD_H}px;
  background-repeat:no-repeat; background-size:100% 100%; }}
.rail .dot {{ position:absolute; width:10px; height:10px; margin:-5px 0 0 -5px; background:{MINT}; }}
.rail .rr {{ position:absolute; right:{CHIP_W + 6 + 4}px; width:{RR_W}px; height:{RR_H}px; margin-top:-{RR_H // 2}px;
  background-size:100% 100%; opacity:.9; }}
@keyframes cruise {{ 0%,100% {{ transform:translateX(0); }} 50% {{ transform:translateX(3px); }} }}
/* the small mission cards: the same pixel boxes as on the overview */
.chip {{
  --line:#CFCCC5; --face:#F8F7F4; --drop:rgba(22,32,59,.12);
  position:absolute; right:0; width:{CHIP_W}px; box-sizing:border-box; height:{CHIP_H}px; isolation:isolate;
  display:flex; align-items:center; gap:9px; padding:0 14px 1px; color:#666C7E;
  font:500 16px/1 var(--pixel); transition:transform .28s cubic-bezier(.3,1.5,.5,1);
}}
.chip::before, .chip::after {{ content:""; position:absolute; z-index:-1; clip-path:{PIX_CORNERS}; }}
.chip::before {{ inset:0; background:var(--line); }}
.chip::after {{ inset:3px; background:var(--face); }}
.chip .sh {{ transition:transform .28s cubic-bezier(.3,1.5,.5,1); position:absolute; z-index:-2; inset:0; transform:translate(0,6px); background:var(--drop); clip-path:{PIX_CORNERS}; }}
.chip .n {{ font:400 11px/1 var(--pixel-small); color:#8A90A0; }}
.chip .s {{ margin-left:auto; display:flex; align-items:center; }}
.chip .s .ok {{ width:15px; height:15px; background:url("{TICK_URI}") center/100% 100% no-repeat; }}
.chip .s .on {{ width:9px; height:9px; background:{MINT}; box-shadow:inset -3px -3px 0 #3FB98B; }}
.chip.done {{ --face:#FFFFFF; color:{NAVY}; }}
.chip.active {{ --line:{NAVY}; --face:#FFFFFF; --drop:rgba(22,32,59,.24); color:{NAVY}; font-weight:600;
  width:{CHIP_W + 6}px; height:{CHIP_H + 6}px; margin:-3px -3px 0 0; }}
/* the path between them: square dashes with a shaded side, and a pixel waypoint */
.rail .leg {{ position:absolute; right:{CHIP_W // 2 - 3}px; width:6px; background:linear-gradient(90deg,#CFD1D9 50%,#B4B7C4 50%);
  -webkit-mask:repeating-linear-gradient(180deg,#000 0 6px,transparent 6px 9px); mask:repeating-linear-gradient(180deg,#000 0 6px,transparent 6px 9px); }}
.rail .leg.flown {{ background:linear-gradient(90deg,{MINT} 50%,#3FB98B 50%); }}
.rail .leg.new {{ animation:legdraw .7s steps(5) backwards; }}
@keyframes legdraw {{ from {{ clip-path:inset(0 0 100% 0); }} to {{ clip-path:inset(0); }} }}
.chip, .stop .t, .goal {{ font-variant-ligatures:none; }}
.rail .wp {{ position:absolute; right:{CHIP_W // 2 - 7}px; width:15px; height:15px; margin-top:-7px; background:url("{NODE_URI}") center/100% 100% no-repeat; }}
.rail .wp.flown {{ background-image:url("{NODE_ON_URI}"); }}
.rail .wp.new {{ animation:wppop .4s steps(4) backwards; }}
@keyframes wppop {{ from {{ transform:scale(0); }} 70% {{ transform:scale(1.4); }} to {{ transform:none; }} }}
.railfoot {{ position:absolute; width:{CHIP_W}px; right:0; bottom:-34px; font-size:12px; color:#8A857C; }}
.bar {{ height:3px; border-radius:3px; background:#E2DED6; margin-top:6px; overflow:hidden; width:100%; max-width:150px; }}
.bar i {{ display:block; height:100%; background:{MINT}; }}

/* Prezi-style zoom between the overview and a single exercise */
@keyframes zoomIn  {{ from {{ transform: scale(.9); opacity:0; }} to {{ transform:none; opacity:1; }} }}
@keyframes zoomOut {{ from {{ transform: scale(1.08); opacity:0; }} to {{ transform:none; opacity:1; filter:none; }} }}
@keyframes fadeUp  {{ from {{ transform: translateY(14px); opacity:0; }} to {{ transform:none; opacity:1; }} }}
.st-key-card {{ animation: zoomIn .65s cubic-bezier(.16,.84,.24,1) backwards; }}
.st-key-rail {{ animation: fadeUp .6s .25s ease backwards; }}
.st-key-map  {{ animation: zoomOut .75s cubic-bezier(.16,.84,.24,1) backwards; }}

/* top bar with the overview button */
.st-key-banner, .st-key-top {{ width:100vw !important; max-width:none !important; flex:none !important;
  margin-left:calc(50% - 50vw); box-sizing:border-box; }}
.st-key-banner > div {{ flex:0 0 auto !important; width:auto !important; }}
.st-key-top {{ margin-top:-1rem; }}
.st-key-banner {{ background:{NAVY}; padding:10px 3rem; justify-content:center; gap:22px !important; }}
.st-key-banner .bt {{ color:#fff; font-size:16px; font-weight:600; letter-spacing:-0.01em; white-space:nowrap; }}
.st-key-banner .bt span {{ background-repeat:no-repeat; background-position:0 100%; background-size:100% 6px; padding-bottom:3px; }}
.st-key-banner_go button {{ background:{MINT} !important; border:none !important; border-radius:999px !important;
  padding:.35rem 1.1rem !important; box-shadow:none !important; min-height:0; }}
.st-key-banner_go button p {{ color:{NAVY} !important; font-weight:700 !important; font-size:15px !important; }}
.st-key-banner_go button:hover {{ filter:brightness(1.05); transform:translateY(-1px); }}
.st-key-banner_go button:active {{ transform:translateY(1px) scale(.97); }}
.st-key-banner .left {{ display:flex; align-items:center; gap:10px; color:#fff; font-size:15px; font-weight:500; white-space:nowrap; }}
.st-key-banner .left b {{ background:#fff; color:{NAVY}; border-radius:8px; min-width:34px; height:34px; display:inline-flex;
  align-items:center; justify-content:center; font-size:18px; font-weight:800; }}
.st-key-top {{ background:#FFFFFF; padding:14px 3rem; margin-bottom:1.4rem; box-shadow:0 1px 0 rgba(20,27,52,.06), 0 6px 18px rgba(20,27,52,.04); }}
.st-key-top .topbar {{ margin:0; }}
/* top-right nav, like learneai.com: navy text links, rounded mint underline on the current one */
.st-key-navlinks {{ margin-left:auto; gap:2.2rem !important; width:auto !important; flex:none; }}
[class*="st-key-nav_"] button {{ position:relative; border:none !important; background:transparent !important;
  padding:2px 0 8px 0 !important; min-height:0; border-radius:0; color:{NAVY} !important; }}
[class*="st-key-nav_"] button p {{ font-size:16px !important; font-weight:500 !important; color:{NAVY} !important; letter-spacing:-0.01em; }}
[class*="st-key-nav_"] button::after {{ content:""; position:absolute; left:0; right:0; bottom:0; height:3px;
  border-radius:3px; background:{MINT}; transform:scaleX(0); transform-origin:left; transition:transform .25s ease; }}
[class*="st-key-nav_"] button:hover::after {{ transform:scaleX(.35); }}
.st-key-nav_{'map' if view == 'map' else 'card'} button::after {{ transform:scaleX(1) !important; }}
[class*="st-key-nav_"] button:active {{ transform:translateY(1px); }}

/* the intro's blur and the dark of the episodes reach past the page: cut them at its edge, so nothing scrolls */
[data-testid="stMainBlockContainer"]:has(.st-key-map) {{ min-height:100vh; overflow-x:visible; overflow-y:clip; }}
.stMain:has(.st-key-map) {{ overflow-x:hidden; }}
/* start page: a launch path */
.st-key-map {{ position:relative; height:{MAP_H}px; width:{MAP_W}px !important; margin:0 auto; flex:none; gap:0; }}
.mapart {{ position:relative; height:{MAP_H}px; }}
.mapart .trail {{ position:absolute; inset:0; background-repeat:no-repeat; background-size:{MAP_W}px {MAP_H}px; }}
.hero {{ position:absolute; left:0; top:160px; width:520px; color:{NAVY}; }}
.hero h1 {{ font-family:'Plus Jakarta Sans', system-ui, sans-serif; font-weight:800; font-size:62px; line-height:1;
  letter-spacing:-0.045em; margin:0 0 22px 0; color:{NAVY}; padding:0; }}
.hero h1 .swoosh {{ background-repeat:no-repeat; background-position:0 92%; background-size:100% 16px; padding-bottom:4px; }}
.hero p {{ font-size:17px; line-height:1.55; color:#4B5163; max-width:430px; margin:0 0 26px 0; }}
.hero .meta {{ font-size:13px; color:#6B7183; }}
.hero .meta b {{ color:{NAVY}; font-weight:600; }}
.hero .meter {{ width:220px; height:4px; border-radius:4px; background:#E4E6EC; margin-top:8px; overflow:hidden; }}
.hero .meter i {{ display:block; height:100%; background:{MINT}; border-radius:4px; }}
/* pixel cards: stepped corners, a chunky pixel outline and a hard pixel shadow */
.stop {{
  --line:#C6C3BC; --face:#FFFFFF; --drop:rgba(22,32,59,.16);
  position:absolute; transform:translate(-50%,-50%); width:{STOP_W}px; height:{STOP_H}px; box-sizing:border-box; padding:12px 14px 0 15px; border-radius:9px;
}}
.stop::before, .stop::after {{ content:""; position:absolute; z-index:-1; clip-path:{PIX_CORNERS}; }}
.stop::before {{ inset:0; background:var(--line); filter:none; }}
.stop::after {{ inset:3px; background:var(--face); }}
.stop .sh {{ position:absolute; z-index:-2; inset:0; transform:translate(0,6px); background:var(--drop); clip-path:{PIX_CORNERS}; }}
.stop .t {{ font-family:var(--pixel); }}
.stop .n {{ font-family:var(--pixel-small); font-size:12px; line-height:15px; color:#8A90A0; letter-spacing:.04em; display:flex; justify-content:space-between; }}
.stop .n i {{ font-style:normal; width:15px; height:12px; background:url("{TICK_URI}") center/100% 100% no-repeat; }}
.stop .t {{ font-size:19px; line-height:1.2; font-weight:600; margin-top:2px; color:{NAVY}; }}
.stop .d {{ font-size:12px; letter-spacing:-.02em; line-height:1.4; color:#666C7E; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.stop.here {{ --line:{NAVY}; --drop:rgba(22,32,59,.26); }}
.stop.fresh {{ --face:#F8F7F4; }}
.stop.fresh .t {{ color:#666C7E; }}
/* hover: the card knocks on the page, and the background ripples away from it and breaks into pixels */
.wave {{ position:absolute; width:{RIP_W * RIP_PX}px; height:{RIP_H * RIP_PX}px; transform:translate(-50%,-50%); pointer-events:none;
  background:url({ripple_strip(RIP_W, RIP_H, STOP_W // RIP_PX, STOP_H // RIP_PX)}) 0 0/{RIP_W * RIP_PX * RIP_N}px 100% no-repeat; image-rendering:pixelated;
  clip-path:{_stairs(50, 42)}; opacity:0; transition:clip-path 1.1s ease-in-out,opacity .5s .6s;
  animation:bgwave 4.8s steps({RIP_N}) infinite paused; }}
/* diamonds falling past the card, in two layers that each fall at their own pace */
.rain {{ position:absolute; width:{RAIN_W}px; height:{RAIN_H}px; transform:translate(-50%,-50%); overflow:hidden; pointer-events:none;
  opacity:0; transition:opacity .9s ease-in;
  -webkit-mask:linear-gradient(transparent,#000 28%,#000 78%,transparent); mask:linear-gradient(transparent,#000 28%,#000 78%,transparent); }}
.rain i {{ position:absolute; left:0; top:-{RAIN_H}px; width:100%; height:{RAIN_H * 2}px; background:url("{_rain_uri(3)}"); animation:rain 7s linear infinite paused; }}
.rain i:nth-child(2) {{ background-image:url("{_rain_uri(8)}"); animation-duration:9.5s; }}
@keyframes rain {{ to {{ transform:translateY({RAIN_H}px); }} }}
@keyframes bgwave {{ to {{ background-position-x:-{RIP_W * RIP_PX * RIP_N}px; }} }}
.wave.alt {{ background-image:url({ripple_strip(RIP_W, RIP_H, STOP_W // RIP_PX, STOP_H // RIP_PX, 11)}); }}
.wave.flip {{ transform:translate(-50%,-50%) scaleX(-1); }}
{HOVER_CSS}
@keyframes slam {{ 0% {{ translate:0 0; }} 35% {{ translate:0 -3px; }} 70% {{ translate:0 4px; }} 100% {{ translate:0 3px; }} }}
@media (prefers-reduced-motion:reduce) {{ .stop, .chip, .rocket i, .star, .goal em i {{ animation:none !important; }} .wave {{ animation:none !important; transition:none !important; }} }}
.mra {{ position:absolute; width:0; height:0; z-index:4; pointer-events:none; }}
.rocket {{ position:absolute; left:0; top:0; width:36px; height:60px; transform:translate(-50%,-50%); background-size:100% 100%;
  animation: ready 4.5s ease-in-out infinite; transform-origin:50% 70%; }}
.rocket i {{ position:absolute; inset:0; background-size:100% 100%; animation:flick .36s step-end infinite; }}
.rocket i + i {{ animation-delay:-.18s; }}
@keyframes flick {{ 0% {{ opacity:1; }} 50%,100% {{ opacity:0; }} }}
/* at rest: the little "ready" wiggle from learneai.com's rocket */
@keyframes ready {{ 0%,62%,100% {{ rotate:none; }} 70% {{ rotate:-4deg; }} 78% {{ rotate:4deg; }} 86% {{ rotate:-2deg; }} }}
/* flying to a stop: along a curved path (set inline), nose first */
.rocket.flying {{ transform:none; offset-rotate:auto 90deg; offset-anchor:50% 50%;
  animation: mapfly 1.6s cubic-bezier(.45,.05,.3,1) both; }}
@keyframes mapfly {{ 0% {{ offset-distance:0%; scale:1; }} 50% {{ scale:1.18; }} 100% {{ offset-distance:100%; scale:1; }} }}
.map-trail {{ position:absolute; pointer-events:none; background-size:100% 100%; z-index:3; animation: trailfade 2.6s ease both; }}
.star {{ position:absolute; transform:translate(-50%,-50%); animation:twinkpx 3.2s step-end infinite; }}
@keyframes twinkpx {{ 0% {{ opacity:1; }} 60% {{ opacity:.35; }} 80% {{ opacity:1; }} }}
/* the finish line: a pixel sign with your page on it, on air */
.goal {{ position:absolute; z-index:0; transform:translate(-50%,-50%); height:42px; padding:0 13px 0 15px; display:flex; align-items:center; gap:10px;
  white-space:nowrap; color:#fff; font:600 17px/1 var(--pixel); }}
.goal::before, .goal > b {{ content:""; position:absolute; inset:0; z-index:-1; background:{NAVY}; clip-path:{PIX_CORNERS}; }}
.goal > b {{ z-index:-2; transform:translateY(6px); background:rgba(22,32,59,.22); }}
.goal img {{ width:30px; height:24px; }}
.goal em {{ font-style:normal; display:flex; align-items:center; gap:6px; background:{MINT}; color:{NAVY}; padding:4px 7px 5px; font-size:15px; text-transform:uppercase;
  clip-path:polygon(3px 0,calc(100% - 3px) 0,calc(100% - 3px) 3px,100% 3px,100% calc(100% - 3px),calc(100% - 3px) calc(100% - 3px),calc(100% - 3px) 100%,3px 100%,3px calc(100% - 3px),0 calc(100% - 3px),0 3px,3px 3px); }}
.goal em i {{ width:6px; height:6px; background:#E5533D; animation:onair 1.6s step-end infinite; }}
@keyframes onair {{ 0% {{ opacity:1; }} 60%,100% {{ opacity:.2; }} }}
.goal.won::before {{ background:{MINT_DARK}; }}
.st-key-map [class*="st-key-stop"] {{ position:absolute; transform:translate(-50%,-50%); width:{STOP_W}px !important; z-index:3; }}
.st-key-map [class*="st-key-stop"] > div, .st-key-map [class*="st-key-stop"] .stButton {{ width:100% !important; }}
.st-key-map [class*="st-key-stop"] button {{ width:100%; height:{STOP_H}px; opacity:0; cursor:pointer; }}
{''.join(f'.st-key-stop{i} {{ left:{x}px; top:{y}px; }}' for i, (x, y) in enumerate(STOPS))}

/* clickable rail: transparent buttons over the drawn cards */
.st-key-rail {{ position:relative; height:{CARD_H}px; gap:0; }}
.st-key-rail [class*="st-key-chip"] {{ position:absolute; left:auto; right:0; height:{CHIP_H}px; width:{CHIP_W}px !important; z-index:2; }}
.st-key-rail [class*="st-key-chip"] button {{ width:100%; height:{CHIP_H}px; min-height:0; opacity:0; cursor:pointer; padding:0; }}
{''.join(f'.st-key-chip{i} {{ top:{y:.0f}px; }}' for i, y in enumerate(CHIP_Y))}

/* clickable card: an invisible button fills the card; content lets clicks fall through
   except on real controls */
.st-key-card {{ position:relative; transition: transform .25s ease, box-shadow .25s ease; }}
.st-key-cardnext {{ position:absolute !important; inset:0; z-index:0; width:100% !important; height:100%; }}
.st-key-cardnext > div, .st-key-cardnext .stButton, .st-key-cardnext [data-testid="stTooltipHoverTarget"] {{ width:100% !important; height:100%; }}
[class*="st-key-chip"] > div, [class*="st-key-chip"] .stButton {{ width:100% !important; }}
.st-key-cardnext button {{ width:100%; height:100%; opacity:0; cursor:pointer; border-radius:26px; }}
.st-key-card > div:not(.st-key-cardnext) {{ pointer-events:none; position:relative; z-index:1; }}
.st-key-card input, .st-key-card textarea, .st-key-card button, .st-key-card label,
.st-key-card [data-baseweb="input"], .st-key-card [data-baseweb="textarea"] {{ pointer-events:auto; }}


/* choice tiles: drawn card + invisible button on top */
[class*="st-key-tile_"] {{ position:relative; gap:0 !important; }}
[class*="st-key-tile_"] [class*="st-key-tb_"] {{ position:absolute !important; inset:0; z-index:2; width:100% !important; height:100%; }}
[class*="st-key-tb_"] > div, [class*="st-key-tb_"] .stButton {{ width:100% !important; height:100%; }}
[class*="st-key-tb_"] button {{ width:100%; height:100%; opacity:0; cursor:pointer; }}
.tile {{ position:relative; background:#FAF9F7; border:1.5px solid #ECE8E1; border-radius:14px; padding:12px 14px;
  transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease, background .15s ease; }}
.tile.prob {{ min-height:82px; box-sizing:border-box; }}
.tile.head {{ min-height:96px; box-sizing:border-box; }}
.tile.sm {{ padding:9px 14px; }}
.tile.wt {{ padding:6px; background:#fff; }}
.tile .tk {{ font-size:10.5px; font-weight:700; color:#A39E94; text-transform:uppercase; letter-spacing:.1em; }}
.tile .tt {{ font-size:15px; font-weight:600; color:{NAVY}; line-height:1.3; margin-top:2px; padding-right:18px; }}
.tile .ts {{ font-size:12.5px; color:#7A7569; margin-top:5px; line-height:1.35; }}
.tile.on {{ background:#fff; border-color:{NAVY}; box-shadow:0 8px 20px rgba(20,27,52,.10); }}
.tile.on::after {{ content:"✓"; position:absolute; top:-8px; right:-8px; width:22px; height:22px; border-radius:50%;
  background:{MINT}; color:{NAVY}; font-size:12px; font-weight:800; display:flex; align-items:center; justify-content:center;
  box-shadow:0 0 0 3px #fff; z-index:3; }}
.tile.on[data-n]::after {{ content:attr(data-n); }}
[class*="st-key-tile_"]:has(button:hover) .tile:not(.on) {{ border-color:#CFCAC0; background:#fff; transform:translateY(-2px);
  box-shadow:0 8px 18px rgba(28,27,25,.08); }}
[class*="st-key-tile_"]:has(button:active) .tile {{ transform:scale(.97); }}
.win {{ border-radius:10px; overflow:hidden; border:1px solid #E5E1DA; background:#fff; }}
.wbar {{ height:22px; display:flex; align-items:center; gap:5px; padding:0 9px; background:#F3F1ED; border-bottom:1px solid #E8E4DD; }}
.wbar i {{ width:7px; height:7px; border-radius:50%; background:#D9D5CE; display:block; }}
.wbar span {{ margin:0 auto; transform:translateX(-12px); font-size:10.5px; color:#8A857C; background:#fff; padding:1px 16px; border-radius:6px; }}
.wview {{ overflow:hidden; }}
.cap {{ display:flex; justify-content:space-between; align-items:baseline; font-size:13px; padding:6px 4px 0; }}
.cap b {{ color:{NAVY}; font-weight:700; }}
.cap span {{ color:#9A958C; font-size:12px; }}
.cap a {{ position:relative; z-index:3; pointer-events:auto; color:#8A857C; font-size:12px; text-decoration:none;
  border-bottom:1px solid transparent; transition:color .15s, border-color .15s; }}
.cap a:hover {{ color:{NAVY}; border-color:{MINT}; }}
.wview.shot {{ height:122px; }}
.wview.shot img {{ display:block; width:100%; height:100%; object-fit:cover; object-position:top center;
  transition: transform .5s ease; transform-origin:top center; }}
[class*="st-key-tile_insp"]:has(button:hover) .wview.shot img {{ transform:scale(1.04); }}

.vis {{ border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:30px; }}
.cap:not(.wrap) b {{ white-space:nowrap; flex:none; }}
.cap.wrap {{ display:block; min-height:36px; }}
.cap.wrap b {{ display:block; line-height:1.3; font-weight:600; }}
.cap span {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-left:10px; }}
.tt.row {{ display:flex; align-items:center; gap:8px; font-size:14px; padding-right:0; }}
.px {{ width:40px; height:40px; image-rendering:pixelated; display:block; }}
.px.sm {{ width:22px; height:22px; }}
.vis {{ background-image: radial-gradient(rgba(20,27,52,.07) 1px, transparent 1px); background-size: 8px 8px; }}
[class*="st-key-tile_"]:has(button:hover) .vis .px {{ animation: bob .5s steps(2) infinite alternate; }}
@keyframes bob {{ from {{ transform:translateY(0); }} to {{ transform:translateY(-3px); }} }}
.tile.still {{ cursor:default; }}
.chat {{ padding:16px 18px 14px; display:flex; flex-direction:column; gap:10px; }}
.bubble {{ align-self:flex-end; max-width:92%; background:#F2F0EC; border-radius:16px 16px 4px 16px; padding:12px 16px;
  font-size:13px; line-height:1.5; color:#2E2B26; white-space:pre-wrap; }}
.bubble mark {{ background:#DDF4E9; color:{NAVY}; border-radius:4px; padding:0 3px; }}
.typing {{ display:flex; gap:4px; padding:4px 2px; }}
.typing i {{ width:6px; height:6px; border-radius:50%; background:#C9C5BD; display:block; animation: blink 1.2s infinite; }}
.typing i:nth-child(2) {{ animation-delay:.2s; }} .typing i:nth-child(3) {{ animation-delay:.4s; }}
@keyframes blink {{ 0%,80%,100% {{ opacity:.3; }} 40% {{ opacity:1; }} }}
.st-key-pane0f {{ animation: inf0 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf0 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane0b {{ animation: inb0 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb0 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1f {{ animation: inf1 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf1 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1b {{ animation: inb1 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb1 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2f {{ animation: inf2 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf2 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2b {{ animation: inb2 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb2 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3f {{ animation: inf3 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf3 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3b {{ animation: inb3 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb3 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4f {{ animation: inf4 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf4 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4b {{ animation: inb4 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb4 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5f {{ animation: inf5 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf5 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5b {{ animation: inb5 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb5 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6f {{ animation: inf6 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf6 {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6b {{ animation: inb6 .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb6 {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}

/* step change: rows arrive one after another */
[class*="st-key-pane"] > div {{ animation: rowin 1.15s cubic-bezier(.22,.61,.36,1) .15s both; }}
[class*="st-key-pane"] > div:nth-child(2) {{ animation-delay:.28s; }}
[class*="st-key-pane"] > div:nth-child(3) {{ animation-delay:.4s; }}
[class*="st-key-pane"] > div:nth-child(4) {{ animation-delay:.52s; }}
[class*="st-key-pane"] > div:nth-child(n+5) {{ animation-delay:.6s; }}
@keyframes rowin {{ from {{ opacity:0; transform:translateY(8px); }} to {{ opacity:1; transform:none; }} }}
/* the rocket's flight between cards: a nudge, a loop-the-loop, then into the next card (path set inline) */
.rail .rra {{ position:absolute; right:{CHIP_W + 6 + 4 + RR_W // 2}px; width:0; height:0; z-index:3; }}
.rail .rra .rr {{ right:auto; left:0; top:0; margin:0; }}
.rail .rra .rr:not(.fly) {{ transform:translate(-50%,-50%); }}
.rail .rr.fly {{ offset-rotate:auto; offset-anchor:center; animation: loopfly {LOOP_S}s cubic-bezier(.45,.05,.3,1) both; }}
@keyframes loopfly {{ 0% {{ offset-distance:0%; transform:scale(1); }} 50% {{ transform:scale(1.15); }}
  100% {{ offset-distance:100%; transform:scale(1); }} }}
.rail .trail {{ position:absolute; pointer-events:none; background-size:100% 100%; animation: trailfade {LOOP_S + 1.2}s ease both; }}
@keyframes trailfade {{ 0%, 70% {{ opacity:1; }} 100% {{ opacity:0; }} }}
.rail .wire.fade {{ animation: wirein .9s {LOOP_S - .4}s cubic-bezier(.6,0,.3,1) both; }}
/* drawn in from the card towards the rocket */
@keyframes wirein {{ from {{ clip-path:inset(0 100% 0 0); }} to {{ clip-path:inset(0 0 0 0); }} }}

/* practice tasks */
.phases {{ display:flex; align-items:center; gap:8px; font-size:12px; font-weight:600; color:#B5B0A6; margin-bottom:-.5rem; }}
.phases span.on {{ color:{NAVY}; }}
.phases span.done {{ color:{MINT_DARK}; }}
.phases i {{ width:18px; height:2px; background:#E2DED6; border-radius:2px; display:block; }}
.task {{ font-size:15px; color:#5F5A51; margin:-.4rem 0 .1rem; }}
.tile.q.ok {{ border-color:{MINT}; background:#F3FBF7; box-shadow:0 0 0 3px rgba(104,220,175,.25); }}
.tile.q.ok::after {{ content:"✓"; position:absolute; top:-8px; right:-8px; width:22px; height:22px; border-radius:50%;
  background:{MINT}; color:{NAVY}; font-size:12px; font-weight:800; display:flex; align-items:center; justify-content:center;
  box-shadow:0 0 0 3px #fff; z-index:3; }}
.tile.q.no {{ border-color:#F0A99D; background:#FFF6F4; animation: shake .35s ease; opacity:.75; }}
.tile.q.no::after {{ content:"✕"; position:absolute; top:-8px; right:-8px; width:22px; height:22px; border-radius:50%;
  background:#E5533D; color:#fff; font-size:11px; font-weight:800; display:flex; align-items:center; justify-content:center;
  box-shadow:0 0 0 3px #fff; z-index:3; }}
@keyframes shake {{ 0%,100% {{ transform:translateX(0); }} 25% {{ transform:translateX(-5px); }} 75% {{ transform:translateX(5px); }} }}
.fb {{ border-radius:12px; padding:11px 16px; font-size:14px; line-height:1.4; }}
.fb.idle {{ background:#F7F6F3; color:#A39E94; }}
.fb.ok {{ background:#E8F8F0; color:#1B5E41; }}
.fb.no {{ background:#FDECE8; color:#9A2E1E; }}
.ask {{ background:#F2F0EC; border-radius:14px 14px 4px 14px; padding:12px 14px; font-size:13.5px; line-height:1.45;
  color:#2E2B26; min-height:92px; box-sizing:border-box; }}
.st-key-nav button:disabled {{ background:#E9E6E0 !important; border-color:#E9E6E0 !important; color:#A39E94 !important; cursor:not-allowed; }}
.score {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; font-size:13px; color:#6F6A61; }}
.score b {{ color:{NAVY}; }}
.score span {{ padding:3px 10px; border-radius:999px; background:#F1EFEA; color:#A39E94; font-weight:600; font-size:12px; }}
.score span.won {{ background:#E8F8F0; color:{MINT_DARK}; }}
.st-key-pane0pf {{ animation: inf0p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf0p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane0pb {{ animation: inb0p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb0p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane0af {{ animation: inf0a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf0a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane0ab {{ animation: inb0a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb0a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1pf {{ animation: inf1p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf1p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1pb {{ animation: inb1p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb1p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1af {{ animation: inf1a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf1a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane1ab {{ animation: inb1a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb1a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2pf {{ animation: inf2p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf2p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2pb {{ animation: inb2p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb2p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2af {{ animation: inf2a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf2a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane2ab {{ animation: inb2a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb2a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3pf {{ animation: inf3p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf3p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3pb {{ animation: inb3p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb3p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3af {{ animation: inf3a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf3a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane3ab {{ animation: inb3a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb3a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4pf {{ animation: inf4p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf4p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4pb {{ animation: inb4p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb4p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4af {{ animation: inf4a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf4a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane4ab {{ animation: inb4a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb4a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5pf {{ animation: inf5p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf5p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5pb {{ animation: inb5p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb5p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5af {{ animation: inf5a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf5a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane5ab {{ animation: inb5a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb5a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6pf {{ animation: inf6p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf6p {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6pb {{ animation: inb6p .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb6p {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6af {{ animation: inf6a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inf6a {{ from {{ opacity:0; transform:translateX(22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}
.st-key-pane6ab {{ animation: inb6a .9s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes inb6a {{ from {{ opacity:0; transform:translateX(-22px); filter:blur(3px); }} to {{ opacity:1; transform:none; filter:none; }} }}

/* small bits */
.headline-preview {{ margin:.8rem 0 0 1.8rem; padding:18px 22px; border-radius:16px; background:#FAF9F7;
  border:1px dashed #E2DED6; font-family:'Plus Jakarta Sans', system-ui, sans-serif; font-size:28px; line-height:1.15; }}
.swatches {{ display:flex; gap:12px; margin: .2rem 0 0 0; }}
.sw {{ width:120px; border-radius:14px; padding:12px; font-size:12px; border:1px solid rgba(0,0,0,.06); }}
.sw.on {{ outline:2px solid #1C1B19; outline-offset:2px; }}
.sw .dots {{ display:flex; gap:5px; margin-top:8px; }}
.sw .dots i {{ width:14px; height:14px; border-radius:50%; display:block; }}
.prompt {{ margin-left:0; background:#FAF9F7; border:1px solid #E7E3DC; border-radius:14px; padding:14px 18px;
  font-family: 'IBM Plex Mono', ui-monospace, monospace; font-size:12.5px; line-height:1.45; color:#3A3731; white-space:pre-wrap; }}
.prompt mark {{ background:#FDEBD3; color:#1C1B19; border-radius:4px; padding:0 3px; }}
</style>
"""
