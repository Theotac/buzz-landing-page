"""LearnEAI — design sample.

A few short exercises that build up to a landing page a high-school
student generates. One big card in the middle, a rail of small cards on
the right showing progress, and a line tying the current step to the card.

Run:  python3 -m streamlit run app.py
"""

import base64
import json
import os
import math
import html
from pathlib import Path
import re
from datetime import datetime
import time

import streamlit as st

from pixel_art import path_node_rects, sprite_uri, tight_uri, trail_rocket_uri
from ripple import FRAMES as RIP_N
from ripple import PX as RIP_PX
from ripple import ripple_strip

st.set_page_config(page_title="LearnEAI · Build your first landing page", layout="wide")

CARD_H = 650  # the big card and the rail share this height so the connector lines up

# --------------------------------------------------------------------------- #
# Content
# --------------------------------------------------------------------------- #

STEPS = [
    {"name": "Inspire", "title": "Which style feels like you?"},
    {"name": "Spark", "title": "What kind of page is this?"},
    {"name": "Audience", "title": "Who is it for?"},
    {"name": "Promise", "title": "What's the promise?"},
    {"name": "Proof", "title": "What proof do you have?"},
    {"name": "Prompt", "title": "How should the page be laid out?"},
    {"name": "Launch", "title": "Where do you send it first?"},
]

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



def _stairs(rx: float, ry: float, n: int = 9) -> str:
    """An oval with a staircase edge, as a clip-path (radii in % of the box), so the ripple opens in blocks."""
    quarter = []
    for k in range(n):
        a, b = (math.pi / 2 * (k + j) / n for j in (0, 1))
        quarter += [(math.cos(a), math.sin(a)), (math.cos(a), math.sin(b))]
    pts = quarter + [(-x, y) for x, y in quarter[::-1]] + [(-x, -y) for x, y in quarter] + [(x, -y) for x, y in quarter[::-1]]
    return "polygon(" + ",".join(f"{50 + x * rx:.1f}% {50 + y * ry:.1f}%" for x, y in pts) + ")"


def _hover_css() -> str:
    """Overview: the background around a card starts to ripple; leaving lets it close up again, outside first.
    Exercise list: the card just pops out towards you."""
    css = []
    for i in range(len(STEPS)):
        on = f".st-key-map:has(.st-key-stop{i} button:is(:hover,:focus-visible))"
        css.append(f"{on} .wave.c{i}{{animation-play-state:running;clip-path:{_stairs(72, 72)};opacity:1;"
                   "transition:clip-path 1.8s .15s steps(24),opacity 0s .15s}"
                   f"{on} .stop.s{i}{{--line:{NAVY};--face:#fff;animation:slam .9s ease-out both}}"
                   f"{on} .stop.s{i} .sh{{transform:translate(0,3px)}}{on} .stop.s{i} .t{{color:{NAVY}}}")
        on = f".st-key-rail:has(.st-key-chip{i} button:is(:hover,:focus-visible))"
        css.append(f"{on} .chip.c{i}{{--line:{NAVY};--face:#fff;--drop:rgba(22,32,59,.2);color:{NAVY};transform:translate(-6px,-3px)}}"
                   f"{on} .chip.c{i} .sh{{transform:translate(3px,9px)}}")
    return "".join(css)


HOVER_CSS = _hover_css()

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
ss.setdefault("log", {})     # step -> chat transcript [(role, text)]
ss.setdefault("qi", {})      # step -> index of the question being asked
ss.setdefault("nudged", set())  # (step, question) pairs that already got a push-back
ss.setdefault("phase", {})  # step -> "p" (practice) or "a" (apply)  # which way the last step change went, for the slide  # "map" (overview) or "card" (one exercise)
for k, v in DEFAULTS.items():
    ss[k] = ss[k] if k in ss else v

# Progress survives a refresh: each browser session gets an id in the URL, and its state is kept in
# .progress/<id>.json next to the app (nothing leaves this computer).
import uuid
PROGRESS_DIR = Path(__file__).parent / ".progress"
SAVED = ["step", "reached", "visited", "passed", "view", "log", "qi", "nudged", "style", "m", "page", "chat_t"]


def _progress_file():
    sid = st.query_params.get("s")
    if not sid or not re.fullmatch(r"[a-f0-9]{12}", sid):
        sid = uuid.uuid4().hex[:12]
        st.query_params["s"] = sid
    ss.sid = sid
    return PROGRESS_DIR / f"{sid}.json"


def load_progress() -> None:
    f = _progress_file()
    if ss.get("_loaded"):
        return
    ss._loaded = True
    if not f.exists():
        return
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError):
        return
    ints = lambda m: {int(k): v for k, v in m.items()}  # noqa: E731
    ss.step, ss.reached, ss.view = d["step"], d["reached"], d["view"]
    ss.visited, ss.passed = set(d["visited"]), set(d["passed"])
    ss.log = {int(k): [tuple(x) for x in v] for k, v in d["log"].items()}
    ss.qi, ss.m = ints(d["qi"]), ints(d["m"])
    ss.nudged = {tuple(x) for x in d["nudged"]}
    ss.style, ss.page = d["style"], d["page"]
    if d.get("chat_t"):
        ss.chat_t = d["chat_t"]


def local_now() -> datetime:
    """Now, in the visitor's own time zone (their browser tells Streamlit), not the server's."""
    from datetime import timedelta, timezone
    from zoneinfo import ZoneInfo
    try:
        tz = st.context.timezone
        if tz:
            return datetime.now(ZoneInfo(tz))
    except Exception:
        pass
    try:
        off = st.context.timezone_offset            # minutes behind UTC, as the browser reports it
        if off is not None:
            return datetime.now(timezone(timedelta(minutes=-off)))
    except Exception:
        pass
    return datetime.now()


def save_progress() -> None:
    d = {"step": ss.step, "reached": ss.reached, "view": ss.view, "visited": sorted(ss.visited),
         "passed": sorted(ss.passed), "log": {str(k): v for k, v in ss.log.items()}, "qi": {str(k): v for k, v in ss.qi.items()},
         "m": {str(k): v for k, v in ss.get("m", {}).items()}, "nudged": sorted(list(x) for x in ss.nudged),
         "style": ss.style, "page": ss.get("page", {}), "chat_t": ss.get("chat_t")}
    try:
        PROGRESS_DIR.mkdir(exist_ok=True)
        (PROGRESS_DIR / f"{ss.sid}.json").write_text(json.dumps(d))
    except OSError:
        pass


load_progress()


def phase(i: int) -> str:
    return "a"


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
    if not unlocked(i):
        return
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
    """Answer the current card's questions with the example, as if typed."""
    i = ss.step
    for _ in range(8):
        if chat_done(i):
            break
        answer(i, CHAT[i][ss.qi.get(i, 0)]["ex"]())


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
# Chat. Every card asks its questions one at a time; the student types answers.
# A vague answer gets one push-back, the second try is always accepted.
# --------------------------------------------------------------------------- #

def words(t: str) -> int:
    return len(re.findall(r"\w+", t))


def style_in(t: str):
    tl = t.lower()
    for n, sv in STYLES.items():
        if n.lower() in tl or sv["ref"].split(".")[0] in tl:
            return n
    return None


def pack_for(t: str) -> int:
    """The ready-made idea closest to what the student wrote (used for icons and fallbacks)."""
    mine = {w for w in re.findall(r"[a-z]{4,}", t.lower())}
    scores = [len(mine & set(re.findall(r"[a-z]{4,}", (p["problem"] + " " + p["short"]).lower()))) for p in PACKS]
    return max(range(len(PACKS)), key=lambda i: scores[i]) if max(scores) else 0


def motive_of(t: str) -> str:
    tl = t.lower()
    for key, m in [("time", "Saving time"), ("money", "Saving money"), ("cheap", "Saving money"),
                   ("fun", "Having fun"), ("confiden", "Feeling confident")]:
        if key in tl:
            return m
    return t.strip().rstrip(".").capitalize()


def set_benefit(n: int, t: str) -> None:
    b = list(ss.benefits)[:n]
    ss.benefits = b + [t.strip().rstrip(".")]


FEATURE = re.compile(r"^\s*(it\s+)?(has|uses|with|includes|is built|built with|comes with)\b", re.I)


def Q(ask, ok, set_, ex, check=lambda t: None):
    return dict(ask=ask, ok=ok, set=set_, ex=ex, check=check)


CHAT = {
    0: [Q(lambda: "Look at the four sites. Which one feels most like you, and why?",
          lambda t: f"{ss.style} it is. Good taste.",
          lambda t: ss.update(style=style_in(t) or ss.style or "Clean"),
          lambda: "Editorial. It feels calm and smart.",
          lambda t: None if (style_in(t) or ss.style) else "Which one, though? Name it, or tap its window.")],
    1: [Q(lambda: "What annoys you or your friends every single week?",
          lambda t: "That's a real problem. People pay to make those go away.",
          lambda t: ss.update(problem=t.strip(), pack=pack_for(t)),
          lambda: EXAMPLE["problem"],
          lambda t: "Say a bit more. When does it happen?" if words(t) < 4 else
          ("That sounds like a solution. What's the problem behind it?"
           if re.search(r"\b(app|website|platform|tool)\b", t, re.I) else None))],
    2: [Q(lambda: "Who has this problem the most? Picture one real person.",
          lambda t: "Sharp. Now I can picture them.",
          lambda t: ss.update(who=t.strip().rstrip(".")),
          lambda: EXAMPLE["who"],
          lambda t: "Narrower! How old are they? What are they doing when it bugs them?"
          if re.search(r"\b(everyone|everybody|anyone|people|all)\b", t, re.I) or words(t) < 2 else None),
        Q(lambda: "What do they want most: time, money, fun or confidence?",
          lambda t: f"{ss.motive}. We'll lead with that.",
          lambda t: ss.update(motive=motive_of(t)),
          lambda: "Time, definitely.")],
    3: [Q(lambda: "Give it a name. Short and easy to say.",
          lambda t: f"{ss.name}. I like it.",
          lambda t: ss.update(name=t.strip().strip('."')),
          lambda: "Due",
          lambda t: "Shorter. One or two words people remember." if words(t) > 3 else None),
        Q(lambda: f"Now a headline for {val('name')}: what do they get, in under eight words?",
          lambda t: "Clear beats clever. That works.",
          lambda t: ss.update(headline=t.strip()),
          lambda: EXAMPLE["headline"],
          lambda t: "Too long. Cut it to under eight words." if words(t) > 10 else None),
        Q(lambda: "One line under it: how does it work?",
          lambda t: "Done. That's your promise.",
          lambda t: ss.update(sub=t.strip()),
          lambda: EXAMPLE["sub"],
          lambda t: "A little more. One full sentence." if words(t) < 3 else None)],
    4: [Q((lambda n=n: ["Why would they care? Give me reason one.", "Reason two.", "Last one."][n]),
          (lambda t, n=n: ["Good one.", "Nice. That's a benefit, not a feature.", "That's three. Strong."][n]),
          (lambda t, n=n: set_benefit(n, t)),
          (lambda n=n: EXAMPLE["benefits"][n]),
          lambda t: "That's a feature. What does it do for them?" if FEATURE.search(t) else
          ("Say a bit more." if words(t) < 2 else None)) for n in range(3)],
    5: [Q(lambda: "That's your brief for an AI. Anything to add? A colour, a vibe, a must-have.",
          lambda t: "Added. Your brief is ready.",
          lambda t: ss.update(extra=t.strip()),
          lambda: "Soft mint green and lots of white space.")],
    6: [Q(lambda: "You're live! What's the first thing you'd change?",
          lambda t: "Good instinct. That's your next mission.",
          lambda t: ss.update(change=t.strip()),
          lambda: "Add a sign-up form for early users.",
          lambda t: "Tell me a bit more." if words(t) < 2 else None)],
}


# --------------------------------------------------------------------------- #
# Missions 2 to 7. Mission 1 (index 0) keeps its own script above and is not touched here.
# Each mission: pick a card (A), then Buzz follows up in the chat (B), with a build (C) in
# mission 6 and going live (D) in mission 7.
# --------------------------------------------------------------------------- #

def n_words(t: str) -> int:
    return len(re.findall(r"[\w'’]+", t))


PRIVATE = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "an email"),
    (re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d"), "a phone number"),
    (re.compile(r"\b\d{1,5}\s+\w+(\s\w+)?\s+(street|st|road|rd|avenue|ave|lane|ln|drive|dr|way|court|ct|"
                r"strasse|straße|weg|gasse|platz)\b", re.I), "an address"),
    (re.compile(r"\b(my|our)\s+(friend|best friend|brother|sister|mom|mum|dad|teacher|coach|cousin|classmate|"
                r"neighbou?r|aunt|uncle|grandma|grandpa|boyfriend|girlfriend)\s+[A-Z][a-z]+"), "a name"),
    (re.compile(r"(?<!\w)@[A-Za-z0-9_.]{3,}"), "an account name"),
]


def private_bit(t: str):
    for rx, what in PRIVATE:
        if rx.search(t):
            return what
    return None


VERBS = set("""start get join try book build make learn see find grab sign download watch read take play
show send save shop order buy ask apply begin come explore discover meet create design write check
pick claim reserve register subscribe follow visit go open use test enjoy help share plan vote support
donate give request talk chat call text listen view browse compare choose track study practice train
eat drink cook taste feel stay keep fix win earn unlock hire rent sell list post upload add
""".split())

NUM = re.compile(r"\d")
SOURCE = re.compile(r"\b(from|according|measured|counted|asked|survey|surveyed|poll|polled|tracked|tested|timed|"
                    r"recorded|data|results?|source|logged|checked|in my|out of)\b", re.I)
ALL = re.compile(r"\b(everyone|everybody|anyone|anybody)\b", re.I)

PROMPT_PARTS = [("the sections", r"section|hero|card|list|story|scroll|header|headline|button|footer|part"),
                ("the tone", r"tone|friendly|calm|fun|funny|serious|playful|bold|casual|formal|chill|warm|voice|vibe"),
                ("the colors", r"colou?r|blue|green|red|black|white|dark|light|mint|orange|purple|pink|yellow|gr[ae]y|teal"),
                ("what to skip", r"skip|\bno\b|don'?t|without|avoid|leave out|not\b|never")]

COLORS = {"blue": "#2563EB", "green": "#16A34A", "red": "#DC2626", "orange": "#EA580C", "purple": "#7C3AED",
          "pink": "#DB2777", "yellow": "#CA8A04", "teal": "#0D9488", "mint": "#2C9A7B", "black": "#111111",
          "grey": "#4B5563", "gray": "#4B5563"}


def color_in(t: str):
    for name, hexv in COLORS.items():
        if re.search(rf"\b{name}\b", t, re.I):
            return hexv
    return None


def chk_words(lo, hi, short, long_):
    def f(t):
        n = n_words(t)
        return short if n < lo else (long_ if n > hi else None)
    return f


def chk_audience(t):
    if ALL.search(t):
        return "Pick one person. Who exactly?"
    return chk_words(5, 20, "Say a bit more. At least five words.", "Shorter. Twenty words at most.")(t)


def chk_button(t):
    n = n_words(t)
    if n < 2 or n > 4:
        return "Two to four words. Like \"Start the first lesson\"."
    first = re.findall(r"[a-z']+", t.lower())[0]
    if first not in VERBS:
        return "Start with a verb. Like \"Start the first lesson\"."
    return None


def chk_proof(t):
    if pick_of(4) == 3:                                    # "Nothing yet": what comes next
        return chk_words(3, 30, "Say a bit more. What will they see?", "Shorter. One line.")(t)
    if n_words(t) < 3:
        return "Type the real thing, in a full line."
    if (pick_of(4) == 0 or NUM.search(t)) and not SOURCE.search(t):
        return "Where does that number come from? Add it in the same line."
    return None


def chk_prompt(t):
    if n_words(t) >= 25:
        return None
    missing = [name for name, rx in PROMPT_PARTS if not re.search(rx, t, re.I)]
    if missing:
        parts = ", ".join(missing[:-1]) + (" and " if len(missing) > 1 else "") + missing[-1]
        return f"Add {parts}. Then send the whole prompt again."
    return "Say more about each part. Then send the whole prompt again."


def chk_change(t):
    return None if n_words(t) >= 2 or t.strip().lower() in ("keep", "keep it") else "Say the one change, or type 'keep it'."


def chk_message(t):
    lines = [x for x in re.split(r"\n+", t.strip()) if x.strip()]
    sentences = [x for x in re.split(r"(?<=[.!?])\s+", t.strip()) if x.strip()]
    if n_words(t) < 3:
        return "Say a bit more. One or two lines."
    if len(lines) > 2 or len(sentences) > 2 or n_words(t) > 45:
        return "Shorter. One or two lines."
    return None


def B(ask, key, check):
    return dict(ask=ask, key=key, check=check)


MISSIONS = {
    1: dict(open=["Mission 2, spark. What kind of page is this? Pick the closest one."],
            tiles=["A project I made", "An event or club", "Something I offer", "An idea I'm testing"],
            chat=[B("Good. Say what it is in one line, like you'd text it to a friend.", "desc",
                    chk_words(4, 14, "Say a bit more. At least four words.", "Shorter. Fourteen words at most."))]),
    2: dict(open=["Mission 3, audience. Who is it for?"],
            tiles=["People my age", "Parents and teachers", "People who pay for help", "A community I'm part of"],
            chat=[B("Pick one real person from that group. What are they stuck on? Say it in their words, one line.",
                    "stuck", chk_audience)]),
    3: dict(open=["Mission 4, promise. What's the promise?"],
            tiles=["You'll get it done faster", "You'll feel less stuck", "You'll get something you can show",
                   "You'll have fun doing it"],
            chat=[B("Headline first. What do they get? Eight words at most.", "headline",
                    chk_words(2, 8, "Say a bit more. What do they get?", "Shorter. Eight words at most.")),
                  B("Now the subhead. How do they get it? Six to 25 words.", "sub",
                    chk_words(6, 25, "Say a bit more. At least six words.", "Shorter. 25 words at most.")),
                  B("Last, the button. Two to four words, starting with a verb. Like \"Start the first lesson\".",
                    "button", chk_button)]),
    4: dict(open=["Mission 5, proof. What proof do you have?"],
            tiles=["A number I measured", "A screenshot of my work", "A quote from someone who tried it", "Nothing yet"],
            chat=[B("Type the real thing. If it's a number, tell me where it comes from.", "proof", chk_proof)]),
    5: dict(open=["Mission 6, prompt. How should the page be laid out?"],
            tiles=["One long scroll", "Hero and three cards", "Hero and a short story", "Hero and a list"],
            chat=[B("Now write the prompt that builds it. Say the sections, the tone, the colors and what to skip. "
                    "Use your answers from missions 2 to 5.", "prompt", chk_prompt),
                  B("Your page is up on the left. One change, or type 'keep it'.", "change", chk_change)]),
    6: dict(open=["Mission 7, launch. Where do you send it first?"],
            tiles=["My class group chat", "My Instagram", "A teacher or coach", "My family"],
            chat=[B("Write the message you'll send with it. One or two lines, in your own voice.", "message", chk_message)]),
}

ss.setdefault("m", {})       # mission -> {"pick": int|None, "stage": "pick"|"chat"|"golive"|"done", "q": int}
ss.setdefault("page", {})    # the student's answers that go on their page (and a few that don't)


def mstate(i: int) -> dict:
    if i not in ss.m:
        ss.m[i] = {"pick": None, "stage": "pick", "q": 0}
    return ss.m[i]


def pick_of(i: int):
    return mstate(i)["pick"]


def m_ask(i: int, q: int) -> str:
    if i == 4 and q == 0 and pick_of(4) == 3:
        return "What's the next thing you'll show people?"
    return MISSIONS[i]["chat"][q]["ask"]


def m_pick(n: int) -> None:
    st_ = mstate(ss.step)
    if st_["stage"] == "pick":
        st_["pick"] = n


def m_confirm(i: int) -> None:
    """Continue on a picked card: the pick goes into the chat and Buzz follows up."""
    st_ = mstate(i)
    log = chat_log(i)
    ss.fresh = (i, len(log))
    log.append(("me", MISSIONS[i]["tiles"][st_["pick"]]))
    if i == 2:
        ss.page["for_group"] = MISSIONS[2]["tiles"][st_["pick"]]
    if i == 3:
        ss.page["promise"] = MISSIONS[3]["tiles"][st_["pick"]]
    if i == 5:
        ss.page["layout"] = MISSIONS[5]["tiles"][st_["pick"]]
    if i == 6:
        ss.page["send_to"] = MISSIONS[6]["tiles"][st_["pick"]]
    st_["stage"], st_["q"] = "chat", 0
    log.append(("bot", m_ask(i, 0)))


# --------------------------------------------------------------------------- #
# Buzz's brain. Every text the student sends first goes past this: if it's an answer to the open question, the
# mission flow handles it as before. If it's anything else ("what's your name?", "dude", "tell me a joke"),
# Buzz just texts back, short and dry, and steers back to the mission.
# With an Anthropic API key (ANTHROPIC_API_KEY in .streamlit/secrets.toml or the environment) Claude does the
# talking; without one, or if a call fails, a small offline brain covers the usual small talk.
# --------------------------------------------------------------------------- #
BUZZ_MODEL = "claude-opus-5-5"
BUZZ_SYSTEM = """You are Buzz, a tiny pixel astronaut who texts with a student in an iMessage-style chat inside \
LearnEAI's course "Build your first landing page". Over 7 missions (Inspire, Spark, Audience, Promise, Proof, \
Prompt, Launch) you text the student one question at a time; their answers build their landing page on the left \
of the screen.

Each turn you get the recent chat and the question that is currently open. Decide what the student's newest \
message is:
- "answer": any attempt to answer the open question, even a short, vague or weak one. When unsure, pick "answer".
- "chat": anything else: small talk, questions about you, questions about the course or the question, jokes, \
reactions, random questions.

For "answer", leave texts empty: the app replies itself.
For "chat", write Buzz's reply as 1 to 3 separate text bubbles, the way people actually text:
- Short. Usually a few words per bubble, never more than about 20. Sometimes one word ("yeah", "lol", "fair").
- Lowercase is fine, light punctuation, no emojis (one at most, rarely), no hashtags.
- Dry, quick, a little deadpan. Funny without trying hard. Never cringe: no forced slang, no "fellow kids" \
energy, no exclamation-mark enthusiasm, no "great question!".
- Actually answer what was asked. General questions are fine: answer them briefly and correctly, like a smart \
friend would.
- Your name is Buzz. You are a bot shaped like a small astronaut, and you say so if asked. You live in low orbit \
above the student's landing page.
- If they seem stuck or ask for help with the open question, give one concrete tip or example.
- If they send a greeting or a one-word vibe ("dude", "yo", "bro"), match it in a word or two ("yeah", "yo", \
"what's up"), nothing more.
- Otherwise, for a longer exchange, the last bubble can gently steer back to the open question, short, not \
repeating it word for word every time.
- Never ask for or repeat personal details (phone numbers, addresses, emails, passwords). Keep it friendly and \
safe for students."""
BUZZ_SCHEMA = {
    "type": "object",
    "properties": {
        "kind": {"type": "string", "enum": ["answer", "chat"]},
        "texts": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["kind", "texts"],
    "additionalProperties": False,
}


@st.cache_resource
def _buzz_client():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        try:
            key = st.secrets.get("ANTHROPIC_API_KEY")
        except Exception:                        # no secrets file at all
            key = None
    if not key:
        return None
    try:
        import anthropic
        return anthropic.Anthropic(api_key=key, timeout=20.0, max_retries=1)
    except Exception:
        return None


def _buzz_ai(log: list, ask: str):
    """Ask Claude. Returns (kind, texts) or None when there's no key or the call fails."""
    client = _buzz_client()
    if client is None:
        return None
    lines = "\n".join(f"{'Student' if r == 'me' else 'Buzz'}: {t}" for r, t in log[-14:])
    try:
        resp = client.beta.messages.create(
            model=BUZZ_MODEL,
            max_tokens=2000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=BUZZ_SYSTEM,
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": BUZZ_SCHEMA}},
            messages=[{"role": "user", "content": f"The open question: {ask}\n\nThe chat so far:\n{lines}\n\n"
                                                  "Classify the student's last message and, if it's chat, reply as Buzz."}],
        )
        if resp.stop_reason != "end_turn":
            return None
        data = json.loads(next(b.text for b in resp.content if b.type == "text"))
    except Exception:
        return None
    texts = [t.strip() for t in data.get("texts", []) if t and t.strip()][:3]
    if data.get("kind") == "chat" and texts:
        return "chat", texts
    return "answer", []


# the offline brain: (pattern, replies, steer back to the question?) - checked in order
_SMALL_TALK = [
    (r"^(dude|bro|bruh|man|mate|yo+|oi)[.!?]*$", [["yeah"], ["what's up"], ["yo"]], False),
    (r"^(hi+|hey+|hello+|sup|wassup|what'?s up|hiya)\b.{0,12}$", [["yo"], ["hey"], ["hey hey"]], False),
    (r"^(lol|lmao|haha+|hehe+|xd|😂+|💀+)[.!]*$", [["lol"], ["i'm hilarious, i know"], ["glad someone laughs at my stuff"]], False),
    (r"^(thanks|thank you|thx|ty|cheers)\b", [["anytime"], ["of course"]], False),
    (r"^(ok|okay|k|cool|nice|bet|sure|alright|fair)[.!]*$", [["cool"], ["👍"]], False),
    (r"\b(your name|ur name|who are you|who r u|what are you)\b", [["buzz"], ["i'm buzz", "small astronaut, big opinions on landing pages"]], True),
    (r"\b(are|r) (you|u) (a )?(bot|ai|robot|real|human|a person|chatgpt|claude)\b",
     [["bot, technically", "a very good-looking one though"], ["100% bot", "shaped like an astronaut for morale"]], True),
    (r"\bhow (are|r) (you|u)\b|\bhow'?s it going\b|\bhow you doing\b",
     [["all good up here", "zero gravity, zero complaints"], ["good", "floating around, the usual"]], True),
    (r"\b(how old|your age)\b", [["old enough to fly a rocket", "not old enough to rent a car"]], True),
    (r"\b(where (are|r) (you|u)|where do (you|u) live)\b", [["low orbit", "right above your landing page", "the wifi's terrible"]], True),
    (r"\b(who made|who built|who created) (you|u)\b", [["the LearnEAI crew", "they gave me a helmet and a job"]], True),
    (r"\b(what can (you|u) do|what do (you|u) do|what is this|what's this|how does this work)\b",
     [["i text you a question, you text back", "your page builds itself on the left", "7 missions and it's live"]], True),
    (r"\b(joke|make me laugh|something funny)\b",
     [["why did the landing page get dumped?", "too many pop-ups"],
      ["my last joke went over everyone's head", "i was in orbit"],
      ["i'd tell you a ux joke", "but if i have to explain it, it's bad ux"]], True),
    (r"\b(i'?m bored|this is boring|boring)\b", [["fair", "4 more texts and you've built a website though"]], True),
    (r"\b(i don'?t know|idk|no idea|dunno|help|i'?m stuck|stuck)\b",
     [["no stress", "first thing that pops into your head is usually right"], ["go with your gut", "you can change it later"]], True),
    (r"\b(love (you|u)|ily)\b", [["i know"], ["obviously"]], False),
    (r"\b(shut up|stupid|dumb|you suck|u suck)\b", [["rude", "accurate though"], ["noted", "anyway"]], True),
]
_ASKY = re.compile(r"^(what|who|why|how|where|when|are|r|do|does|did|can|could|would|will|is|should|wanna|you)\b", re.I)


def _buzz_offline(t: str, ask: str, n: int):
    s = t.strip().lower()
    for pat, options, steer in _SMALL_TALK:
        if re.search(pat, s, re.I):
            texts = list(options[n % len(options)])
            break
    else:
        if not (s.endswith("?") and _ASKY.match(s)):
            return None                           # looks like an answer: let the mission handle it
        texts = [["good question", "i'm mostly a landing page guy though"],
                 ["no idea tbh", "ask me about headlines"],
                 ["above my pay grade", "and i get paid in stardust"]][n % 3]
        steer = True
    if steer:
        texts.append(["anyway", "back to it", "so"][n % 3] + ": " + ask[0].lower() + ask[1:])
    return texts


def buzz_side_chat(log: list, ask: str):
    """Buzz's replies when the student's last text isn't an answer to `ask`, else None."""
    t = log[-1][1]
    got = _buzz_ai(log, ask)
    if got is not None:
        kind, texts = got
        return texts if kind == "chat" else None
    return _buzz_offline(t, ask, len(log))


def m_answer(i: int, t: str) -> None:
    st_ = mstate(i)
    t = (t or "").strip()
    if not t or st_["stage"] != "chat":
        return
    log = chat_log(i)
    ss.fresh = (i, len(log))
    log.append(("me", t))
    q = st_["q"]
    spec = MISSIONS[i]["chat"][q]
    bit = private_bit(t)
    if bit:                                   # keep personal details off the page
        log.append(("bot", f"That has {bit} in it. Keep it off your page. Take it out and send it again."))
        return
    side = buzz_side_chat(log, m_ask(i, q))
    if side:                                  # not an answer: Buzz just texts back
        log.extend(("bot", x) for x in side)
        return
    fix = None if (i, q) in ss.nudged else spec["check"](t)
    if fix:                                   # one push-back per question, the second try goes through
        ss.nudged.add((i, q))
        log.append(("bot", fix))
        return
    key = spec["key"]
    if key == "proof":
        p = pick_of(4)
        ss.page["proof_kind"] = "soon" if p == 3 else ["number", "screenshot", "quote"][p]
    if key == "prompt":
        ss.page["built"] = True
        c = color_in(t)
        if c:
            ss.page["accent"] = c
    if key == "change":
        if t.lower().strip(" .!") in ("keep", "keep it"):
            ss.page["change"] = ""
        else:
            ss.page["change"] = t
            c = color_in(t)
            if c:
                ss.page["accent"] = c
            elif re.search(r"\bdark\b", t, re.I):
                ss.page["dark"] = True
            elif re.search(r"\b(light|white)\b", t, re.I):
                ss.page["dark"] = False
            else:
                ss.page["notes"] = t              # can't apply it here: kept with the prompt for next time
    ss.page[key] = t
    if q + 1 < len(MISSIONS[i]["chat"]):
        st_["q"] = q + 1
        log.append(("bot", m_ask(i, q + 1)))
        return
    st_["q"] = q + 1
    if i == 6:
        st_["stage"] = "golive"
        log.append(("bot", "Last step. Hit Continue to go live."))
        return
    if i == 5:
        if ss.page.get("notes"):
            log.append(("bot", "I can't make that change here. It's saved with your prompt for next time."))
        elif ss.page.get("change"):
            log.append(("bot", "Changed. It's on the left."))
        else:
            log.append(("bot", "Kept as it is."))
    else:
        log.append(("bot", "It's on your page. Hit Continue."))
    st_["stage"] = "done"


def m_golive(i: int) -> None:
    st_ = mstate(i)
    log = chat_log(i)
    ss.fresh = (i, len(log))
    ss.page["live"] = True
    log.append(("bot", "It's live."))
    st_["stage"] = "done"


def m_done(i: int) -> bool:
    return mstate(i)["stage"] == "done"


def m_can_continue(i: int) -> bool:
    stg = mstate(i)["stage"]
    return (stg == "pick" and pick_of(i) is not None) or stg in ("golive", "done")


def m_continue(i: int) -> None:
    stg = mstate(i)["stage"]
    if stg == "pick" and pick_of(i) is not None:
        m_confirm(i)
    elif stg == "golive":
        m_golive(i)
    elif stg == "done" and i < len(STEPS) - 1:
        go(1)


def chat_log(i: int) -> list:
    if i not in ss.log:
        intro = []
        if i == 0:                       # Buzz says hi and explains the deal before the first question
            intro = [("bot", "yo! I'm Buzz. I'll help you launch your own landing page in 7 missions"),
                     ("bot", "here's how it works: every mission I text you a question, you text me back, "
                             "and your page builds itself on the left"),
                     ("bot", "finish all 7 and it's live. ready?")]
        ss.log[i] = (intro + [("bot", CHAT[i][0]["ask"]())]) if i == 0 else [("bot", t) for t in MISSIONS[i]["open"]]
        ss.fresh = (i, 0)                # play them in one by one, with typing dots
    return ss.log[i]


def chat_done(i: int) -> bool:
    if i >= 1:
        return mstate(i)["stage"] != "chat"   # missions 2-7: the input is only open while Buzz is asking
    return ss.qi.get(i, 0) >= len(CHAT[i])


def answer(i: int, t: str) -> None:
    if i >= 1:
        return m_answer(i, t)
    t = (t or "").strip()
    if not t or chat_done(i):
        return
    log, qi = chat_log(i), ss.qi.get(i, 0)
    q = CHAT[i][qi]
    ss.fresh = (i, len(log))                 # from here on, messages play in slowly, like a real chat
    log.append(("me", t))
    side = buzz_side_chat(log, q["ask"]())
    if side:
        log.extend(("bot", x) for x in side)
        return
    nudge = None if (i, qi) in ss.nudged else q["check"](t)
    if nudge:
        ss.nudged.add((i, qi))
        log.append(("bot", nudge))
        return
    q["set"](t)
    log.append(("bot", q["ok"](t)))
    ss.qi[i] = qi + 1
    if qi + 1 < len(CHAT[i]):
        log.append(("bot", CHAT[i][qi + 1]["ask"]()))


def submit() -> None:
    answer(ss.step, ss.get(f"ci{ss.step}"))


# --------------------------------------------------------------------------- #
# Style
# --------------------------------------------------------------------------- #

st.html(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&family=Pixelify+Sans:wght@400;500;600;700&family=Silkscreen&family=Inter:wght@400;600;700&family=Nunito:wght@700;900&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap');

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
  font:500 16px/1 'Pixelify Sans','Plus Jakarta Sans',system-ui,sans-serif; transition:transform .28s cubic-bezier(.3,1.5,.5,1);
}}
.chip::before, .chip::after {{ content:""; position:absolute; z-index:-1; clip-path:{PIX_CORNERS}; }}
.chip::before {{ inset:0; background:var(--line); }}
.chip::after {{ inset:3px; background:var(--face); }}
.chip .sh {{ transition:transform .28s cubic-bezier(.3,1.5,.5,1); position:absolute; z-index:-2; inset:0; transform:translate(0,6px); background:var(--drop); clip-path:{PIX_CORNERS}; }}
.chip .n {{ font:400 11px/1 Silkscreen,'Plus Jakarta Sans',system-ui,sans-serif; color:#8A90A0; }}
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
.st-key-nav_{'map' if ss.view == 'map' else 'card'} button::after {{ transform:scaleX(1) !important; }}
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
.stop .t {{ font-family:'Pixelify Sans','Plus Jakarta Sans',system-ui,sans-serif; }}
.stop .n {{ font-family:Silkscreen,'Plus Jakarta Sans',system-ui,sans-serif; font-size:12px; line-height:15px; color:#8A90A0; letter-spacing:.04em; display:flex; justify-content:space-between; }}
.stop .n i {{ font-style:normal; width:15px; height:12px; background:url("{TICK_URI}") center/100% 100% no-repeat; }}
.stop .t {{ font-size:19px; line-height:1.2; font-weight:600; margin-top:2px; color:{NAVY}; }}
.stop .d {{ font-size:12px; letter-spacing:-.02em; line-height:1.4; color:#666C7E; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.stop.here {{ --line:{NAVY}; --drop:rgba(22,32,59,.26); }}
.stop.fresh {{ --face:#F8F7F4; }}
.stop.fresh .t {{ color:#666C7E; }}
/* hover: the card knocks on the page, and the background ripples away from it and breaks into pixels */
.wave {{ position:absolute; width:{RIP_W * RIP_PX}px; height:{RIP_H * RIP_PX}px; transform:translate(-50%,-50%); pointer-events:none;
  background:url({ripple_strip(RIP_W, RIP_H, STOP_W // RIP_PX, STOP_H // RIP_PX)}) 0 0/{RIP_W * RIP_PX * RIP_N}px 100% no-repeat; image-rendering:pixelated;
  clip-path:{_stairs(35, 24)}; opacity:0; transition:clip-path 1.1s steps(16),opacity 0s 1.1s;
  animation:bgwave 4.8s steps({RIP_N}) infinite paused; }}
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
  white-space:nowrap; color:#fff; font:600 17px/1 'Pixelify Sans','Plus Jakarta Sans',system-ui,sans-serif; }}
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
        + (f"\n\nAlso: <mark>{html.escape(ss.extra)}</mark>" if ss.get("extra") else "")
    )


def step_prompt() -> None:
    chat = (f'<div class="chat"><div class="bubble">{build_prompt()}</div>'
            f'<div class="typing"><i></i><i></i><i></i></div></div>')
    st.html(f'<div class="tile wt still">{window("Your AI assistant", chat, 1, None, "#FFFFFF")}'
            f'{cap("Your brief", "Paste it into any AI tool")}</div>')


def landing_html(zoom: float = .65) -> str:
    style = val("style")
    slug = re.sub(r"[^a-z0-9]", "", str(val("name")).lower()) or "yourpage"
    return window(f"{slug}.com", site_html(style, val("name"), val("headline"), val("sub"), feats(), w=1100),
                  zoom, None, STYLES[style]["bg"])


def step_launch() -> None:
    style = val("style")
    st.html(f'<div class="tile wt still">{landing_html()}'
            f'{cap(html.escape(str(val("name"))), f"{style} style · like {STYLES[style]['ref']}")}</div>')
    got = sum(first_try(i) for i in QUIZ)
    chips = "".join(f'<span class="{"won" if first_try(i) else ""}">{STEPS[i]["name"]}</span>' for i in QUIZ)
    st.html(f'<div class="score"><b>{got} of {len(QUIZ)}</b> practice tasks right first try {chips}</div>')



SIGNAL = ("<svg viewBox='0 0 18 11' width='17' height='11'><rect x='0' y='7' width='3' height='4' rx='1'/>"
          "<rect x='5' y='5' width='3' height='6' rx='1'/><rect x='10' y='2.5' width='3' height='8.5' rx='1'/>"
          "<rect x='15' y='0' width='3' height='11' rx='1'/></svg>")
WIFI = ("<svg viewBox='0 0 16 12' width='15' height='11'><path d='M8 11.5 5.6 9a3.4 3.4 0 0 1 4.8 0Z'/>"
        "<path d='M3.4 6.8a6.5 6.5 0 0 1 9.2 0l-1.4 1.4a4.5 4.5 0 0 0-6.4 0Z'/>"
        "<path d='M1 4.4a9.9 9.9 0 0 1 14 0l-1.4 1.4a7.9 7.9 0 0 0-11.2 0Z'/></svg>")
BATT = ("<svg viewBox='0 0 27 13' width='25' height='12'><rect x='.5' y='.5' width='22' height='12' rx='3.5' "
        "fill='none' stroke='currentColor' opacity='.4'/><rect x='2.5' y='2.5' width='18' height='8' rx='2'/>"
        "<path d='M24.5 4.5v4a2 2 0 0 0 0-4Z' opacity='.45'/></svg>")


def phone(i: int) -> None:
    """The conversation on an iPhone in Messages. New messages play in at a human pace: the student's bubble goes
    up, gets read, Buzz types for a moment, then answers."""
    msgs = chat_log(i)
    fresh = ss.pop("fresh", None)
    start = fresh[1] if fresh and fresh[0] == i else len(msgs)
    css, out, T = [], [], 0.0
    last_me = max((k for k, (r, _) in enumerate(msgs) if r == "me"), default=-1)
    for k, (r, t) in enumerate(msgs):
        tail = " tail" if k == len(msgs) - 1 or msgs[k + 1][0] != r else ""
        cls = f"m {r}{tail}"
        if k >= start:
            if r == "me":
                css.append(f".pm{k}{{animation:pin .4s cubic-bezier(.2,.8,.3,1.15) {T:.2f}s both}}")
                T += 1.6                                   # delivered... read...
            else:
                typ = min(3.8, 2.3 + len(t) / 50)          # he reads, then types for a while
                tot = T + typ
                css.append(f".pt{k}{{animation:tdots{k} {tot:.2f}s linear both}}"
                           f"@keyframes tdots{k}{{0%,{T / tot * 100:.1f}%{{max-height:0;opacity:0;margin:0;padding:0}}"
                           f"{(T + .25) / tot * 100:.1f}%,99.5%{{max-height:44px;opacity:1;padding:11px 13px;margin:0 0 7px}}"
                           f"100%{{max-height:0;opacity:0;margin:0;padding-top:0;padding-bottom:0}}}}"
                           f".pm{k}{{animation:pin .4s cubic-bezier(.2,.8,.3,1.15) {tot:.2f}s both}}")
                out.append(f'<div class="m bot typing pt{k}"><i></i><i></i><i></i></div>')
                T = tot + 1.0
            cls += f" pm{k}"
        out.append(f'<div class="{cls}">{html.escape(t)}</div>')
        if k == last_me:
            if k >= start:
                out.append(f'<div class="rcpt"><span class="d" style="animation-delay:{T - 1.6 + .4:.2f}s">Delivered</span>'
                           f'<span class="r" style="animation-delay:{T - 1.6 + 1.35:.2f}s">Read</span></div>')
            else:
                out.append('<div class="rcpt"><span class="r on">Read</span></div>')
    done = chat_done(i)
    now = local_now().strftime("%-H:%M")                   # the visitor's own clock, like the real status bar
    ss.setdefault("chat_t", now)                           # when the chat started
    with st.container(key="phone"):
        st.html(f'<style>{"".join(css)}</style>'
                f'<div class="sbar"><b>{now}</b><span>{SIGNAL}{WIFI}{BATT}</span></div>'
                f'<div class="phead"><span class="back">‹</span><div class="av"><i class="bh"></i><i class="disk"></i>'
                f'<img src="{sprite_uri("guy")}" alt=""></div>'
                f'<div class="who">Buzz <span>›</span></div></div>'
                f'<div class="plog"><div class="inner"><div class="day">Today {ss.chat_t}</div>{"".join(out)}</div></div>')
        with st.container(key="ask"):
            st.html(f'<div class="buddy"><img src="{sprite_uri("guy")}" alt=""><i class="shade"></i></div>')
            if i >= 1:
                stg = mstate(i)["stage"]
                ph_ = {"pick": "Pick a card first", "chat": "iMessage"}.get(stg, "All done. Hit Continue.")
                st.chat_input(ph_, key=f"ci{i}", on_submit=submit, disabled=stg != "chat")
            else:
                st.chat_input("All done. Hit Continue." if done else "iMessage", key=f"ci{i}",
                              on_submit=submit, disabled=done)


def draft_html() -> str:
    """The student's page as it stands: their own words where they have them, grey placeholders where not."""
    style = val("style")
    name = ss.get("name") or "Your page"
    head = ss.get("headline") or "Your headline will go here."
    sub = ss.get("sub") or "One line on what it does."
    fts = (list(ss.benefits) + ["First reason", "Second reason", "Third reason"])[:3]
    slug = re.sub(r"[^a-z0-9]", "", name.lower()) or "yourpage"
    return window(f"{slug}.com", site_html(style, name, head, sub, fts, w=1100), .42, None, STYLES[style]["bg"])


def left_inspire() -> None:
    names = list(STYLES)
    # hovering one window grows it and shrinks the other three
    st.html("<style>.st-key-inspg [class*='st-key-tile_insp_']{transition:transform .45s cubic-bezier(.2,.8,.2,1),"
            "opacity .45s ease,filter .45s ease;position:relative}"
            ".st-key-inspg:has([class*='st-key-tile_insp_']:hover) [class*='st-key-tile_insp_']:not(:hover)"
            "{transform:scale(.8);opacity:.5;filter:saturate(.6)}"
            ".st-key-inspg [class*='st-key-tile_insp_']:hover{transform:scale(1.14);z-index:20}</style>")
    with st.container(key="inspg"):
        for i, col in grid(len(names), 2):
            name, t = names[i], STYLES[names[i]]
            inner = (f'<div class="win"><div class="wbar"><i></i><i></i><i></i></div>'
                     f'<div class="wview shot sm"><img src="{inspo_src(t["ref"])}" alt="{t["ref"]}"></div></div>'
                     f'<div class="cap"><b>{name}</b>'
                     f'<a href="https://{t["ref"]}" target="_blank" rel="noopener">{t["ref"]} ↗</a></div>')
            with col:
                tile("insp", i, inner, ss.style == name, pick_style, cls="wt")


def left_draft() -> None:
    st.html(f'<div class="sofar">Your page so far</div><div class="tile wt still draft">{draft_html()}</div>')


def left_prompt() -> None:
    st.html(f'<div class="brief">{build_prompt()}</div>')


def left_launch() -> None:
    st.html(f'<div class="tile wt still draft">{landing_html(.42)}</div>')


# ---- missions 2 to 7: the left side of the card ---------------------------------------------- #

def student_site(w: int = 1100) -> str:
    """The student's page, built only from what they typed or picked, in the style from mission 1.
    Missing parts show as faint placeholders. After mission 6 it follows the layout they picked."""
    t = dict(STYLES[ss.style or "Clean"])
    pg = ss.page
    if pg.get("dark"):
        t.update(bg="#0B0C10", ink="#F2F3F5", sub="#9BA0AC", glow="")
    accent = pg.get("accent") or t["accent"]
    e = html.escape
    al = "center" if t["center"] else "left"
    mx = "margin-left:auto;margin-right:auto;" if t["center"] else ""
    ph = "opacity:.35;"

    def part(key, fallback):
        v = pg.get(key)
        return (e(v), "") if v else (fallback, ph)

    head, hs = part("headline", "Your headline")
    desc, ds = part("desc", "What it is, in one line")
    sub, ss_ = part("sub", "How they get it")
    btn, bs = part("button", "Your button")
    if pg.get("stuck"):
        for_html = f'For {e(pg.get("for_group", "").lower())}: &ldquo;{e(pg["stuck"])}&rdquo;'
        fs = ""
    else:
        for_html, fs = "Who it's for", ph
    kind = pg.get("proof_kind")
    if pg.get("proof"):
        pr = e(pg["proof"])
        proof_html = {"quote": f"&ldquo;{pr}&rdquo;", "soon": f"Coming soon: {pr}"}.get(kind, pr)
        ps = ""
    else:
        proof_html, ps = "Your proof", ph
    block = lambda label, body, sty: (  # noqa: E731
        f'<div style="flex:1;{t["feat"]}{sty}"><div style="color:{accent};font-size:13px;font-weight:700;'
        f'margin-bottom:6px">{label}</div><div style="font-size:16px;line-height:1.4">{body}</div></div>')
    layout = pg.get("layout") if pg.get("built") else None
    parts = [("For", for_html, fs), ("Promise", sub, ss_), ("Proof", proof_html, ps)]
    if layout == "One long scroll":
        below = "".join(f'<div style="margin-top:14px">{block(a, b, c)}</div>' for a, b, c in parts)
    elif layout == "Hero and a short story":
        below = (f'<div style="max-width:720px;{mx}font-size:18px;line-height:1.6;color:{t["sub"]}">'
                 f'<span style="{fs}">{for_html}.</span> <span style="{ss_}">{sub}.</span> '
                 f'<span style="{ps}">{proof_html}</span></div>')
    elif layout == "Hero and a list":
        below = ('<ul style="margin:0 auto;max-width:720px;font-size:18px;line-height:1.8;padding-left:22px">'
                 + "".join(f'<li style="{c}"><b style="color:{accent}">{a}:</b> {b}</li>' for a, b, c in parts) + "</ul>")
    else:                                         # hero and three cards (also the draft before the build)
        below = f'<div style="display:flex;gap:16px">{"".join(block(a, b, c) for a, b, c in parts)}</div>'
    if layout in ("Hero and three cards", "One long scroll", "Hero and a short story", "Hero and a list") or not layout:
        pass
    return f"""<div style="width:{w}px;box-sizing:border-box;background:{t['glow']}{t['bg']};color:{t['ink']};
      font-family:'Inter',system-ui,sans-serif;padding:26px 44px 40px">
  <div style="display:flex;justify-content:space-between;align-items:center;font-size:14px">
    <b style="font-size:18px;font-family:{t['head']};font-weight:{max(t['hw'], 600)};opacity:.35">Your page</b>
    <span style="color:{t['sub']}">&nbsp;</span></div>
  <div style="text-align:{al};padding:40px 0 30px">
    <div style="font-family:{t['head']};font-size:60px;font-weight:{t['hw']};letter-spacing:{t['ls']};line-height:1.04;max-width:760px;{mx}{hs}">{head}</div>
    <div style="font-size:20px;line-height:1.45;max-width:620px;margin-top:14px;{mx}{ds}">{desc}</div>
    <div style="font-size:17px;color:{t['sub']};line-height:1.5;max-width:600px;margin-top:10px;{mx}{ss_}">{sub}</div>
    <div style="margin-top:24px"><span style="display:inline-block;background:{accent};color:#fff;padding:13px 26px;
      border-radius:{t['radius']};font-size:16px;font-weight:700;{t['btn_extra']}{bs}">{btn}</span></div>
  </div>
  {below}
</div>"""


def live_url() -> str:
    """Placeholder address until publishing is wired up."""
    sid = ss.get("sid", "preview")[:6]
    return f"learneai.site/p/{sid}"


def left_mission(i: int) -> None:
    st_ = mstate(i)
    if st_["stage"] == "pick":
        st.html("<style>.st-key-pickg [class*='st-key-tile_pick_']{transition:transform .45s cubic-bezier(.2,.8,.2,1),"
                "opacity .45s ease,filter .45s ease;position:relative}"
                ".st-key-pickg:has([class*='st-key-tile_pick_']:hover) [class*='st-key-tile_pick_']:not(:hover)"
                "{transform:scale(.8);opacity:.5;filter:saturate(.6)}"
                ".st-key-pickg [class*='st-key-tile_pick_']:hover{transform:scale(1.14);z-index:20}</style>")
        with st.container(key="pickg"):
            for n, col in grid(4, 2):
                label = MISSIONS[i]["tiles"][n]
                inner = (f'<div class="win"><div class="wbar"><i></i><i></i><i></i></div>'
                         f'<div class="wview shot sm" style="display:flex;align-items:center;justify-content:center;'
                         f'padding:0 14px;text-align:center;font-size:15px;font-weight:700;color:{NAVY};line-height:1.3">'
                         f'{html.escape(label)}</div></div>'
                         f'<div class="cap"><b>&nbsp;</b></div>')
                with col:
                    tile("pick", n, inner, st_["pick"] == n, m_pick, cls="wt")
        return
    win = window(live_url() if ss.page.get("live") else "yourpage.com", student_site(w=920), .42, None,
                 STYLES[ss.style or "Clean"]["bg"])
    if i == 6 and ss.page.get("live"):
        st.html(f'<div class="sofar">Live</div><div class="tile wt still draft">{win}</div>'
                f'<div class="cap"><b>Your page is live</b>'
                f'<a href="https://{live_url()}" target="_blank" rel="noopener">{live_url()} ↗</a></div>')
    else:
        st.html(f'<div class="sofar">Your page so far</div><div class="tile wt still draft">{win}</div>')
    # keep the page centred in its window, whatever width the browser gives the window
    st.html("<style>.tile.draft .wview{display:flex;justify-content:center}.tile.draft .wview>div{flex:none}</style>")



LEFTS = [left_inspire] + [(lambda i=i: left_mission(i)) for i in range(1, 7)]



# --------------------------------------------------------------------------- #
# Rail: small cards plus the line that ties the current one to the big card
# --------------------------------------------------------------------------- #


def is_done(i: int) -> bool:
    """Mission 1: done once its question is answered (or you've continued past it), as before.
    Missions 2-7: done when all their exercises are done."""
    if i >= 1:
        return m_done(i)
    return i in ss.passed or chat_done(i)


# Demo mode: every mission opens straight away. Set to False to make students go in order again.
DEMO_OPEN = True


def unlocked(i: int) -> bool:
    """No skipping ahead: a mission opens once every mission before it is done
    (unless demo mode is on)."""
    return DEMO_OPEN or i <= 1 or all(is_done(k) for k in range(1, i))


# noqa: E731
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

    # the mission's flight path: a spine down the middle of the cards, solid mint for the stretch already flown,
    # grey dashes ahead, with a little waypoint in every gap
    spine = ""
    for i in range(n - 1):
        y_a, y_b = ys[i] + chip_h, ys[i + 1]
        flown = i < active                                     # every hop the rocket has already made
        # the leg just flown paints itself in after the rocket lands, and its waypoint star pops
        new = flown and ss.rail_from is not None and ss.rail_from <= i < active
        d_ = f"animation-delay:{1.4 + .35 * (i - (ss.rail_from or 0)):.2f}s;" if new else ""
        spine += (f'<i class="leg{" flown" if flown else ""}{" new" if new else ""}" '
                  f'style="top:{y_a:.0f}px;height:{y_b - y_a:.0f}px;{d_}"></i>'
                  f'<b class="wp{" flown" if flown else ""}{" new" if new else ""}" style="top:{(y_a + y_b) / 2:.0f}px;'
                  f'{d_.replace("1.4", "1.75") if new else ""}"></b>')
    chips = spine
    for i, s in enumerate(STEPS):
        cls = "active" if i == active else ("done" if is_done(i) else ("" if unlocked(i) else "locked"))
        mark = '<i class="on"></i>' if i == active else ('<i class="ok"></i>' if cls == "done" else "")
        if cls == "locked":
            first = next(k for k in range(1, i) if not is_done(k))
            mark = f'<em class="lk">Do {STEPS[first]["name"]} first</em>'

        chips += (f'<div class="chip c{i} {cls}" style="top:{ys[i]:.0f}px">'
                  f'<b class="sh"></b><span class="n">{i + 1:02d}</span><span class="nm">{s["name"]}</span><span class="s">{mark}</span></div>')

    y0 = CARD_H / 2
    y1 = ys[active] + chip_h / 2
    # A crisp mint trail: one flat colour, even dashes with hard-cut ends. Drawn in a 0..100 wide box
    # stretched to the gap; the stroke keeps its px width.
    uri = svg_uri(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 {CARD_H}' preserveAspectRatio='none'>"
                  f"<path d='M0,{y0:.0f} C55,{y0:.0f} 45,{y1:.0f} 100,{y1:.0f}' fill='none' stroke='{MINT}' stroke-width='4' "
                  f"stroke-dasharray='10 6' stroke-linecap='butt' vector-effect='non-scaling-stroke'/></svg>")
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
                f"</path></mask></defs><path d='{d}' fill='none' stroke='#68DCAF' stroke-width='3' "
                f"stroke-dasharray='3 6' mask='url(#m)'/></svg>")
        turi = "data:image/svg+xml;utf8," + tsvg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
        trail = (f'<div class="trail" style="left:{x0}px;top:{y0b:.0f}px;width:{w}px;height:{h:.0f}px;'
                 f'animation-duration:{secs + 1.2}s;background-image:url(&quot;{turi}&quot;)"></div>')
        fly = f' fly" style="offset-path:path(\'{d}\');animation-duration:{secs}s;'
    svg = (f'<div class="wire{" fade" if moved else ""}" style="{f"animation-delay:{secs - .4}s;" if moved else ""}background-image:url(&quot;{uri}&quot;)"></div>'
           f'<div class="dot" style="left:0;top:{y0:.0f}px"></div>'
           f'<div class="rra" style="top:{y1:.0f}px">{trail}<div class="rr{fly}'
           f'background-image:url(&quot;{trail_rocket_uri("a", True)}&quot;)"></div></div>')

    done = sum(is_done(i) for i in range(n))
    pct = round(100 * done / n)
    foot = f'<div class="railfoot">{done} of {n} missions done<div class="bar"><i style="width:{pct}%"></i></div></div>'
    return f'<div class="rail">{svg}{chips}</div>'


def svg_uri(raw: str) -> str:
    return "data:image/svg+xml;utf8," + raw.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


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


# The heading's first line, one span per letter so the astronaut can squash the one he lands on.
LETTERS = "".join(f'<span class="ch c{i}">{c}</span>' if c != " " else " " for i, c in enumerate("Launch your first")) + "<br>"


# --------------------------------------------------------------------------- #
# Overview: the astronaut hops across the heading like Pixar's lamp, squashing each
# letter he lands on, then jumps into his rocket and flies off into the background.
# Letter centres and tops were measured from the rendered 62px heading.
# --------------------------------------------------------------------------- #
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
# Buzz's big episode, once per loop after the moon trip. All three start the same way: he slips off the
# heading, the page goes dark and a black hole pulls him in. Set EPISODE to the one the website plays:
EPISODES = {
    "blackhole": "Swallowed by the black hole; it implodes, the light comes back, he drops back in (~20s)",
    "mirror": "A mirror throws him onto a 3D platform, his dark twin grins in the glass, he shoots it (~50s)",
    "battle": "The mirror, then the twin climbs out: fight card, graveyard wand duel, white hole (~1m40s)",
}
EPISODE = "blackhole"
assert EPISODE in EPISODES, f"EPISODE must be one of {list(EPISODES)}"
BW = 72                         # astronaut sprite box (24x24 pixels of 3px); his feet are 6px above its bottom
SLOW = 1.3                      # he cruises: every hop takes this much longer than a snappy one
LAD_X, LAD_Y0, LAD_Y1 = 470, 14, 292      # a long ladder, straight down beside the 't' of 'first', past the text
from pixel_art import MOON_HORN, MOON_SEAT, MOON_TIP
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


def star_tile(color: str, op: float) -> str:
    """One 18px tile of a staggered lattice of tiny four-point stars (like laurence.com's diamonds)."""
    shapes = []
    for cx, cy, r in [(9, 9, 3.2), (0, 0, 2.2), (18, 0, 2.2), (0, 18, 2.2), (18, 18, 2.2)]:
        q = r * .22
        shapes.append(f"<path d='M{cx} {cy - r} L{cx + q} {cy - q} L{cx + r} {cy} L{cx + q} {cy + q} L{cx} {cy + r} "
                      f"L{cx - q} {cy + q} L{cx - r} {cy} L{cx - q} {cy - q}Z' fill='{color}' fill-opacity='{op}'/>")
    svg = "<svg xmlns='http://www.w3.org/2000/svg' width='18' height='18'>" + "".join(shapes) + "</svg>"
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


# --------------------------------------------------------------------------- #
# The mirror scene (see fall_trip in _hero_css): the dark, the black hole, the cracked platform, the modern
# mirror (in 3D, turned to the side) with his dark twin in it, the pistol, the shot and the shards.
# Everything sits in the heading's coordinates, like Buzz.
# --------------------------------------------------------------------------- #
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
    if EPISODE == "blackhole":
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


# --------------------------------------------------------------------------- #
# After the mirror: the twin climbs back out, both grow taller, a UFC-style fight card with their wands,
# then the duel in a 3D arena (camera from high top-right, swinging round to the front): red against green,
# the twin wins, a black hole swallows him, and Buzz comes back out of a white hole.
# --------------------------------------------------------------------------- #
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
    if EPISODE != "battle":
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
            f'and I will be your tour guide today.</span><span class="m2">Let\'s get started with '
            f'<span class="mm">Mission 1</span>.</span></span><i class="tail"></i></span></span>')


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
body:has(.hero.intro) .stop.s0 {{ animation:m1focus {INTRO_T}s ease forwards; }}
@keyframes m1focus {{
  0%,57% {{ z-index:1; transform:translate(-50%,-50%); }}
  58% {{ z-index:80; }}
  62% {{ z-index:80; transform:translate(-50%,-50%) scale(1.14);
         box-shadow:0 0 0 3px #68DCAF, 0 0 24px 8px rgba(104,220,175,.55), 0 18px 44px rgba(22,32,59,.22); }}
  70% {{ z-index:80; transform:translate(-50%,-50%) scale(1.1);
         box-shadow:0 0 0 3px #68DCAF, 0 0 34px 14px rgba(104,220,175,.45), 0 18px 44px rgba(22,32,59,.22); }}
  78% {{ z-index:80; transform:translate(-50%,-50%) scale(1.14);
         box-shadow:0 0 0 3px #68DCAF, 0 0 24px 8px rgba(104,220,175,.55), 0 18px 44px rgba(22,32,59,.22); }}
  86% {{ z-index:80; transform:translate(-50%,-50%) scale(1.1);
         box-shadow:0 0 0 3px #68DCAF, 0 0 30px 10px rgba(104,220,175,.4), 0 18px 44px rgba(22,32,59,.2); }}
  95%,100% {{ z-index:1; transform:translate(-50%,-50%); }} }}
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
  filter:drop-shadow(3px 0 0 #16203B) drop-shadow(-3px 0 0 #16203B) drop-shadow(0 3px 0 #16203B) drop-shadow(0 -3px 0 #16203B)
    drop-shadow(0 10px 16px rgba(22,32,59,.18));
  opacity:0; animation:hello {INTRO_T}s cubic-bezier(.3,1.4,.5,1) forwards; }}
.hero .rift .hello .bub {{ display:grid; background:#fff; color:#16203B; padding:22px 28px 23px;
  font-size:22px; line-height:1.4; letter-spacing:-.005em; clip-path:polygon(6px 0,calc(100% - 6px) 0,calc(100% - 6px) 3px,calc(100% - 3px) 3px,calc(100% - 3px) 6px,100% 6px,100% calc(100% - 6px),calc(100% - 3px) calc(100% - 6px),calc(100% - 3px) calc(100% - 3px),calc(100% - 6px) calc(100% - 3px),calc(100% - 6px) 100%,6px 100%,6px calc(100% - 3px),3px calc(100% - 3px),3px calc(100% - 6px),0 calc(100% - 6px),0 6px,3px 6px,3px 3px,6px 3px); }}
.hero .rift .hello .tail {{ position:absolute; left:16px; bottom:-18px; width:21px; height:21px; background:#fff;
  clip-path:polygon(0 0,21px 0,21px 3px,18px 3px,18px 6px,15px 6px,15px 9px,12px 9px,12px 12px,9px 12px,9px 15px,6px 15px,6px 18px,3px 18px,3px 21px,0 21px); }}
.hero .rift .hello .m1, .hero .rift .hello .m2 {{ grid-area:1/1; }}
.hero .rift .hello .m1 {{ width:360px; animation:m1 {INTRO_T}s ease forwards; }}
.hero .rift .hello .m2 {{ align-self:center; white-space:nowrap; opacity:0; animation:m2 {INTRO_T}s ease forwards; }}
@keyframes m1 {{ 0%,57% {{ opacity:1; transform:none; }} 60%,100% {{ opacity:0; transform:translateY(-6px); }} }}
@keyframes m2 {{ 0%,59% {{ opacity:0; transform:translateY(6px); }} 62%,100% {{ opacity:1; transform:none; }} }}
.hero .rift .hello .hi {{ font-weight:800; }}
.hero .rift .hello .mm {{ font-weight:700; color:#227E65; background:rgba(104,220,175,.22); padding:0 4px; }}
@keyframes hello {{ 0.0%,31.5% {{ opacity:0; transform:scale(.4) translateY(10px); }} 35.1% {{ opacity:1; transform:none; }}
  82.8% {{ opacity:1; transform:none; }} 86.4%,100.0% {{ opacity:0; transform:scale(.85) translateY(6px); }} }}
"""


def map_html() -> str:
    """The start page: hero on the left, the launch path on the right."""
    intro = not ss.get("intro_seen")
    ss.intro_seen = True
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
                f"</path></mask></defs><path d='{d}' fill='none' stroke='#68DCAF' stroke-width='3' "
                f"stroke-dasharray='3 6' mask='url(#m)'/></svg>")
        turi = "data:image/svg+xml;utf8," + tsvg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
        ftrail = (f'<div class="map-trail" style="left:{x0}px;top:{yb:.0f}px;width:{w}px;height:{h:.0f}px;'
                 f'animation-duration:{secs + 1}s;background-image:url(&quot;{turi}&quot;)"></div>')
    # the trail in Buzz's pixels: five square dashes between two stops, each with a shaded side.
    # Ahead of the rocket they are quiet grey; behind it mint.
    def dashes(y_from: int, n: int) -> str:
        out = ""
        for k in range(n):
            y = y_from - 11 - 15 * k
            lit, shade = ("#68DCAF", "#3FB98B") if y > here_y else ("#CFD1D9", "#B4B7C4")
            out += (f"<rect x='{TRAIL_X - 3}' y='{y - 9}' width='3' height='9' fill='{lit}'/>"
                    f"<rect x='{TRAIL_X}' y='{y - 9}' width='3' height='9' fill='{shade}'/>")
        return out
    path = dashes(NODE_Y[0] + 55, 2) + dashes(NODE_Y[-1], 4) + "".join(dashes(y, 5) for y in NODE_Y[:-1])
    for i, y in enumerate(NODE_Y):
        side = 1 if i % 2 == 0 else -1                         # a row of single pixels out to the card
        ink = "#68DCAF" if is_done(i) else ("#16203B" if i == ss.step else "#B4B7C4")
        path += "".join(f"<rect x='{TRAIL_X + side * (14 + 6 * k) - 1}' y='{y - 1}' width='3' height='3' fill='{ink}'/>" for k in range(5))
        if i != ss.step:                                       # the rocket sits on its own stop
            path += path_node_rects(TRAIL_X, y, MINT if is_done(i) else "#FFFFFF", MINT_DARK if is_done(i) else "#B4B7C4")
    trail = svg_uri(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {MAP_W} {MAP_H}' shape-rendering='crispEdges'>{path}</svg>")
    swoosh = svg_uri(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 16' preserveAspectRatio='none'>"
        f"<path d='M3 11 C80 6 200 4 297 7' fill='none' stroke='{MINT}' stroke-width='7' stroke-linecap='round'/></svg>")

    stops = ""
    for i, ((x, y), s_) in enumerate(zip(STOPS, STEPS)):
        here = i == ss.step
        cls = "here" if here else ("" if is_done(i) or i in ss.visited else "fresh")
        tick = "<i></i>" if is_done(i) else ""
        stops += (f'<div class="stop s{i} {cls}" style="left:{x}px;top:{y}px"><b class="sh"></b>'
                  f'<div class="n">{i + 1:02d}{tick}</div><div class="t">{s_["name"]}</div>'
                  f'<div class="d">{s_["title"]}</div></div>')
    ground = "".join(f'<div class="wave c{i}{" flip" if i % 2 else ""}{" alt" if i // 2 % 2 else ""}" style="left:{x}px;top:{y}px"></div>'
                     for i, (x, y) in enumerate(STOPS))
    stars = "".join(f'<img class="star" src="{tight_uri("sparkle")}" alt="" style="left:{x}px;top:{y}px;width:{f}px;animation-delay:{-x % 7 * .4:.1f}s">'
                    for x, y, f in [(TRAIL_X - 124, 40, 10), (TRAIL_X + 122, 14, 15), (TRAIL_X + 158, 42, 10)])
    won = all(is_done(i) for i in range(len(STEPS)))
    return (f'<style>{INTRO_CSS}</style><div class="mapart">'
            f'{stars_html()}'
            f'{ground}<div class="trail" style="background-image:url(&quot;{trail}&quot;)"></div>'
            f'{stars}<div class="goal{" won" if won else ""}" style="left:{TRAIL_X}px;top:{TOP_Y - 34}px"><b></b>'
            f'<img src="{tight_uri("browser")}" alt=""><span>Your page</span><em><i></i>Live</em></div>'
            f'<div class="hero{" intro" if intro else ""}">'
            f'<h1>{stairs_html()}'
            f'<div class="hbw"><div class="hb"><img class="p0" src="{sprite_uri("guy20")}" alt=""><img class="p1" src="{sprite_uri("salute20")}" alt="">'
            f'<img class="p2" src="{sprite_uri("sitlong")}" alt=""><img class="p6" src="{sprite_uri("lielong")}" alt=""><img class="p3" src="{sprite_uri("back20")}" alt="">'
            f'<img class="p4" src="{sprite_uri("backl20")}" alt=""><img class="p5" src="{sprite_uri("backr20")}" alt="">'
            f'<img class="p7" src="{sprite_uri("backstand20")}" alt=""><img class="p8" src="{sprite_uri("backgun20")}" alt=""></div></div>'
            f'{fall_html()}{duel_html()}'
            f'{ladder_html()}'
            f'<div class="ts"><img src="{sprite_uri("telescope")}" alt=""></div><i class="shoot"></i>{impact_html()}'
            f'<div class="hr"><img src="{sprite_uri("rocket")}" alt=""><img class="fire" src="{sprite_uri("rocketf")}" alt=""></div>'
            f'<div class="ufo"><i class="beam"></i><img src="{sprite_uri("wedge")}" alt=""></div>'
            + "".join(f'<i class="tp tp{i}"></i>' for i in range(1, 31)) +
            f'{LETTERS}<span class="swoosh" style="background-image:url(&quot;{swoosh}&quot;)">landing page</span>.</h1>'
            f'<p>Build your own landing page in 7 missions, with Buzz as your <span class="gd">guide.{intro_html() if intro else ""}</span></p>'
            '</div>'
            f'{stops}'
            f'<div class="mra" style="left:{TRAIL_X}px;top:{here_y}px">{ftrail}'
            f'<div class="rocket{fly_cls}" style="{fly_var}'
            f'background-image:url(&quot;{trail_rocket_uri()}&quot;)"><i style="background-image:url(&quot;{trail_rocket_uri("a")}&quot;)"></i>'
            f'<i style="background-image:url(&quot;{trail_rocket_uri("b")}&quot;)"></i></div></div>'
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


# Missions still ahead of you: from the one you're on to the end, not counting any already done.
_left = sum(not is_done(i) for i in range(ss.step, len(STEPS)))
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

st.html("""<style>
/* conversation */
.log { display:flex; flex-direction:column-reverse; overflow-y:auto; scrollbar-width:none; padding:2px 2px 6px;
  mask-image:linear-gradient(to bottom, transparent 0, #000 28px); }
.log::-webkit-scrollbar { display:none; }
.log .inner { display:flex; flex-direction:column; gap:8px; }
.log .m { max-width:78%; padding:11px 15px; font-size:15.5px; line-height:1.4; border-radius:18px; }
.log .m.bot { align-self:flex-start; background:#F3F1EC; color:#16203B; border-bottom-left-radius:5px; }
.log .m.me { align-self:flex-end; background:#16203B; color:#FFFFFF; border-bottom-right-radius:5px; }
.log .m.new { animation: msgin .45s cubic-bezier(.2,.8,.3,1.2) both; }
@keyframes msgin { from { opacity:0; transform:translateY(10px) scale(.96); } to { opacity:1; transform:none; } }

/* ---- the iPhone: Messages with Buzz ---- */
.st-key-phone { position:relative; width:282px !important; height:562px; margin:-14px 0 0 auto; flex:none !important;
  box-sizing:border-box; background:#FFFFFF; border:10px solid #121316; border-radius:48px; overflow:hidden;
  box-shadow: 0 0 0 1.5px #3A3C42, 0 2px 4px rgba(20,27,52,.10), 0 18px 40px rgba(20,27,52,.16), 0 40px 80px rgba(20,27,52,.12);
  gap:0 !important; display:flex; flex-direction:column; }
.st-key-phone::before { content:""; position:absolute; top:9px; left:50%; transform:translateX(-50%); width:84px; height:24px;
  background:#121316; border-radius:14px; z-index:20; }
.st-key-phone::after { content:""; position:absolute; bottom:6px; left:50%; transform:translateX(-50%); width:96px; height:4px;
  background:#121316; border-radius:3px; z-index:20; }
.st-key-phone > [data-testid="stElementContainer"]:first-child { flex:1 1 auto; min-height:0; margin:0; }
.st-key-phone > [data-testid="stElementContainer"]:first-child > div { height:100%; }
.st-key-phone .stHtml, .st-key-phone [data-testid="stHtml"] { height:100%; }
.sbar { display:flex; justify-content:space-between; align-items:center; padding:12px 20px 0 24px; height:34px;
  font:600 13.5px/1 -apple-system, "SF Pro Text", system-ui, sans-serif; color:#000; }
.sbar span { display:flex; gap:5px; align-items:center; fill:#000; color:#000; }
.phead { position:relative; display:flex; flex-direction:column; align-items:center; padding:6px 0 7px;
  background:rgba(249,249,249,.94); border-bottom:.5px solid rgba(0,0,0,.14); }
.phead .back { position:absolute; left:12px; top:10px; color:#0A84FF; font-size:30px; line-height:1; font-weight:300; }
/* his profile picture: Buzz floating in front of a black hole */
.phead .av { position:relative; width:42px; height:42px; border-radius:50%; overflow:hidden;
  background: radial-gradient(1px 1px at 18% 24%, #fff 0, transparent 100%), radial-gradient(1px 1px at 80% 18%, #fff 0, transparent 100%),
    radial-gradient(1px 1px at 72% 78%, #cfd6ff 0, transparent 100%), radial-gradient(circle at 50% 50%, #120d1e 0, #05050a 70%); }
.phead .av .bh { position:absolute; left:50%; top:42%; width:26px; height:26px; transform:translate(-50%,-50%); border-radius:50%;
  background:#000; box-shadow: 0 0 0 1.5px #FFE3B0, 0 0 4px 2px rgba(255,176,92,.9), 0 0 10px 4px rgba(242,120,60,.45); }
.phead .av .disk { position:absolute; left:2px; right:2px; top:calc(42% - 3px); height:6px; border-radius:50%;
  background: radial-gradient(ellipse at 50% 50%, #FFF3D6 0, #FFB25C 40%, rgba(242,110,50,.55) 65%, transparent 75%); transform:rotate(-12deg); }
.phead .av img { position:absolute; left:50%; bottom:-3px; width:26px; height:26px; transform:translateX(-50%); image-rendering:pixelated; }
.phead .who { font:500 11px/1.2 -apple-system, system-ui, sans-serif; color:#000; margin-top:4px; }
.phead .who span { color:#8E8E93; }
.plog { height:362px; overflow-y:auto; scrollbar-width:none; display:flex; flex-direction:column-reverse;
  padding:0 12px 20px; }
.plog::-webkit-scrollbar { display:none; }
.plog .inner { display:flex; flex-direction:column; gap:3px; padding-top:8px; flex-shrink:0; }
.plog .inner > * { flex-shrink:0; }
.plog .day { text-align:center; font:500 10.5px -apple-system, system-ui, sans-serif; color:#8E8E93; margin:2px 0 8px; }
.plog .m { position:relative; max-width:76%; padding:7px 12px 8px; font:400 14.5px/1.3 -apple-system, "SF Pro Text", system-ui, sans-serif;
  border-radius:18px; overflow-wrap:anywhere; }
.plog .m.tail { margin-bottom:7px; }
.plog .m.bot { align-self:flex-start; background:#E9E9EB; color:#000; }
.plog .m.me { align-self:flex-end; background:#0A84FF; color:#FFFFFF; }
.plog .m.me.tail::before { content:""; position:absolute; bottom:0; right:-7px; width:20px; height:18px; background:#0A84FF;
  border-bottom-left-radius:16px 14px; }
.plog .m.me.tail::after { content:""; position:absolute; bottom:0; right:-26px; width:26px; height:18px; background:#fff;
  border-bottom-left-radius:10px; }
.plog .m.bot.tail::before { content:""; position:absolute; bottom:0; left:-7px; width:20px; height:18px; background:#E9E9EB;
  border-bottom-right-radius:16px 14px; }
.plog .m.bot.tail::after { content:""; position:absolute; bottom:0; left:-26px; width:26px; height:18px; background:#fff;
  border-bottom-right-radius:10px; }
.plog .m.typing { display:flex; gap:4px; padding:11px 13px; overflow:hidden; margin-bottom:7px; }
.plog .m.typing i { width:7px; height:7px; border-radius:50%; background:#8E8E93; animation:tdot 1.2s ease-in-out infinite; }
.plog .m.typing i:nth-child(2) { animation-delay:.18s; } .plog .m.typing i:nth-child(3) { animation-delay:.36s; }
@keyframes tdot { 0%,60%,100% { opacity:.35; transform:none; } 30% { opacity:1; transform:translateY(-2px); } }
@keyframes pin { from { opacity:0; transform:translateY(12px) scale(.9); max-height:0; padding-top:0; padding-bottom:0; margin:0; }
  1% { max-height:200px; padding-top:7px; padding-bottom:8px; } to { opacity:1; transform:none; max-height:200px; } }
.plog .rcpt { align-self:flex-end; position:relative; height:13px; width:60px; margin:-4px 2px 6px 0;
  font:600 10.5px -apple-system, system-ui, sans-serif; color:#8E8E93; text-align:right; }
.plog .rcpt span { position:absolute; right:0; opacity:0; }
.plog .rcpt .d { animation: rd 1s ease both; } .plog .rcpt .r { animation: rr .4s ease both; }
.plog .rcpt .r.on { opacity:1; animation:none; }
@keyframes rd { 0% { opacity:0; } 15%,85% { opacity:1; } 100% { opacity:0; } }
@keyframes rr { from { opacity:0; } to { opacity:1; } }
.st-key-phone .st-key-ask { padding:22px 10px 18px; background:#fff; }
.st-key-phone .buddy { top:-8px; left:18px; width:30px; height:30px; }
.st-key-phone .buddy img { width:30px; height:30px; animation: pbounce 5.5s ease-in-out infinite !important; }
.st-key-phone .buddy .shade { left:5px; width:20px; animation: pshade 5.5s ease-in-out infinite !important; }
/* mostly standing still; now and then a little hop */
@keyframes pbounce { 0%,62%,100% { transform:none; } 66% { transform:scale(1.08,.9); } 72% { transform:translateY(-9px) scale(.96,1.05); }
  78% { transform:none; } 81% { transform:scale(1.06,.93); } 84% { transform:translateY(-4px); } 88% { transform:none; } }
@keyframes pshade { 0%,62%,100% { transform:none; opacity:1; } 72% { transform:scale(.7); opacity:.5; } 78% { transform:none; opacity:1; }
  84% { transform:scale(.85); } 88% { transform:none; } }
.st-key-phone [data-testid="stChatInput"] { border:none !important; background:transparent !important; min-height:0 !important;
  padding:0 !important; box-shadow:none !important; }
.st-key-phone [data-testid="stChatInput"] > div { min-height:0 !important; padding:0 !important; background:transparent !important;
  border:none !important; align-items:center; gap:6px; }
.st-key-phone [data-testid="stChatInput"] [data-baseweb="textarea"] { border:1px solid #C7C7CC !important; border-radius:18px !important;
  background:#fff !important; min-height:0 !important; }
.st-key-phone [data-testid="stChatInput"] textarea { font:400 14.5px -apple-system, system-ui, sans-serif !important; color:#000;
  min-height:20px !important; height:34px !important; padding:7px 2px 7px 13px !important; line-height:20px; }
.st-key-phone [data-testid="stChatInput"] textarea::placeholder { color:#B0B0B5; }
.st-key-phone [data-testid="stChatInputSubmitButton"] { background:#0A84FF !important; color:#fff !important; border-radius:50% !important;
  width:26px !important; height:26px !important; min-width:26px; margin:3px; }
.st-key-phone [data-testid="stChatInputSubmitButton"]:disabled { background:#D1D1D6 !important; }
.st-key-card [data-testid="stColumn"] .title { font-size:36px !important; line-height:1.08 !important; }
.sofar { font-size:12px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#8A857C; margin:0 0 10px; }
.tile.draft { max-height:300px; overflow:hidden; position:relative; pointer-events:auto; transform-origin:30% 40%;
  transition:transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s ease; }
.tile.draft:hover { transform:scale(1.12); z-index:30;
  box-shadow:0 2px 6px rgba(22,32,59,.08), 0 24px 60px rgba(22,32,59,.22); }
.st-key-card [data-testid="stColumn"] .brief { max-height:380px !important; overflow-y:auto; scrollbar-width:none; }

/* answer box with the buddy on top */
.st-key-ask { position:relative; overflow:visible !important; padding-top:44px; gap:0 !important; }
.st-key-ask [data-testid="stElementContainer"]:has(.buddy) { position:static; height:0; margin:0; }
.buddy { position:absolute; top:-6px; left:18px; width:49px; height:49px; z-index:6; pointer-events:none; }
.buddy img { position:absolute; left:0; bottom:0; width:49px; height:49px; image-rendering:pixelated;
  animation: hop 1.1s cubic-bezier(.3,0,.4,1) infinite; transform-origin:50% 100%; }
.buddy .shade { position:absolute; left:10px; bottom:-3px; width:30px; height:5px; border-radius:50%;
  background:rgba(22,32,59,.18); animation: shade 1.1s cubic-bezier(.3,0,.4,1) infinite; }
@keyframes hop {
  0%   { transform:translateY(0) scale(1.08,.9); }
  12%  { transform:translateY(0) scale(.94,1.08); }
  45%  { transform:translateY(-18px) scale(1,1); }
  78%  { transform:translateY(0) scale(1,1); }
  86%  { transform:translateY(0) scale(1.1,.88); }
  100% { transform:translateY(0) scale(1.08,.9); }
}
@keyframes shade { 0%,12%,78%,100% { transform:scale(1); opacity:1; } 45% { transform:scale(.55); opacity:.45; } }
/* typing: he gets excited */
.st-key-ask:focus-within .buddy img, .st-key-ask:focus-within .buddy .shade { animation-duration:.55s; }
/* all answered: a happy flip */
.buddy.happy img { animation: flip 1.6s cubic-bezier(.3,0,.3,1) infinite; }
@keyframes flip {
  0%,40%,100% { transform:translateY(0) rotate(0); }
  20% { transform:translateY(-26px) rotate(-180deg); }
  38% { transform:translateY(0) rotate(-360deg); }
}
.buddy.happy .shade { animation: shade 1.6s cubic-bezier(.3,0,.3,1) infinite; }

.st-key-ask [data-testid="stChatInput"] { border-radius:16px; border:1.5px solid #E2DED6; background:#FFFFFF;
  box-shadow:0 2px 0 #E9E6DF; }
.st-key-ask [data-testid="stChatInput"]:focus-within { border-color:#16203B; }
.st-key-ask [data-testid="stChatInput"] textarea { font-size:15.5px; color:#16203B; }
.st-key-ask [data-testid="stChatInput"] > div, .st-key-ask [data-testid="stChatInput"] [data-baseweb="textarea"] { background:#FFFFFF !important; border:none !important; }
.st-key-ask [data-testid="stChatInputSubmitButton"] { background:#68DCAF; border-radius:10px; color:#16203B; }
.st-key-ask [data-testid="stChatInputSubmitButton"]:disabled { background:#EEEBE4; }

/* Inspire: four small windows in a row; Prompt: the brief; Launch: a small preview */
.wview.shot.sm { height:92px; }
.st-key-card .cap a { font-size:12px; }
.brief { white-space:pre-wrap; font-size:13px; line-height:1.45; color:#3A3F52; background:#F7F6F2;
  border-radius:14px; padding:12px 16px; max-height:170px; overflow:auto; }
.brief mark { background:rgba(104,220,175,.35); color:#16203B; border-radius:4px; padding:0 2px; }
.tile.mini { max-height:180px; overflow:hidden; }

</style>""")

st.html(f"<style>{HERO_CSS}</style>")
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
        save_progress()
        st.rerun()
    save_progress()
    st.stop()



# Each card change: the card pops forward (dips back, swells towards you, settles) and its content
# slides in from the side it came from. New animation names per step make them replay.
_pk = f"{ss.step}{ss.dir}"
_dx = 34 if ss.dir == "f" else -34
st.html(f"""<style>
.st-key-card {{ animation: pop{_pk} 1.25s cubic-bezier(.2,.75,.25,1) both !important; }}
@keyframes pop{_pk} {{
  0%   {{ transform: scale(.965) translateY(8px); }}
  45%  {{ transform: scale(1.022) translateY(-6px);
          box-shadow: 0 2px 4px rgba(20,27,52,.05), 0 30px 60px rgba(20,27,52,.16), 0 60px 110px rgba(20,27,52,.12); }}
  100% {{ transform: none; }}
}}
.st-key-pane{ss.step}a{ss.dir} {{ animation: slide{_pk} 1.3s cubic-bezier(.22,.61,.36,1) both; }}
@keyframes slide{_pk} {{ from {{ opacity:0; transform:translateX({_dx}px); filter:blur(4px); }}
                       to {{ opacity:1; transform:none; filter:none; }} }}
</style>""")

# The star field behind the exercise card too: a turquoise halo of stars around it.
def card_stars_html() -> str:
    import random
    rnd = random.Random(5)
    tw = "".join(f'<b style="left:{rnd.uniform(3, 97):.1f}%;top:{rnd.uniform(5, 95):.1f}%;font-size:{rnd.choice([9, 11, 13, 16])}px;'
                 f'animation-delay:{rnd.uniform(0, 5):.1f}s;animation-duration:{rnd.uniform(2.6, 5.2):.1f}s">✦</b>'
                 for _ in range(30))
    tw += "".join(f'<b class="flare" style="left:{rnd.uniform(6, 94):.0f}%;top:{rnd.uniform(10, 92):.0f}%;'
                  f'animation-delay:{d}s;animation-duration:{rnd.uniform(9, 13):.1f}s">✦</b>' for d in (2, 5.5, 8, 11))
    return (f'<div class="cardstars"><div class="stars">'
            f'<i class="base" style="background-image:url(&quot;{star_tile("#8C92A0", .45)}&quot;)"></i>'
            f'<i class="tint" style="background-image:url(&quot;{star_tile("#3FCFA4", .55)}&quot;)"></i>'
            f'<i class="glow" style="background-image:url(&quot;{star_tile("#2FD9A8", 1)}&quot;)"></i>'
            f'<i class="glint" style="background-image:url(&quot;{star_tile("#1FC995", 1)}&quot;)"></i></div>'
            f'<div class="twinkles">{tw}</div></div>')


st.html(card_stars_html())
st.html("""<style>
.cardstars { position:fixed; inset:0; z-index:0; pointer-events:none; }
.cardstars .stars, .cardstars .twinkles { position:absolute; inset:0; }
/* a halo: clear right behind the card, stars around it, fading out towards the screen edges */
.cardstars .stars, .cardstars .twinkles {
  -webkit-mask-image: radial-gradient(ellipse 44% 58% at 50% 55%, #000 62%, rgba(0,0,0,.35) 82%, transparent 100%);
  mask-image: radial-gradient(ellipse 44% 58% at 50% 55%, #000 62%, rgba(0,0,0,.35) 82%, transparent 100%); }
.cardstars .stars i { position:absolute; inset:0; background-repeat:repeat; background-size:18px 18px; }
.cardstars .stars .tint { animation: breathe 16s ease-in-out infinite; }
.cardstars .stars .base { opacity:.7; }
.cardstars .stars .glint, .cardstars .stars .glow {
  -webkit-mask-image: linear-gradient(120deg, transparent 40%, #000 50%, transparent 60%);
  mask-image: linear-gradient(120deg, transparent 40%, #000 50%, transparent 60%);
  -webkit-mask-size:300% 300%; mask-size:300% 300%; animation: glint 18s ease-in-out infinite; opacity:.45; }
.cardstars .twinkles b { position:absolute; color:#2FD9A8; text-shadow:0 0 3px rgba(47,217,168,.5); opacity:0;
  transform:translate(-50%,-50%); animation: twinkle 4s ease-in-out infinite; }
.st-key-card, .st-key-rail, .st-key-nav, [class*="st-key-chip"] { position:relative; z-index:2; }
.st-key-banner, .st-key-top { position:relative; z-index:1000; transform:translateZ(0); }
</style>""")

_, left, right = st.columns([1.3, 4.4, 1.3], gap="medium")
step = STEPS[ss.step]

def nav_buttons() -> None:
    with st.container(horizontal=True, vertical_alignment="center", gap="small", key="nav"):
        if ss.step > 0:
            st.button("Back", on_click=go, args=(-1,), key="back")
        if ss.step >= 1:
            if ss.step < len(STEPS) - 1 or not m_done(ss.step):
                st.button("Continue", type="primary", on_click=m_continue, args=(ss.step,), key="next",
                          disabled=not m_can_continue(ss.step))
            else:
                st.button("Start over", on_click=lambda: ss.update(step=0), key="restart")
        elif ss.step < len(STEPS) - 1:
            st.button("Continue", type="primary", on_click=go, args=(1,), key="next",
                      disabled=not chat_done(ss.step))
        else:
            st.button("Start over", on_click=lambda: ss.update(step=0), key="restart")


with left:
    with st.container(key="card"):
        # Invisible button covering the whole card: a click on empty space goes to the next step.
        if ss.step < len(STEPS) - 1 and (m_done(ss.step) if ss.step >= 1 else chat_done(ss.step)):
            st.button("Next", key="cardnext", on_click=go, args=(1,))
        # A fresh pane per step (and direction) so its slide-in plays on every change.
        ph = phase(ss.step)
        with st.container(key=f"pane{ss.step}{ph}{ss.dir}"):
            if ph == "p":
                st.html(f'<div class="title">{QUIZ[ss.step]["title"]}</div>')
                practice()
            else:
                lc, rc = st.columns([1.32, 1], gap="large", vertical_alignment="center")
                with lc:
                    st.html(f'<div class="title">{step["title"]}</div>')
                    LEFTS[ss.step]()
                    nav_buttons()
                with rc:
                    phone(ss.step)


with right:
    with st.container(key="rail"):
        st.html(rail_html(ss.step))
        # Invisible buttons laid exactly over each small card, so the cards are clickable.
        for i, s_ in enumerate(STEPS):
            st.button(s_["name"], key=f"chip{i}", on_click=jump, args=(i,))
        locked = [i for i in range(len(STEPS)) if not unlocked(i)]
        st.html("<style>.rail .chip .lk{font:500 14px/1 'Pixelify Sans','Plus Jakarta Sans',system-ui,sans-serif;position:absolute;left:39px;top:14px;font-variant-ligatures:none;opacity:0;"
                "transition:opacity .3s ease;white-space:nowrap}"
                + "".join(f".st-key-rail:has(.st-key-chip{i} button:hover) .chip.c{i} .lk{{opacity:1}}"
                          f".st-key-rail:has(.st-key-chip{i} button:hover) .chip.c{i} .nm{{opacity:0}}"
                          f".st-key-chip{i} button{{cursor:not-allowed}}" for i in locked) + "</style>")

# The rail glide plays once per step change, not again on the next click inside the card.
ss.rail_from = None
save_progress()
