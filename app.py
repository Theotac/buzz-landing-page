"""LearnEAI — design sample.

A few short exercises that build up to a landing page a high-school
student generates. One big card in the middle, a rail of small cards on
the right showing progress, and a line tying the current step to the card.

Run:  python3 -m streamlit run app.py
"""

import html
import time

import streamlit as st

st.set_page_config(page_title="LearnEAI · Build your first landing page", layout="wide")

CARD_H = 600  # the big card and the rail share this height so the connector lines up

# --------------------------------------------------------------------------- #
# Content
# --------------------------------------------------------------------------- #

STEPS = [
    {"name": "Spark", "title": "What annoys you?"},
    {"name": "Audience", "title": "Who's it for?"},
    {"name": "Promise", "title": "Name it. Pitch it."},
    {"name": "Proof", "title": "Why should they care?"},
    {"name": "Look", "title": "Pick a vibe."},
    {"name": "Prompt", "title": "Your AI brief."},
    {"name": "Launch", "title": "You're live."},
]

# Start page: a launch path. The rocket climbs a dashed trail from Spark (bottom) to Launch (top).
NAVY, MINT, MINT_DARK = "#141B34", "#6ED3A6", "#249766"
MAP_W, MAP_H = 1120, 716
TRAIL_X = 800                    # the trail runs straight up here
PAD_Y, TOP_Y = 700, 62           # launch pad at the bottom, end of the trail at the top
STOP_W = 212
NODE_Y = [652 - i * 91 for i in range(7)]  # one node per stop, bottom to top
# Cards alternate right/left of the trail, starting on the right.
STOPS = [(TRAIL_X + 44 + STOP_W // 2 if i % 2 == 0 else TRAIL_X - 44 - STOP_W // 2, y) for i, y in enumerate(NODE_Y)]

FLY_S = 0.9  # seconds the rocket takes to fly between stops on the overview
CHIP_H = 44
RR_W, RR_H = 40, 24  # the small rocket on the exercise screen's connector
CHIP_W = 172
CHIP_Y = [28 + i * (CARD_H - 56 - CHIP_H) / (len(STEPS) - 1) for i in range(len(STEPS))]

# Which answers make a step "done" (empty: done once visited).
STEP_KEYS = [["problem", "area"], ["who", "motive"], ["name", "headline", "sub"],
             ["f1", "f2", "f3"], ["palette", "tone"], [], []]


AREAS = ["School", "Climate", "Health", "Money", "Music", "Sport"]
MOTIVES = ["Saving time", "Saving money", "Having fun", "Feeling confident"]
PALETTES = {
    "Paper": {"bg": "#F6F3EC", "ink": "#1C1B19", "accent": "#C2410C", "soft": "#EDE7DB"},
    "Night": {"bg": "#0F1115", "ink": "#EDEEF0", "accent": "#7DD3FC", "soft": "#1B1F27"},
    "Forest": {"bg": "#EEF2EC", "ink": "#16241B", "accent": "#2F7D4F", "soft": "#DCE6D8"},
    "Candy": {"bg": "#FFF4F7", "ink": "#2A1520", "accent": "#E11D74", "soft": "#FBE1EA"},
}
TONES = ["Friendly", "Bold", "Calm"]

DEFAULTS = {
    "problem": "", "area": None, "who": "", "motive": None,
    "name": "", "headline": "", "sub": "",
    "f1": "", "f2": "", "f3": "",
    "palette": "Paper", "tone": "Friendly",
}

EXAMPLE = {
    "problem": "I lose track of homework deadlines because every teacher posts them somewhere different.",
    "area": "School", "who": "Students in grades 9 to 12 juggling five or more subjects",
    "motive": "Saving time", "name": "Due",
    "headline": "Every deadline. One place. Zero surprises.",
    "sub": "Due pulls homework from every class into a single calm list, so you always know what's next.",
    "f1": "See the whole week at a glance",
    "f2": "Get a nudge the evening before something is due",
    "f3": "Works with the apps your teachers already use",
    "palette": "Paper", "tone": "Friendly",
}

# --------------------------------------------------------------------------- #
# State. Re-assigning each key keeps widget values alive while their step is
# not on screen (Streamlit otherwise drops state of unrendered widgets).
# --------------------------------------------------------------------------- #

ss = st.session_state
ss.setdefault("step", 0)
ss.setdefault("reached", 0)
ss.setdefault("visited", set())
ss.setdefault("passed", set())  # steps the student continued past
ss.setdefault("fly_from", None)  # set for one run while the rocket flies between stops
ss.setdefault("view", "map")  # "map" (overview) or "card" (one exercise)
for k, v in DEFAULTS.items():
    ss[k] = ss[k] if k in ss else v


def go(delta: int) -> None:
    ss.visited.add(ss.step)
    if delta > 0:
        ss.passed.add(ss.step)
    ss.step = max(0, min(len(STEPS) - 1, ss.step + delta))
    ss.reached = max(ss.reached, ss.step)


def jump(i: int) -> None:
    if ss.view == "card":
        ss.visited.add(ss.step)
    # On the overview, clicking another stop first flies the rocket there, then opens it.
    if ss.view == "map" and i != ss.step:
        ss.fly_from = ss.step
    else:
        ss.view = "card"
    ss.step = i
    ss.reached = max(ss.reached, i)


def to_map() -> None:
    ss.view = "map"


def fill_example() -> None:
    for k, v in EXAMPLE.items():
        ss[k] = v


def val(key: str) -> str:
    """The student's answer, falling back to the example so the preview is never empty."""
    v = ss.get(key)
    return v if v else EXAMPLE[key]


# --------------------------------------------------------------------------- #
# Style
# --------------------------------------------------------------------------- #

st.html(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap');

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
.title {{ font-family:'Plus Jakarta Sans', system-ui, sans-serif; font-size:40px; font-weight:700; line-height:1.1; letter-spacing:-0.035em; margin:.2rem 0 .9rem 0; }}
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
.stButton button[kind="primary"] {{ box-shadow: 0 1px 0 rgba(255,255,255,.12) inset, 0 2px 0 #000, 0 6px 14px rgba(28,27,25,.18); }}
.stButton button[kind="primary"]:hover {{ transform: translateY(-1px); box-shadow: 0 1px 0 rgba(255,255,255,.12) inset, 0 3px 0 #000, 0 10px 20px rgba(28,27,25,.2); }}
.stButton button[kind="primary"]:active {{ transform: translateY(2px) scale(.98); box-shadow: 0 0 0 #000, 0 2px 6px rgba(28,27,25,.2); }}
.stButton button[kind="secondary"]:not([class*="pills"]) {{ box-shadow: 0 2px 0 #E2DED6; }}
.stButton button[kind="secondary"]:active {{ box-shadow: 0 0 0 #E2DED6; transform: translateY(2px) scale(.98); }}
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
.st-key-example {{ margin-left:auto; }}
.st-key-example button {{ border:none; background:transparent; color:#8A857C; padding:0; font-size:13px; }}
.st-key-example button:hover {{ color:#1C1B19; background:transparent; }}

/* rail */
.rail {{ position:relative; height:{CARD_H}px; margin-left:-2rem; }}
.rail .wire {{ position:absolute; left:0; right:{CHIP_W + 6 + RR_W + 4}px; top:0; height:{CARD_H}px;
  background-repeat:no-repeat; background-size:100% 100%; }}
.rail .dot {{ position:absolute; width:9px; height:9px; margin:-4.5px 0 0 -4.5px; border-radius:50%; background:{MINT}; }}
.rail .rr {{ position:absolute; right:{CHIP_W + 6 + 4}px; width:{RR_W}px; height:{RR_H}px; margin-top:-{RR_H // 2}px;
  background-size:100% 100%; animation: cruise 2.4s ease-in-out infinite; }}
@keyframes cruise {{ 0%,100% {{ transform:translateX(0); }} 50% {{ transform:translateX(3px); }} }}
.chip.active .s {{ color:{MINT}; font-size:13px; }}
.chip {{
  position:absolute; right:0; width:{CHIP_W}px; box-sizing:border-box; height:44px; border-radius:12px;
  display:flex; align-items:center; gap:.6rem; padding:0 14px;
  font-size:13px; background:#F7F5F1; color:#A39D92;
  border:1px solid rgba(0,0,0,0.04);
  transition: all .2s ease;
}}
.chip .n {{ font-variant-numeric: tabular-nums; font-size:11px; letter-spacing:.06em; }}
.chip .s {{ margin-left:auto; font-size:12px; }}
.chip.done {{ background:#FFFFFF; color:#5F5A52;
  box-shadow: 0 1px 2px rgba(28,27,25,.05), 0 4px 10px rgba(28,27,25,.05); }}
.chip.done .s {{ color:#2F7D4F; }}
.chip.active {{ background:#FFFFFF; color:#1C1B19; font-weight:500; width:{CHIP_W + 6}px; height:50px; margin-top:-3px;
  border:1px solid #1C1B19;
  box-shadow: 0 2px 4px rgba(28,27,25,.06), 0 12px 28px rgba(28,27,25,.12); }}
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
.st-key-nav_{'map' if ss.view == 'map' else 'card'} button::after {{ transform:scaleX(1) !important; }}
[class*="st-key-nav_"] button:active {{ transform:translateY(1px); }}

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
.stop {{
  position:absolute; transform:translate(-50%,-50%); width:{STOP_W}px; box-sizing:border-box;
  background:#FFFFFF; border-radius:14px; padding:10px 14px; border:1px solid rgba(20,27,52,.06);
  box-shadow: 0 1px 2px rgba(20,27,52,.05), 0 6px 16px rgba(20,27,52,.07);
  transition: transform .2s ease, box-shadow .2s ease;
}}
.stop .n {{ font-size:11px; color:#9AA0AE; letter-spacing:.06em; font-variant-numeric:tabular-nums; display:flex; justify-content:space-between; }}
.stop .n i {{ font-style:normal; color:{MINT_DARK}; font-weight:600; }}
.stop .t {{ font-size:14.5px; font-weight:600; margin-top:2px; color:{NAVY}; }}
.stop .d {{ font-size:12px; color:#7A8091; margin-top:1px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.stop.here {{ border:1.5px solid {NAVY}; box-shadow: 0 2px 4px rgba(20,27,52,.06), 0 14px 30px rgba(20,27,52,.14); }}
.stop.fresh {{ background:rgba(255,255,255,.6); box-shadow:none; }}
.stop.fresh .t {{ color:#7A8091; }}
.rocket {{ position:absolute; width:32px; height:53px; transform:translate(-50%,-56%); background-size:100% 100%;
  animation: hover 2.6s ease-in-out infinite; z-index:2; pointer-events:none; }}
.rocket.flying {{ animation: fly {FLY_S}s cubic-bezier(.55,0,.25,1) both; }}
@keyframes fly {{
  0%   {{ transform:translate(-50%,-56%) translateY(var(--dy)) scale(1); }}
  15%  {{ transform:translate(-50%,-56%) translateY(calc(var(--dy) + 4px)) scale(.96); }}
  85%  {{ transform:translate(-50%,-56%) translateY(-3px) scale(1.04); }}
  100% {{ transform:translate(-50%,-56%) translateY(0) scale(1); }}
}}
@keyframes hover {{ 0%,100% {{ transform:translate(-50%,-56%); }} 50% {{ transform:translate(-50%,calc(-56% - 5px)); }} }}
.star {{ position:absolute; color:{MINT}; font-size:14px; transform:translate(-50%,-50%); }}
.goal {{ position:absolute; transform:translate(-50%,-50%); font-size:11px; letter-spacing:.14em; text-transform:uppercase; color:{MINT_DARK}; font-weight:600; }}
.st-key-map [class*="st-key-stop"] {{ position:absolute; transform:translate(-50%,-50%); width:{STOP_W}px !important; z-index:3; }}
.st-key-map [class*="st-key-stop"] > div, .st-key-map [class*="st-key-stop"] .stButton {{ width:100% !important; }}
.st-key-map [class*="st-key-stop"] button {{ width:100%; height:62px; opacity:0; cursor:pointer; }}
{''.join(f'.st-key-stop{i} {{ left:{x}px; top:{y}px; }}' for i, (x, y) in enumerate(STOPS))}
{''.join(f'.st-key-map:has(.st-key-stop{i} button:hover) .stop.s{i} {{ transform:translate(-50%,-50%) translateY(-3px); box-shadow:0 2px 4px rgba(20,27,52,.06),0 16px 34px rgba(20,27,52,.15); }}' for i in range(len(STEPS)))}

/* clickable rail: transparent buttons over the drawn cards */
.st-key-rail {{ position:relative; height:{CARD_H}px; gap:0; }}
.st-key-rail [class*="st-key-chip"] {{ position:absolute; left:auto; right:0; height:{CHIP_H}px; width:{CHIP_W}px !important; z-index:2; }}
.st-key-rail [class*="st-key-chip"] button {{ width:100%; height:{CHIP_H}px; min-height:0; opacity:0; cursor:pointer; padding:0; }}
{''.join(f'.st-key-chip{i} {{ top:{y:.0f}px; }}' for i, y in enumerate(CHIP_Y))}
{''.join(f'.st-key-rail:has(.st-key-chip{i} button:hover) .chip.c{i}:not(.active) {{ transform:translateX(-4px); color:#1C1B19; background:#fff; box-shadow:0 2px 4px rgba(28,27,25,.06),0 10px 22px rgba(28,27,25,.10); }}' for i in range(len(STEPS)))}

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
""")

# --------------------------------------------------------------------------- #
# Step bodies
# --------------------------------------------------------------------------- #


def label(text: str) -> None:
    st.html(f'<div class="lbl">{text}</div>')


def step_spark() -> None:
    st.text_area("problem", key="problem", label_visibility="collapsed", height=96,
                 placeholder="Homework deadlines are posted in five different places.")
    label("Area")
    st.pills("area", AREAS, key="area", label_visibility="collapsed")


def step_audience() -> None:
    st.text_input("who", key="who", label_visibility="collapsed",
                  placeholder="16-year-olds juggling five subjects")
    label("They want")
    st.pills("motive", MOTIVES, key="motive", label_visibility="collapsed")


def step_promise() -> None:
    label("Name")
    st.text_input("name", key="name", label_visibility="collapsed", placeholder="Due")
    label("Headline")
    st.text_input("headline", key="headline", label_visibility="collapsed",
                  placeholder="Every deadline. One place.")
    label("One-liner")
    st.text_input("sub", key="sub", label_visibility="collapsed",
                  placeholder="All your homework in one calm list.")


def step_proof() -> None:
    for i, ph in enumerate(["See your whole week", "Get a nudge the night before",
                            "Works with your school apps"], start=1):
        st.text_input(f"f{i}", key=f"f{i}", label_visibility="collapsed", placeholder=f"{i}.  {ph}")


def step_look() -> None:
    label("Colours")
    st.pills("palette", list(PALETTES), key="palette", label_visibility="collapsed")
    sw = ""
    for name, p in PALETTES.items():
        on = " on" if ss.palette == name else ""
        sw += (f'<div class="sw{on}" style="background:{p["bg"]};color:{p["ink"]}">{name}'
               f'<div class="dots"><i style="background:{p["ink"]}"></i><i style="background:{p["accent"]}"></i>'
               f'<i style="background:{p["soft"]}"></i></div></div>')
    st.html(f'<div class="swatches">{sw}</div>')
    label("Tone")
    st.pills("tone", TONES, key="tone", label_visibility="collapsed")


def build_prompt() -> str:
    m = lambda k: f"<mark>{html.escape(str(val(k)))}</mark>"  # noqa: E731
    return (
        f"Design a one-page landing page for {m('name')}.\n\n"
        f"The problem: {m('problem')}\n"
        f"It is for: {m('who')}, who care most about {m('motive')}.\n\n"
        f"Headline: {m('headline')}\n"
        f"Subheading: {m('sub')}\n\n"
        f"Three benefits: {m('f1')}; {m('f2')}; {m('f3')}.\n\n"
        f"Style: the {m('palette')} palette, a {m('tone')} tone. One clear call to action."
    )


def step_prompt() -> None:
    st.html(f'<div class="prompt">{build_prompt()}</div>')


def landing_html() -> str:
    p = PALETTES[ss.palette or "Paper"]
    e = lambda k: html.escape(str(val(k)))  # noqa: E731
    cta = {"Friendly": "Try it free", "Bold": "Start now", "Calm": "Get early access"}[ss.tone or "Friendly"]
    feats = "".join(
        f'<div style="flex:1;background:{p["soft"]};border-radius:14px;padding:12px 16px;font-size:13.5px;line-height:1.4">'
        f'<div style="color:{p["accent"]};font-size:12px;margin-bottom:6px">0{i}</div>{e(f"f{i}")}</div>'
        for i in (1, 2, 3))
    return f"""
<div style="background:{p['bg']};color:{p['ink']};border-radius:18px;padding:18px 28px 24px;
            font-family:'Plus Jakarta Sans',system-ui,sans-serif;border:1px solid rgba(0,0,0,.06)">
  <div style="display:flex;justify-content:space-between;align-items:center;font-size:13px;opacity:.85">
    <b style="font-size:15px">{e('name')}</b><span>How it works &nbsp;·&nbsp; About</span>
  </div>
  <div style="font-family:'Plus Jakarta Sans',system-ui,sans-serif;font-size:32px;font-weight:700;letter-spacing:-0.035em;line-height:1.08;margin:16px 0 8px;max-width:560px">
    {e('headline')}</div>
  <div style="font-size:15px;line-height:1.55;opacity:.75;max-width:480px">{e('sub')}</div>
  <div style="margin:14px 0 18px"><span style="background:{p['ink']};color:{p['bg']};padding:10px 18px;
       border-radius:999px;font-size:14px">{cta} →</span></div>
  <div style="display:flex;gap:12px">{feats}</div>
</div>"""


def step_launch() -> None:
    st.html(landing_html())


BODIES = [step_spark, step_audience, step_promise, step_proof, step_look, step_prompt, step_launch]

# --------------------------------------------------------------------------- #
# Rail: small cards plus the line that ties the current one to the big card
# --------------------------------------------------------------------------- #


def is_done(i: int) -> bool:
    """Done once you've continued past it, or opened it and answered everything.
    Launch, the last stop, is done as soon as you reach it."""
    if i in ss.passed:
        return True
    if i not in ss.visited:
        return False
    if i == len(STEPS) - 1:
        return True
    return bool(STEP_KEYS[i]) and all(ss.get(k) for k in STEP_KEYS[i])


def rail_html(active: int) -> str:
    n = len(STEPS)
    chip_h, ys = CHIP_H, CHIP_Y

    chips = ""
    for i, s in enumerate(STEPS):
        cls = "active" if i == active else ("done" if is_done(i) else "")
        mark = "●" if i == active else ("✓" if cls == "done" else "")
        chips += (f'<div class="chip c{i} {cls}" style="top:{ys[i]:.0f}px">'
                  f'<span class="n">{i + 1:02d}</span>{s["name"]}<span class="s">{mark}</span></div>')

    y0 = CARD_H / 2
    y1 = ys[active] + chip_h / 2
    # Drawn in a 0..100 wide box and stretched to whatever the gap is; the stroke stays 1.25px.
    raw = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 {CARD_H}' preserveAspectRatio='none'>"
           f"<path d='M0,{y0:.0f} C55,{y0:.0f} 45,{y1:.0f} 100,{y1:.0f}' fill='none' stroke='{MINT}' "
           f"stroke-width='2.4' stroke-dasharray='7 7' stroke-linecap='round' vector-effect='non-scaling-stroke'/></svg>")
    uri = "data:image/svg+xml;utf8," + raw.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
    svg = (f'<div class="wire" style="background-image:url(&quot;{uri}&quot;)"></div>'
           f'<div class="dot" style="left:0;top:{y0:.0f}px"></div>'
           f'<div class="rr" style="top:{y1:.0f}px;background-image:url(&quot;{svg_uri(ROCKET_RIGHT)}&quot;)"></div>')

    done = sum(is_done(i) for i in range(n))
    pct = round(100 * done / n)
    foot = f'<div class="railfoot">{done} of {n} missions done<div class="bar"><i style="width:{pct}%"></i></div></div>'
    return f'<div class="rail">{svg}{chips}{foot}</div>'


def svg_uri(raw: str) -> str:
    return "data:image/svg+xml;utf8," + raw.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


ROCKET_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 100'>"
    # flame
    f"<path d='M30 98 C22 86 23 76 30 68 C37 76 38 86 30 98 Z' fill='{MINT}'/>"
    # fins
    f"<path d='M17 44 L6 60 L8 70 L19 62 Z' fill='{MINT}' stroke='{NAVY}' stroke-width='3' stroke-linejoin='round'/>"
    f"<path d='M43 44 L54 60 L52 70 L41 62 Z' fill='{MINT}' stroke='{NAVY}' stroke-width='3' stroke-linejoin='round'/>"
    # body
    f"<path d='M30 4 C44 16 46 40 42 66 L18 66 C14 40 16 16 30 4 Z' fill='white' stroke='{NAVY}' "
    "stroke-width='3.5' stroke-linejoin='round'/>"
    # window
    f"<circle cx='30' cy='34' r='6.5' fill='white' stroke='{NAVY}' stroke-width='3.5'/></svg>"
)

# The same rocket turned on its side, flying right (for the exercise screen).
ROCKET_RIGHT = (ROCKET_SVG.replace("viewBox='0 0 60 100'>", "viewBox='0 0 100 60'><g transform='translate(100,0) rotate(90)'>")
                .replace("</svg>", "</g></svg>"))


def map_html() -> str:
    """The start page: hero on the left, the launch path on the right."""
    here_y = NODE_Y[ss.step]
    fly_cls, fly_var = "", ""
    if ss.fly_from is not None:
        fly_cls, fly_var = " flying", f"--dy:{NODE_Y[ss.fly_from] - here_y}px;"
    dash = "stroke-width='3' stroke-dasharray='9 9' stroke-linecap='round'"
    nodes = ""
    for i, y in enumerate(NODE_Y):
        if i == ss.step:
            continue  # the rocket sits here
        fill, stroke = (MINT, MINT) if is_done(i) else ("#FFFFFF", "#C9CCD6")
        nodes += f"<circle cx='{TRAIL_X}' cy='{y}' r='6' fill='{fill}' stroke='{stroke}' stroke-width='2'/>"
    ticks = "".join(  # short ruled connector from each node to its card
        f"<line x1='{TRAIL_X + (10 if i % 2 == 0 else -10)}' y1='{y}' x2='{TRAIL_X + (42 if i % 2 == 0 else -42)}' y2='{y}' "
        f"stroke='{NAVY}' stroke-opacity='.18' stroke-width='1.5'/>"
        for i, y in enumerate(NODE_Y))
    trail = svg_uri(
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {MAP_W} {MAP_H}'>"
        # ahead of the rocket: quiet grey dashes; behind it: mint, the way the site draws its trail
        f"<line x1='{TRAIL_X}' y1='{TOP_Y}' x2='{TRAIL_X}' y2='{here_y}' stroke='#C9CCD6' {dash}/>"
        f"<line x1='{TRAIL_X}' y1='{here_y}' x2='{TRAIL_X}' y2='{PAD_Y}' stroke='{MINT}' {dash}/>"
        f"{ticks}{nodes}</svg>")
    swoosh = svg_uri(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 16' preserveAspectRatio='none'>"
        f"<path d='M3 11 C80 6 200 4 297 7' fill='none' stroke='{MINT}' stroke-width='7' stroke-linecap='round'/></svg>")

    stops = ""
    for i, ((x, y), s_) in enumerate(zip(STOPS, STEPS)):
        here = i == ss.step
        cls = "here" if here else ("" if is_done(i) or i in ss.visited else "fresh")
        tick = "<i>✓</i>" if is_done(i) else ""
        stops += (f'<div class="stop s{i} {cls}" style="left:{x}px;top:{y}px">'
                  f'<div class="n">{i + 1:02d}{tick}</div><div class="t">{s_["name"]}</div>'
                  f'<div class="d">{s_["title"]}</div></div>')
    done = sum(is_done(i) for i in range(len(STEPS)))
    pct = round(100 * done / len(STEPS))
    stars = "".join(f'<div class="star" style="left:{x}px;top:{y}px;font-size:{f}px">✦</div>'
                    for x, y, f in [(TRAIL_X - 92, 30, 12), (TRAIL_X + 84, 16, 16), (TRAIL_X + 150, 52, 10)])
    return (f'<div class="mapart">'
            f'<div class="trail" style="background-image:url(&quot;{trail}&quot;)"></div>'
            f'{stars}<div class="goal" style="left:{TRAIL_X}px;top:{TOP_Y - 28}px">Your page, live</div>'
            f'<div class="hero">'
            f'<h1>Launch your first <span class="swoosh" style="background-image:url(&quot;{swoosh}&quot;)">landing page</span>.</h1>'
            f'<p>Seven short missions, from something that annoys you to a page you can show people. '
            f'Click a stop to begin.</p>'
            f'<div class="meta"><b>{done}</b> of {len(STEPS)} missions done'
            f'<div class="meter"><i style="width:{pct}%"></i></div></div></div>'
            f'{stops}'
            f'<div class="rocket{fly_cls}" style="left:{TRAIL_X}px;top:{here_y}px;{fly_var}'
            f'background-image:url(&quot;{svg_uri(ROCKET_SVG)}&quot;)"></div>'
            f'</div>')


# --------------------------------------------------------------------------- #
# Page
# --------------------------------------------------------------------------- #

def banner_go() -> None:
    nxt = next((i for i in range(len(STEPS)) if not is_done(i)), len(STEPS) - 1)
    ss.view = "card"
    ss.step = nxt
    ss.reached = max(ss.reached, nxt)


_left = len(STEPS) - sum(is_done(i) for i in range(len(STEPS)))
_under = svg_uri("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 8' preserveAspectRatio='none'>"
                 f"<path d='M2 5 C60 2 140 2 198 4' fill='none' stroke='{MINT}' stroke-width='3' stroke-linecap='round'/></svg>")
with st.container(horizontal=True, vertical_alignment="center", key="banner"):
    st.html(f'<div class="bt">Build your first landing page: '
            f'<span style="background-image:url(&quot;{_under}&quot;)">launch it this week</span></div>')
    st.button("Start  →" if ss.view == "map" and not ss.visited else "Continue  →", key="banner_go", on_click=banner_go)
    st.html(f'<div class="left"><b>{_left}</b>{"mission" if _left == 1 else "missions"} left</div>')

with st.container(horizontal=True, vertical_alignment="center", key="top"):
    st.html('<div class="topbar"><div class="brand">LearnEAI<span>Build your first landing page</span></div></div>')
    with st.container(horizontal=True, vertical_alignment="center", key="navlinks"):
        st.button("Overview", key="nav_map", on_click=to_map)
        st.button("Exercises", key="nav_card", on_click=jump, args=(ss.step,))

if ss.view == "card":
    ss.visited.add(ss.step)

if ss.view == "map":
    with st.container(key="map"):
        st.html(map_html())
        for i, s_ in enumerate(STEPS):
            st.button(s_["name"], key=f"stop{i}", on_click=jump, args=(i,))
    if ss.fly_from is not None:
        # Let the flight play out on screen, then zoom into the exercise.
        ss.fly_from = None
        time.sleep(FLY_S + 0.25)
        ss.view = "card"
        st.rerun()
    st.stop()

_, left, right = st.columns([1.3, 4.4, 1.3], gap="medium")
step = STEPS[ss.step]

with left:
    with st.container(key="card"):
        # Invisible button covering the whole card: a click on empty space goes to the next step.
        if ss.step < len(STEPS) - 1:
            st.button("Next", key="cardnext", on_click=go, args=(1,))
        st.html(f'<div class="title">{step["title"]}</div>')

        BODIES[ss.step]()

        st.html('<div style="height:.6rem"></div>')
        with st.container(horizontal=True, vertical_alignment="center", gap="small", key="nav"):
            if ss.step > 0:
                st.button("Back", on_click=go, args=(-1,), key="back")
            if ss.step < len(STEPS) - 1:
                st.button("Continue", type="primary", on_click=go, args=(1,), key="next")
            else:
                st.button("Start over", on_click=lambda: ss.update(step=0), key="restart")
            st.button("Fill with an example", on_click=fill_example, key="example")

with right:
    with st.container(key="rail"):
        st.html(rail_html(ss.step))
        # Invisible buttons laid exactly over each small card, so the cards are clickable.
        for i, s_ in enumerate(STEPS):
            st.button(s_["name"], key=f"chip{i}", on_click=jump, args=(i,))
