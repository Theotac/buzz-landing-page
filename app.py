"""LearnEAI — design sample.

A few short exercises that build up to a landing page a high-school
student generates. One big card in the middle, a rail of small cards on
the right showing progress, and a line tying the current step to the card.

Run:  python3 -m streamlit run app.py
"""

import base64
import html
from pathlib import Path
import re
import time

import streamlit as st

from pixel_art import sprite_uri

st.set_page_config(page_title="LearnEAI · Build your first landing page", layout="wide")

CARD_H = 650  # the big card and the rail share this height so the connector lines up

# --------------------------------------------------------------------------- #
# Content
# --------------------------------------------------------------------------- #

STEPS = [
    {"name": "Inspire", "title": "Find your style."},
    {"name": "Spark", "title": "What bugs you?"},
    {"name": "Audience", "title": "Who has it?"},
    {"name": "Promise", "title": "Name it. Pitch it."},
    {"name": "Proof", "title": "Pick three reasons."},
    {"name": "Prompt", "title": "Your AI brief."},
    {"name": "Launch", "title": "You're live."},
]

# Start page: a launch path. The rocket climbs a dashed trail from Spark (bottom) to Launch (top).
NAVY, MINT, MINT_DARK = "#16203B", "#68DCAF", "#227E65"
MAP_W, MAP_H = 1120, 716
TRAIL_X = 800                    # the trail runs straight up here
PAD_Y, TOP_Y = 700, 62           # launch pad at the bottom, end of the trail at the top
STOP_W = 212
NODE_Y = [652 - i * 91 for i in range(7)]  # one node per stop, bottom to top
# Cards alternate right/left of the trail, starting on the right.
STOPS = [(TRAIL_X + 44 + STOP_W // 2 if i % 2 == 0 else TRAIL_X - 44 - STOP_W // 2, y) for i, y in enumerate(NODE_Y)]

FLY_S = 0.9  # seconds the rocket takes to fly between stops on the overview
CHIP_H = 44
LOOP_S = 1.6  # seconds for the rail rocket's loop between cards
RR_W, RR_H = 38, 23  # the small rocket on the exercise screen's connector
CHIP_W = 172
CHIP_Y = [28 + i * (CARD_H - 56 - CHIP_H) / (len(STEPS) - 1) for i in range(len(STEPS))]

# Which answers make a step "done" (empty: done once visited).
STEP_KEYS = [["style"], ["problem"], ["who", "motive"], ["name", "headline"], ["benefits"], [], []]

# Website styles for the mood board. Each is my own redraw of a look, captioned with a real site
# that has that feel, so the student knows where to look for more.
STYLES = {
    "Editorial": dict(ref="laurence.com", bg="#F7F3EA", ink="#1F1B16", sub="#6B6256", accent="#D95926",
                      head="'Source Serif 4', Georgia, serif", hw=400, ls="-0.02em", radius="3px", center=False,
                      glow="", btn_extra="", cta="Get early access  →",
                      feat="border-top:1.5px solid #1F1B16;padding:12px 2px 0;"),
    "Clean": dict(ref="apple.com", bg="#FFFFFF", ink="#1D1D1F", sub="#6E6E73", accent="#0071E3",
                  head="'Inter', system-ui, sans-serif", hw=700, ls="-0.04em", radius="999px", center=True,
                  glow="", btn_extra="", cta="Try it free",
                  feat="background:#F5F5F7;border-radius:18px;padding:16px;"),
    "Night": dict(ref="raycast.com", bg="#0B0C10", ink="#F2F3F5", sub="#9BA0AC", accent="#FF6363",
                  head="'Inter', system-ui, sans-serif", hw=600, ls="-0.045em", radius="8px", center=True,
                  glow="radial-gradient(60% 55% at 50% 0%, rgba(255,99,99,.30), transparent 70%),",
                  btn_extra="", cta="Start building  →",
                  feat="background:#15171E;border:1px solid rgba(255,255,255,.08);border-radius:12px;padding:16px;"),
    "Playful": dict(ref="duolingo.com", bg="#FFFFFF", ink="#3C3C3C", sub="#777777", accent="#58CC02",
                    head="'Nunito', system-ui, sans-serif", hw=900, ls="-0.01em", radius="14px", center=True,
                    glow="", btn_extra="box-shadow:0 4px 0 #46A302;", cta="Let's go!",
                    feat="background:#F1FBE8;border:2px solid #D7F2C0;border-radius:16px;padding:16px;"),
}
# Made-up sample pages shown in the mood-board windows.
SAMPLES = {
    "Editorial": ("Fieldnotes", "Ideas worth slowing down for.", "Essays and tools for people who think in drafts."),
    "Clean": ("Orbit", "Light. Fast. Yours.", "The simplest way to keep everything in sync."),
    "Night": ("Vector", "Build at the speed of thought.", "The tool for teams who ship every day."),
    "Playful": ("Bloop", "Learn something new every day!", "Five fun minutes a day. Free forever."),
}
SAMPLE_FEATS = ["Fast to set up", "Works everywhere", "Free to start"]

# Ready-made ideas. Picking a problem decides which suggestions the later steps offer.
PACKS = [
    dict(short="Homework is everywhere", area="School",
         problem="Every teacher posts homework somewhere different, so I miss deadlines.",
         who=["Students in grades 9–12", "Parents who want less nagging", "Teachers tired of reminders"],
         names=["Due", "Stack", "Nudge"],
         heads=[("Every deadline. One place.", "All your homework from every class in one calm list."),
                ("Never miss homework again.", "A nudge the night before anything is due."),
                ("Your week, finally clear.", "See what's due, what's next and what can wait.")],
         benefits=["See your whole week at a glance", "A nudge the night before", "Works with your school apps",
                   "Split big projects into steps", "Plan with a study buddy", "Free for students"]),
    dict(short="Group chats are chaos", area="Friends",
         problem="Plans get lost in hundreds of group-chat messages.",
         who=["Friend groups planning weekends", "Sports teams and clubs", "Families with busy calendars"],
         names=["Huddle", "Plan'd", "Sorted"],
         heads=[("Plans, not 400 messages.", "Vote on a time, a place and who brings snacks."),
                ("Make plans in one tap.", "Everyone answers, nobody scrolls."),
                ("The group chat, sorted.", "Decisions pinned. Noise gone.")],
         benefits=["Vote on times in one tap", "See who's in at a glance", "Reminders before you meet",
                   "Works with any chat app", "Split costs fairly", "No sign-up for friends"]),
    dict(short="Nothing to cook", area="Food",
         problem="There's food at home but nobody knows what to make with it.",
         who=["Teens cooking for themselves", "Busy parents", "Students on a budget"],
         names=["Fridgey", "Pantry", "Snack Lab"],
         heads=[("Dinner from what you've got.", "Snap your fridge, get three recipes in seconds."),
                ("Cook more. Waste less.", "Recipes built around what's already at home."),
                ("No shopping trip needed.", "Easy meals from five ingredients or fewer.")],
         benefits=["Recipes from a fridge photo", "Meals in 20 minutes", "Less food in the bin",
                   "Step-by-step videos", "Cheap, simple ingredients", "Save your favourites"]),
    dict(short="My phone eats my time", area="Focus",
         problem="I pick up my phone to check one thing and lose an hour.",
         who=["Students before exams", "Gamers who want balance", "Anyone who scrolls too much"],
         names=["Lock In", "Deep", "Hourglass"],
         heads=[("Get your hours back.", "Block the scroll, keep what matters."),
                ("Focus like it's exam week.", "Timed sessions with friends keep you honest."),
                ("Less scroll. More life.", "See where your time goes, then take it back.")],
         benefits=["Focus timer with friends", "Blocks the apps you choose", "Weekly screen-time report",
                   "Streaks that keep you going", "Rewards for real breaks", "Works on phone and laptop"]),
    dict(short="Can't find a team", area="Sport",
         problem="It's hard to find people nearby to play sports with.",
         who=["Teens new to a town", "Casual players", "Local clubs looking for members"],
         names=["Pickup", "Squad", "Kickoff"],
         heads=[("Find a game tonight.", "See who's playing near you and jump in."),
                ("Your next team is nearby.", "Match with players at your level."),
                ("Never play alone.", "Pickup games for every sport, every evening.")],
         benefits=["Games near you, live", "Match by skill level", "Chat with your team",
                   "Book a court in the app", "Safe, age-checked profiles", "Free to join"]),
    dict(short="Clothes I never wear", area="Planet",
         problem="My wardrobe is full but I wear the same five things.",
         who=["Teens who love fashion", "Students saving money", "Anyone who cares about the planet"],
         names=["Rewear", "Swapr", "Closet Swap"],
         heads=[("New look. Zero cost.", "Swap clothes you never wear with people nearby."),
                ("Your closet, refreshed.", "Trade, don't buy. Better for you and the planet."),
                ("Wear it again.", "Outfit ideas from what you already own.")],
         benefits=["Swap with people nearby", "Daily outfit ideas", "Track what you wear",
                   "No money needed", "Less waste, more style", "Safe local meetups"]),
]
MOTIVES = ["Saving time", "Saving money", "Having fun", "Feeling confident"]
MOTIVE_ICONS = ["clock", "coin", "star", "flame"]
AREA_BG = {"School": "#E8EEFF", "Friends": "#FFF0DE", "Food": "#FFE9E5", "Focus": "#EEE9FF",
           "Sport": "#E3F6EA", "Planet": "#EAF5DF"}
# Pixel-art sprite (see pixel_art.py) for each problem, its audiences and its benefits, in PACKS order.
ICONS = [
    dict(p="books", who=["backpack", "people", "apple"], b=["calendar", "bell", "link", "puzzle", "people", "cap"]),
    dict(p="chat", who=["pizza", "ball", "house"], b=["check", "people", "clock", "chat", "coin", "tag"]),
    dict(p="pan", who=["pan", "people", "coin"], b=["camera", "bolt", "swap", "play", "cart", "star"]),
    dict(p="phone", who=["books", "gamepad", "nosign"], b=["hourglass", "nosign", "chart", "flame", "gift", "laptop"]),
    dict(p="ball", who=["pin", "ball", "trophy"], b=["pin", "target", "chat", "calendar", "shield", "tag"]),
    dict(p="shirt", who=["bag", "coin", "globe"], b=["swap", "shirt", "chart", "people", "sprout", "pin"]),
]

# Practice tasks: each mission (except the first and last) opens with a short exercise that
# teaches one idea, with right/wrong feedback, before the student applies it to their own page.
QUIZ = {
    1: dict(title="Problem or app idea?", task="Good startups begin with a problem. Tap the two real problems.",
            lesson="Start with a problem people already have, not with an app idea.", kind="tiles",
            items=[("An app that uses AI", "laptop", False, "That's a solution. Who does it help, and with what?"),
                   ("I keep missing homework deadlines", "books", True, "Yes! A real annoyance a real person has."),
                   ("A cooler version of Instagram", "phone", False, "That's an idea, not a problem."),
                   ("Weekend plans get lost in the group chat", "chat", True, "Yes! Specific and real.")]),
    2: dict(title="Who should it talk to?", task="A homework app needs its first audience. Pick the best one.",
            lesson="The narrower your audience, the sharper your page.", kind="tiles",
            items=[("Everyone", "globe", False, "Too broad. A page for everyone speaks to no one."),
                   ("Students", "backpack", False, "Closer, but that's millions of very different people."),
                   ("16-year-olds juggling five subjects", "books", True, "Yes! You can picture them and what they need."),
                   ("Teachers", "apple", False, "They don't feel the problem. Students do.")]),
    3: dict(title="Which headline wins?", task="Pick the headline that makes you want to keep reading.",
            lesson="A good headline says what you get, in plain words.", kind="pages",
            items=[("The best homework app ever.", "", False, "Everyone says \"best\". It doesn't say what you get."),
                   ("Never miss homework again.", "", True, "Yes! A clear benefit in four words."),
                   ("Due: a productivity solution.", "", False, "Sounds like a robot wrote it.")]),
    4: dict(title="Feature or benefit?", task="People buy benefits, not features. Tap the three benefits.",
            lesson="Features say what it has. Benefits say why you should care.", kind="tiles",
            items=[("Push notifications", "bell", False, "Feature: what it has. Ask yourself: so what?"),
                   ("You never get caught off guard", "shield", True, "Benefit: life gets better."),
                   ("Syncs with your school portal", "link", False, "Feature. The benefit is what it saves you."),
                   ("Your evenings feel calmer", "star", True, "Benefit: you can feel it."),
                   ("Dark mode", "laptop", False, "Feature. Nice, but nobody signs up for it."),
                   ("More time for friends", "people", True, "Benefit: that's what people actually want.")]),
    5: dict(title="Which brief gets a better page?", task="Pick the prompt you'd give an AI.",
            lesson="AI is only as good as your brief. Give it the details.", kind="chat",
            items=[("Make me a website for my app.", "", False, "Too vague. The AI has to guess everything."),
                   ("Make a landing page for Due, a homework app for 16-year-olds who miss deadlines. "
                    "Headline: \"Never miss homework again.\" Calm, friendly style, one clear button.", "", True,
                    "Yes! Who it's for, what it does, the words and the look.")]),
}

DEFAULTS = {
    "style": None, "pack": None, "problem": "", "who": "", "motive": None,
    "name": "", "headline": "", "sub": "", "benefits": [],
}

EXAMPLE = {
    "style": "Editorial", "pack": 0, "problem": PACKS[0]["problem"], "who": PACKS[0]["who"][0],
    "motive": "Saving time", "name": "Due", "headline": PACKS[0]["heads"][0][0], "sub": PACKS[0]["heads"][0][1],
    "benefits": PACKS[0]["benefits"][:3],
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
ss.setdefault("view", "map")
ss.setdefault("dir", "f")
ss.setdefault("flights", 0)  # how many rail flights so far; picks the next flight path
ss.setdefault("rail_from", None)  # step the rail rocket glides from, for one run
ss.setdefault("quiz", {})   # step -> indices tapped in its practice task, in order
ss.setdefault("phase", {})  # step -> "p" (practice) or "a" (apply)  # which way the last step change went, for the slide  # "map" (overview) or "card" (one exercise)
for k, v in DEFAULTS.items():
    ss[k] = ss[k] if k in ss else v


def phase(i: int) -> str:
    return ss.phase.get(i, "p" if i in QUIZ else "a")


def solved(i: int) -> bool:
    if i not in QUIZ:
        return True
    taps, items = ss.quiz.get(i, []), QUIZ[i]["items"]
    return all(n in taps for n, it in enumerate(items) if it[2])


def first_try(i: int) -> bool:
    """Solved without a wrong tap first."""
    return solved(i) and not any(not QUIZ[i]["items"][n][2] for n in ss.quiz.get(i, []))


def quiz_tap(i: int) -> None:
    taps = ss.quiz.get(ss.step, [])
    if not solved(ss.step) and i not in taps:
        ss.quiz = {**ss.quiz, ss.step: taps + [i]}


def go(delta: int) -> None:
    ss.dir = "f" if delta > 0 else "b"
    # Inside a mission: practice -> your turn, and back.
    if delta > 0 and phase(ss.step) == "p":
        if solved(ss.step):
            ss.phase = {**ss.phase, ss.step: "a"}
        return
    if delta < 0 and ss.step in QUIZ and phase(ss.step) == "a":
        ss.phase = {**ss.phase, ss.step: "p"}
        return
    ss.visited.add(ss.step)
    if delta > 0:
        ss.passed.add(ss.step)
    new = max(0, min(len(STEPS) - 1, ss.step + delta))
    ss.rail_from = ss.step if new != ss.step else None
    ss.flights += ss.rail_from is not None
    ss.step = new
    ss.reached = max(ss.reached, ss.step)


def jump(i: int) -> None:
    if ss.view == "card":
        ss.visited.add(ss.step)
    # On the overview, clicking another stop first flies the rocket there, then opens it.
    ss.dir = "f" if i >= ss.step else "b"
    if ss.view == "map" and i != ss.step:
        ss.fly_from = ss.step
    else:
        ss.view = "card"
    ss.rail_from = ss.step if (ss.view == "card" and i != ss.step) else None
    ss.flights += ss.rail_from is not None
    ss.step = i
    ss.reached = max(ss.reached, i)


def to_map() -> None:
    ss.view = "map"


def fill_example() -> None:
    for k, v in EXAMPLE.items():
        ss[k] = list(v) if isinstance(v, list) else v
    # also solve the practice task on screen, so the demo can click straight through
    if ss.step in QUIZ and not solved(ss.step):
        taps = ss.quiz.get(ss.step, [])
        ss.quiz = {**ss.quiz, ss.step: taps + [n for n, it in enumerate(QUIZ[ss.step]["items"]) if it[2] and n not in taps]}


def pack() -> dict:
    """Suggestions follow the problem the student picked (the first one until they pick)."""
    return PACKS[ss.pack if ss.pack is not None else 0]


def pick_style(i: int) -> None:
    ss.style = list(STYLES)[i]


def pick_problem(i: int) -> None:
    ss.pack = i
    ss.problem = PACKS[i]["problem"]


def pick_who(i: int) -> None:
    ss.who = pack()["who"][i]


def pick_name(i: int) -> None:
    ss.name = pack()["names"][i]


def pick_head(i: int) -> None:
    ss.headline, ss.sub = pack()["heads"][i]


def toggle_benefit(i: int) -> None:
    b = pack()["benefits"][i]
    if b in ss.benefits:
        ss.benefits = [x for x in ss.benefits if x != b]
    elif len(ss.benefits) < 3:
        ss.benefits = ss.benefits + [b]


def feats() -> list:
    """Three benefits: the student's picks, topped up from the example so previews are never empty."""
    out = list(ss.benefits)
    for b in EXAMPLE["benefits"]:
        if len(out) >= 3:
            break
        if b not in out:
            out.append(b)
    return out[:3]


def val(key: str) -> str:
    """The student's answer, falling back to the example so the preview is never empty."""
    v = ss.get(key)
    return v if v else EXAMPLE[key]


# --------------------------------------------------------------------------- #
# Style
# --------------------------------------------------------------------------- #

st.html(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;600;700&family=Nunito:wght@700;900&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap');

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
.st-key-nav .stButton button {{ padding:.72rem 1.9rem; font-size:16px; font-weight:700; letter-spacing:-0.01em;
  border:1.5px solid #DCD8D0; background:#fff; color:{NAVY}; box-shadow:none !important;
  transition: background .2s ease, border-color .2s ease, color .2s ease, transform .09s ease !important; }}
.st-key-nav .stButton button p {{ font-size:16px; font-weight:700; color:inherit !important; }}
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
.rail .dot {{ position:absolute; width:14px; height:14px; margin:-7px 0 0 -7px; border-radius:50%; background:#2C9A7B;
  box-shadow:0 0 0 4px rgba(104,220,175,.28); }}
.rail .rr {{ position:absolute; right:{CHIP_W + 6 + 4}px; width:{RR_W}px; height:{RR_H}px; margin-top:-{RR_H // 2}px;
  background-size:100% 100%; opacity:.9; }}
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
.mra {{ position:absolute; width:0; height:0; z-index:4; pointer-events:none; }}
.rocket {{ position:absolute; left:0; top:0; width:32px; height:53px; transform:translate(-50%,-56%); background-size:100% 100%;
  animation: ready 4.5s ease-in-out infinite; transform-origin:50% 70%; }}
/* at rest: the little "ready" wiggle from learneai.com's rocket */
@keyframes ready {{ 0%,62%,100% {{ rotate:none; }} 70% {{ rotate:-4deg; }} 78% {{ rotate:4deg; }} 86% {{ rotate:-2deg; }} }}
/* flying to a stop: along a curved path (set inline), nose first */
.rocket.flying {{ transform:none; offset-rotate:auto 90deg; offset-anchor:50% 56%;
  animation: mapfly 1.6s cubic-bezier(.45,.05,.3,1) both; }}
@keyframes mapfly {{ 0% {{ offset-distance:0%; scale:1; }} 50% {{ scale:1.18; }} 100% {{ offset-distance:100%; scale:1; }} }}
.map-trail {{ position:absolute; pointer-events:none; background-size:100% 100%; z-index:3; animation: trailfade 2.6s ease both; }}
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
[class*="st-key-pane"] > div {{ animation: rowin .8s cubic-bezier(.22,.61,.36,1) both; }}
[class*="st-key-pane"] > div:nth-child(2) {{ animation-delay:.08s; }}
[class*="st-key-pane"] > div:nth-child(3) {{ animation-delay:.16s; }}
[class*="st-key-pane"] > div:nth-child(4) {{ animation-delay:.24s; }}
[class*="st-key-pane"] > div:nth-child(n+5) {{ animation-delay:.3s; }}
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
/* painted in from the card towards the rocket, like a brush pulled across */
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
""")

# --------------------------------------------------------------------------- #
# Step bodies
# --------------------------------------------------------------------------- #


def label(text: str) -> None:
    st.html(f'<div class="lbl">{text}</div>')


def tile(group: str, i: int, inner: str, on: bool, cb, cls: str = "", badge: str = "") -> None:
    """A clickable card: drawn HTML with an invisible button stretched over it."""
    with st.container(key=f"tile_{group}_{i}"):
        b = f' data-n="{badge}"' if badge else ""
        st.html(f'<div class="tile {cls}{" on" if on else ""}"{b}>{inner}</div>')
        st.button("Pick", key=f"tb_{group}_{i}", on_click=cb, args=(i,))


def grid(n: int, cols: int, gap: str = "small"):
    """Yield (index, column) row by row, so tiles in one row line up."""
    for r in range(0, n, cols):
        row = st.columns(cols, gap=gap)
        for c in range(min(cols, n - r)):
            yield r + c, row[c]


def site_html(style: str, name: str, head: str, sub: str, fts: list, w: int = 960) -> str:
    """A whole landing page in one of the styles, drawn at 960px wide (shrunk with zoom where shown)."""
    t = STYLES[style]
    e = html.escape
    al = "center" if t["center"] else "left"
    mx = "margin-left:auto;margin-right:auto;" if t["center"] else ""
    cards = "".join(
        f'<div style="flex:1;{t["feat"]}"><div style="color:{t["accent"]};font-size:13px;font-weight:700;margin-bottom:6px">0{n}</div>'
        f'<div style="font-size:16px;line-height:1.35">{e(f)}</div></div>' for n, f in enumerate(fts, start=1))
    return f"""<div style="width:{w}px;box-sizing:border-box;background:{t['glow']}{t['bg']};color:{t['ink']};
      font-family:'Inter',system-ui,sans-serif;padding:26px 44px 40px">
  <div style="display:flex;justify-content:space-between;align-items:center;font-size:14px">
    <b style="font-size:18px;font-family:{t['head']};font-weight:{max(t['hw'], 600)}">{e(name)}</b>
    <span style="color:{t['sub']}">Features&nbsp;&nbsp;&nbsp;Pricing&nbsp;&nbsp;&nbsp;About</span></div>
  <div style="text-align:{al};padding:46px 0 34px">
    <div style="font-family:{t['head']};font-size:60px;font-weight:{t['hw']};letter-spacing:{t['ls']};line-height:1.04;max-width:720px;{mx}">{e(head)}</div>
    <div style="font-size:19px;color:{t['sub']};line-height:1.5;max-width:560px;margin-top:16px;{mx}">{e(sub)}</div>
    <div style="margin-top:26px"><span style="display:inline-block;background:{t['accent']};color:#fff;padding:13px 26px;
      border-radius:{t['radius']};font-size:16px;font-weight:700;{t['btn_extra']}">{t['cta']}</span></div>
  </div>
  <div style="display:flex;gap:16px">{cards}</div>
</div>"""


def window(url: str, inner: str, zoom: float, height: int | None, bg: str) -> str:
    h = f"height:{height}px;" if height else ""
    return (f'<div class="win"><div class="wbar"><i></i><i></i><i></i><span>{html.escape(url)}</span></div>'
            f'<div class="wview" style="{h}background:{bg}"><div style="zoom:{zoom}">{inner}</div></div></div>')


INSPO_DIR = Path(__file__).parent / "inspo"


@st.cache_data
def _b64(path: str, mtime: float) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


def inspo_src(ref: str) -> str:
    """Screenshot of the real site (taken once, saved in inspo/) as an inline image.
    Cached per file version, so a retaken screenshot shows up straight away."""
    f = INSPO_DIR / f"{ref.split('.')[0]}.jpg"
    return "data:image/jpeg;base64," + _b64(str(f), f.stat().st_mtime)


def step_inspire() -> None:
    names = list(STYLES)
    for i, col in grid(len(names), 2):
        name, t = names[i], STYLES[names[i]]
        inner = (f'<div class="win"><div class="wbar"><i></i><i></i><i></i><span>{t["ref"]}</span></div>'
                 f'<div class="wview shot"><img src="{inspo_src(t["ref"])}" alt="{t["ref"]}"></div></div>'
                 f'<div class="cap"><b>{name}</b>'
                 f'<a href="https://{t["ref"]}" target="_blank" rel="noopener">Visit {t["ref"]} ↗</a></div>')
        with col:
            tile("insp", i, inner, ss.style == name, pick_style, cls="wt")


def vis(icon: str, bg: str, h: int) -> str:
    return f'<div class="vis" style="background:{bg};height:{h}px"><img class="px" src="{sprite_uri(icon)}" alt=""></div>'


def cap(left: str, right: str = "", wrap: bool = False) -> str:
    r = f"<span>{right}</span>" if right else ""
    return f'<div class="cap{" wrap" if wrap else ""}"><b>{left}</b>{r}</div>'


def pack_i() -> int:
    return ss.pack if ss.pack is not None else 0


def area_bg() -> str:
    return AREA_BG[pack()["area"]]


def pick_motive(i: int) -> None:
    ss.motive = MOTIVES[i]


def practice() -> None:
    q, taps = QUIZ[ss.step], ss.quiz.get(ss.step, [])
    st.html(f'<div class="task">{q["task"]}</div>')
    items = q["items"]

    def state(n):
        return ("" if n not in taps else " ok" if items[n][2] else " no")

    if q["kind"] == "tiles":
        cols = 3 if len(items) == 6 else 2
        for n, col in grid(len(items), cols):
            label_, icon, good, _ = items[n]
            with col:
                tile("quiz", n, vis(icon, "#F5F3EF", 54 if cols == 2 else 46) + cap(label_, wrap=True),
                     False, quiz_tap, cls="wt q" + state(n))
    elif q["kind"] == "pages":
        t = STYLES[val("style")]
        for n, col in grid(len(items), 3):
            h = items[n][0]
            page = site_html(val("style"), "Due", h, "All your homework in one calm list.", feats())
            with col:
                tile("quiz", n, window("due.com", page, .235, 96, t["bg"]) + cap(f"Headline {'ABC'[n]}"),
                     False, quiz_tap, cls="wt q" + state(n))
    else:  # chat
        for n, col in grid(len(items), 2):
            with col:
                tile("quiz", n, f'<div class="ask">{html.escape(items[n][0])}</div>' + cap(f"Prompt {'AB'[n]}"),
                     False, quiz_tap, cls="wt q" + state(n))
    if solved(ss.step):
        st.html(f'<div class="fb ok"><b>Nice.</b> {q["lesson"]}</div>')
    elif taps:
        last = items[taps[-1]]
        st.html(f'<div class="fb {"ok" if last[2] else "no"}">{html.escape(last[3])}</div>')


def step_spark() -> None:
    for i, col in grid(len(PACKS), 3):
        pk = PACKS[i]
        with col:
            tile("spark", i, vis(ICONS[i]["p"], AREA_BG[pk["area"]], 62) + cap(pk["short"]),
                 ss.problem == pk["problem"], pick_problem, cls="wt")
    st.text_input("problem", key="problem", label_visibility="collapsed", placeholder="Or write your own…")


def step_audience() -> None:
    ic = ICONS[pack_i()]["who"]
    for i, col in grid(3, 3):
        w = pack()["who"][i]
        with col:
            tile("who", i, vis(ic[i], area_bg(), 58) + cap(w, wrap=True), ss.who == w, pick_who, cls="wt")
    st.text_input("who", key="who", label_visibility="collapsed", placeholder="Or describe them yourself…")
    label("They want")
    for i, col in grid(4, 4):
        with col:
            tile("motive", i, f'<div class="tt row"><img class="px sm" src="{sprite_uri(MOTIVE_ICONS[i])}" alt="">{MOTIVES[i]}</div>',
                 ss.motive == MOTIVES[i], pick_motive, cls="sm")


def step_promise() -> None:
    t = STYLES[val("style")]
    label("Name")
    cols = st.columns([1, 1, 1, 1.6], gap="small", vertical_alignment="center")
    for i, n in enumerate(pack()["names"]):
        with cols[i]:
            tile("name", i, f'<div class="tt" style="font-family:{t["head"]};font-weight:{max(t["hw"], 600)};'
                            f'font-size:17px">{html.escape(n)}</div>', ss.name == n, pick_name, cls="sm")
    with cols[3]:
        st.text_input("name", key="name", label_visibility="collapsed", placeholder="Or your own…")
    label("Headline")
    nm = val("name")
    slug = re.sub(r"[^a-z0-9]", "", str(nm).lower()) or "yourpage"
    for i, col in grid(3, 3):
        h, sub = pack()["heads"][i]
        page = site_html(val("style"), nm, h, sub, feats())
        with col:
            tile("head", i, window(f"{slug}.com", page, .235, 92, t["bg"]) + cap(f"Pitch {i + 1}", sub),
                 ss.headline == h, pick_head, cls="wt")
    st.text_input("headline", key="headline", label_visibility="collapsed",
                  placeholder="Or write your own headline…")


def step_proof() -> None:
    label(f"{len(ss.benefits)} of 3 picked")
    bs, ic = pack()["benefits"], ICONS[pack_i()]["b"]
    for i, col in grid(len(bs), 3):
        b = bs[i]
        on = b in ss.benefits
        with col:
            tile("proof", i, vis(ic[i], "#F5F3EF", 50) + cap(b, wrap=True), on, toggle_benefit, cls="wt",
                 badge=str(ss.benefits.index(b) + 1) if on else "")


def build_prompt() -> str:
    m = lambda k: f"<mark>{html.escape(str(val(k)))}</mark>"  # noqa: E731
    f1, f2, f3 = (f"<mark>{html.escape(b)}</mark>" for b in feats())
    style = val("style")
    return (
        f"Design a one-page landing page for {m('name')}.\n\n"
        f"The problem: {m('problem')}\n"
        f"It is for: {m('who')}, who care most about {m('motive')}.\n\n"
        f"Headline: {m('headline')}\n"
        f"Subheading: {m('sub')}\n\n"
        f"Three benefits: {f1}; {f2}; {f3}.\n\n"
        f"Style: {m('style')}, in the spirit of {STYLES[style]['ref']}. One clear call to action."
    )


def step_prompt() -> None:
    chat = (f'<div class="chat"><div class="bubble">{build_prompt()}</div>'
            f'<div class="typing"><i></i><i></i><i></i></div></div>')
    st.html(f'<div class="tile wt still">{window("Your AI assistant", chat, 1, None, "#FFFFFF")}'
            f'{cap("Your brief", "Paste it into any AI tool")}</div>')


def landing_html() -> str:
    style = val("style")
    slug = re.sub(r"[^a-z0-9]", "", str(val("name")).lower()) or "yourpage"
    return window(f"{slug}.com", site_html(style, val("name"), val("headline"), val("sub"), feats(), w=1100),
                  .65, None, STYLES[style]["bg"])


def step_launch() -> None:
    style = val("style")
    st.html(f'<div class="tile wt still">{landing_html()}'
            f'{cap(html.escape(str(val("name"))), f"{style} style · like {STYLES[style]['ref']}")}</div>')
    got = sum(first_try(i) for i in QUIZ)
    chips = "".join(f'<span class="{"won" if first_try(i) else ""}">{STEPS[i]["name"]}</span>' for i in QUIZ)
    st.html(f'<div class="score"><b>{got} of {len(QUIZ)}</b> practice tasks right first try {chips}</div>')


BODIES = [step_inspire, step_spark, step_audience, step_promise, step_proof, step_prompt, step_launch]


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
    filled = lambda k: len(ss.benefits) == 3 if k == "benefits" else bool(ss.get(k))  # noqa: E731
    return bool(STEP_KEYS[i]) and all(filled(k) for k in STEP_KEYS[i])


def _swoop(dy, sgn, m, out=None):
    """One wide S-curve out towards the big card and back into the new card."""
    k = abs(dy) * .38
    out = out if out is not None else -min(110, 55 + abs(dy) * .12)
    return (f"M 0 {dy:.0f} C 42 {dy:.0f} {out:.0f} {m - sgn * k:.0f} {out:.0f} {m:.0f} "
            f"C {out:.0f} {m + sgn * k:.0f} -48 0 0 0")


def _loop(dy, sgn, m, at=None):
    """Swing back, loop once (halfway, or at `at`), then fly nose-first into the new card."""
    at = m if at is None else at
    r, sweep = 16, 1 if sgn == 1 else 0
    return (f"M 0 {dy:.0f} C 26 {dy:.0f} 22 {dy + sgn * 24:.0f} -6 {dy + sgn * 26:.0f} "
            f"C -30 {dy + sgn * 28:.0f} -38 {at - sgn * 22:.0f} -38 {at:.0f} "
            f"a {r} {r} 0 1 {sweep} {-2 * r} 0 a {r} {r} 0 1 {sweep} {2 * r} 0 "
            f"C -38 {at + sgn * abs(at) * .75:.0f} -28 0 0 0")


def _overshoot(dy, sgn, m):
    """Fly past the new card, then curl back and settle into it."""
    o = sgn * 46
    return (f"M 0 {dy:.0f} C 55 {dy:.0f} 60 {o:.0f} 10 {o:.0f} "
            f"C -40 {o:.0f} -50 0 0 0")


def _weave(dy, sgn, m):
    """Zig-zag down (or up) the gap in two bends."""
    p1, p2, k = dy * 2 / 3, dy / 3, abs(dy) / 6
    return (f"M 0 {dy:.0f} C 35 {dy:.0f} -62 {p1 - sgn * k:.0f} -62 {p1:.0f} "
            f"C -62 {p1 + sgn * k:.0f} -12 {p2 - sgn * k:.0f} -12 {p2:.0f} "
            f"C -12 {p2 + sgn * k:.0f} -52 0 0 0")


# Each move flies a different path (cycled), each at its own pace (seconds).
FLIGHTS = [
    (lambda dy, sgn, m: _swoop(dy, sgn, m), 1.6),
    (lambda dy, sgn, m: _loop(dy, sgn, m), 1.9),
    (_overshoot, 1.7),
    (lambda dy, sgn, m: _swoop(dy, sgn, m, out=-150 - abs(dy) * .1), 1.8),
    (_weave, 1.8),
    (lambda dy, sgn, m: _loop(dy, sgn, m, at=dy + sgn * min(70, abs(dy) * .45)), 1.9),  # corkscrew on take-off
]


def flight(dy: float) -> tuple[str, float]:
    """Path from the old card (dy above or below) to the new one at (0, 0), and its duration."""
    make, secs = FLIGHTS[ss.flights % len(FLIGHTS)]
    sgn = 1 if dy < 0 else -1  # +1: the new card is further down
    return make(dy, sgn, dy / 2), secs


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
    # A painted mint brush stroke, like the underlines on learneai.com: thick in the middle, tapering at
    # both ends, with a few dry bristle streaks. Drawn in a 0..100 wide box stretched to the gap; strokes keep their px width.
    d = f"M0,{y0:.0f} C55,{y0:.0f} 45,{y1:.0f} 100,{y1:.0f}"
    ns = "vector-effect='non-scaling-stroke' stroke-linecap='round' fill='none'"

    def band(w, a, b_, col=MINT, op=1, dy=0, gaps=""):
        dash = f"stroke-dasharray='0 {a} {b_ - a} 2'" if not gaps else f"stroke-dasharray='{gaps}'"
        return (f"<path d='{d}' transform='translate(0 {dy})' pathLength='1' stroke='{col}' stroke-opacity='{op}' "
                f"stroke-width='{w}' {dash} {ns}/>")
    raw = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 {CARD_H}' preserveAspectRatio='none'>"
           + band(3, 0, 1)                    # thin full-length core: the tapered tips
           + band(5.5, .04, .96)
           + band(8, .12, .86)                # the fat middle of the stroke
           + band(9.5, .25, .7, op=.85)
           + band(1.2, 0, 1, col='#2C9A7B', op=.35, dy=-2, gaps=".18 .03 .3 .05 .2 .04 .2")  # dry bristle streaks
           + band(1, 0, 1, col='#FFFFFF', op=.45, dy=2, gaps=".08 .12 .25 .1 .15 .3")
           + "</svg>")
    uri = "data:image/svg+xml;utf8," + raw.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
    moved = ss.rail_from is not None and ss.rail_from != active
    fly, trail = '" style="', ""
    if moved:
        dy = ys[ss.rail_from] - ys[active]
        d, secs = flight(dy)
        x0, y0b, w, h = -220, min(dy, 0) - 70, 320, abs(dy) + 140
        tsvg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{x0} {y0b:.0f} {w} {h:.0f}'>"
                f"<defs><mask id='m'><path d='{d}' fill='none' stroke='#fff' stroke-width='8' pathLength='1' "
                f"stroke-dasharray='.5 3' stroke-dashoffset='.5'><animate attributeName='stroke-dashoffset' "
                f"values='.5;-.5' dur='{secs}s' fill='freeze' calcMode='spline' keyTimes='0;1' keySplines='.45 .05 .3 1'/>"
                f"</path></mask></defs><path d='{d}' fill='none' stroke='#68DCAF' stroke-width='2' "
                f"stroke-linecap='round' stroke-dasharray='3 6' mask='url(#m)'/></svg>")
        turi = "data:image/svg+xml;utf8," + tsvg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
        trail = (f'<div class="trail" style="left:{x0}px;top:{y0b:.0f}px;width:{w}px;height:{h:.0f}px;'
                 f'animation-duration:{secs + 1.2}s;background-image:url(&quot;{turi}&quot;)"></div>')
        fly = f' fly" style="offset-path:path(\'{d}\');animation-duration:{secs}s;'
    svg = (f'<div class="wire{" fade" if moved else ""}" style="{f"animation-delay:{secs - .4}s;" if moved else ""}background-image:url(&quot;{uri}&quot;)"></div>'
           f'<div class="dot" style="left:0;top:{y0:.0f}px"></div>'
           f'<div class="rra" style="top:{y1:.0f}px">{trail}<div class="rr{fly}'
           f'background-image:url(&quot;{svg_uri(ROCKET_RIGHT)}&quot;)"></div></div>')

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


def _map_paths(dy: float, side: int) -> list:
    """Flights along the overview trail from a stop dy below (or above) to (0, 0)."""
    y = lambda t: dy * (1 - t)  # noqa: E731  height at fraction t of the way
    u = -1 if dy > 0 else 1     # travel direction on screen: -1 is up
    b = side * 72

    def loop(at, r=16):
        sweep = 1 if (side == 1) == (u == -1) else 0
        return (f"M 0 {dy:.0f} C 0 {y(.1):.0f} 0 {y(at - .08):.0f} 0 {y(at):.0f} "
                f"a {r} {r} 0 1 {sweep} {side * 2 * r} 0 a {r} {r} 0 1 {sweep} {-side * 2 * r} 0 "
                f"C 0 {y(at + .1):.0f} 0 {y(.9):.0f} 0 0")
    return [
        (f"M 0 {dy:.0f} C 0 {y(.2):.0f} {b} {y(.3):.0f} {b} {y(.5):.0f} "
         f"C {b} {y(.7):.0f} 0 {y(.8):.0f} 0 0", 1.5),                                   # swoop
        (loop(.5), 1.8),                                                                  # loop-the-loop
        (f"M 0 {dy:.0f} C 0 {y(.15):.0f} {b * .8:.0f} {y(.2):.0f} {b * .8:.0f} {y(.33):.0f} "
         f"C {b * .8:.0f} {y(.46):.0f} {-b * .8:.0f} {y(.54):.0f} {-b * .8:.0f} {y(.67):.0f} "
         f"C {-b * .8:.0f} {y(.8):.0f} 0 {y(.85):.0f} 0 0", 1.7),                         # zig-zag
        (f"M 0 {dy:.0f} C 0 {y(.15):.0f} {b * 1.9:.0f} {y(.25):.0f} {b * 1.9:.0f} {y(.5):.0f} "
         f"C {b * 1.9:.0f} {y(.75):.0f} 0 {y(.85):.0f} 0 0", 1.7),                         # wide arc
        (loop(.22), 1.8),                                                                 # corkscrew on take-off
    ]


def map_flight(dy: float) -> tuple[str, float]:
    paths = _map_paths(dy, 1 if ss.flights % 2 else -1)
    return paths[ss.flights % len(paths)]


def map_html() -> str:
    """The start page: hero on the left, the launch path on the right."""
    here_y = NODE_Y[ss.step]
    fly_cls, fly_var, ftrail = "", "", ""
    if ss.fly_from is not None:
        dy = NODE_Y[ss.fly_from] - here_y
        d, secs = map_flight(dy)
        ss.map_fly_secs = secs
        fly_cls, fly_var = " flying", f"offset-path:path('{d}');animation-duration:{secs}s;"
        x0, yb, w, h = -170, min(dy, 0) - 60, 340, abs(dy) + 120
        tsvg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{x0} {yb:.0f} {w} {h:.0f}'>"
                f"<defs><mask id='m'><path d='{d}' fill='none' stroke='#fff' stroke-width='8' pathLength='1' "
                f"stroke-dasharray='.5 3' stroke-dashoffset='.5'><animate attributeName='stroke-dashoffset' "
                f"values='.5;-.5' dur='{secs}s' fill='freeze' calcMode='spline' keyTimes='0;1' keySplines='.45 .05 .3 1'/>"
                f"</path></mask></defs><path d='{d}' fill='none' stroke='#68DCAF' stroke-width='2' "
                f"stroke-linecap='round' stroke-dasharray='3 6' mask='url(#m)'/></svg>")
        turi = "data:image/svg+xml;utf8," + tsvg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
        ftrail = (f'<div class="map-trail" style="left:{x0}px;top:{yb:.0f}px;width:{w}px;height:{h:.0f}px;'
                 f'animation-duration:{secs + 1}s;background-image:url(&quot;{turi}&quot;)"></div>')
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
            f'<div class="mra" style="left:{TRAIL_X}px;top:{here_y}px">{ftrail}'
            f'<div class="rocket{fly_cls}" style="{fly_var}'
            f'background-image:url(&quot;{svg_uri(ROCKET_SVG)}&quot;)"></div></div>'
            f'</div>')


# --------------------------------------------------------------------------- #
# Page
# --------------------------------------------------------------------------- #

if ss.view == "card":
    ss.visited.add(ss.step)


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

if ss.view == "map":
    with st.container(key="map"):
        st.html(map_html())
        for i, s_ in enumerate(STEPS):
            st.button(s_["name"], key=f"stop{i}", on_click=jump, args=(i,))
    if ss.fly_from is not None:
        # Let the flight play out on screen, then zoom into the exercise.
        ss.fly_from = None
        ss.flights += 1
        time.sleep(ss.get("map_fly_secs", FLY_S) + 0.35)
        ss.view = "card"
        st.rerun()
    st.stop()

_, left, right = st.columns([1.3, 4.4, 1.3], gap="medium")
step = STEPS[ss.step]

with left:
    with st.container(key="card"):
        # Invisible button covering the whole card: a click on empty space goes to the next step.
        if ss.step < len(STEPS) - 1 and phase(ss.step) == "a":
            st.button("Next", key="cardnext", on_click=go, args=(1,))
        # A fresh pane per step (and direction) so its slide-in plays on every change.
        ph = phase(ss.step)
        with st.container(key=f"pane{ss.step}{ph}{ss.dir}"):
            if ph == "p":
                st.html(f'<div class="title">{QUIZ[ss.step]["title"]}</div>')
                practice()
            else:
                st.html(f'<div class="title">{step["title"]}</div>')
                BODIES[ss.step]()

        st.html('<div style="height:.6rem"></div>')
        with st.container(horizontal=True, vertical_alignment="center", gap="small", key="nav"):
            if ss.step > 0:
                st.button("Back", on_click=go, args=(-1,), key="back")
            if phase(ss.step) == "p":
                st.button("Continue", type="primary", on_click=go, args=(1,), key="next",
                          disabled=not solved(ss.step))
            elif ss.step < len(STEPS) - 1:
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

# The rail glide plays once per step change, not again on the next click inside the card.
ss.rail_from = None
