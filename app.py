"""START HERE. This file puts the whole website together.

It reads like a book. Search for "CHAPTER" to jump around:

  CHAPTER 1  MEMORY          what the student has done so far, and what each click changes
  CHAPTER 2  MISSION 1 CHAT  Buzz's questions in mission 1
  CHAPTER 3  MISSIONS 2-7    Buzz's questions in the other missions, and how answers are checked
  CHAPTER 4  BUZZ'S BRAIN    how Buzz replies when you just chat with him
  CHAPTER 5  MISSION SCREENS what you see on the big card, and the phone
  CHAPTER 6  MISSION LIST    the small cards on the right, and the rocket flying between them
  CHAPTER 7  OVERVIEW        the start page: heading, Buzz and the roadmap
  CHAPTER 8  THE PAGE        puts all of it on the screen

Everything else lives in the folders next to this file; README.md has the map.

Run:  streamlit run app.py --server.port 8517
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

from buzz.drawings import path_node_rects, sprite_uri, star_tile, svg_uri, tight_uri, trail_rocket_uri
from buzz.show import HERO_CSS, INTRO_CSS, impact_html, intro_html, ladder_html, stairs_html, stars_html
from buzz.show_battle import duel_html
from buzz.show_mirror import fall_html
from looks.sizes import (
    CARD_H, CHIP_H, CHIP_Y, FLY_S, MAP_H, MAP_W, MINT, MINT_DARK, NAVY, NODE_Y, STOPS, TOP_Y, TRAIL_X)
from looks.style import page_style
from missions.words import (
    AREA_BG, DEFAULTS, EXAMPLE, ICONS, MOTIVES, MOTIVE_ICONS, PACKS, QUIZ, STEPS, STYLES)
from settings import DEMO_OPEN


st.set_page_config(page_title="LearnEAI · Build your first landing page", layout="wide")

# =========================================================================== #
# CHAPTER 1: MEMORY
# State. Re-assigning each key keeps widget values alive while their step is
# not on screen (Streamlit otherwise drops state of unrendered widgets).
# =========================================================================== #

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


# =========================================================================== #
# CHAPTER 2: MISSION 1 CHAT
# Chat. Every card asks its questions one at a time; the student types answers.
# A vague answer gets one push-back, the second try is always accepted.
# =========================================================================== #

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


# =========================================================================== #
# CHAPTER 3: MISSIONS 2 TO 7
# Missions 2 to 7. Mission 1 (index 0) keeps its own script above and is not touched here.
# Each mission: pick a card (A), then Buzz follows up in the chat (B), with a build (C) in
# mission 6 and going live (D) in mission 7.
# =========================================================================== #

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


# =========================================================================== #
# CHAPTER 4: BUZZ'S BRAIN
# Buzz's brain. Every text the student sends first goes past this: if it's an answer to the open question, the
# mission flow handles it as before. If it's anything else ("what's your name?", "dude", "tell me a joke"),
# Buzz just texts back, short and dry, and steers back to the mission.
# With an Anthropic API key (ANTHROPIC_API_KEY in .streamlit/secrets.toml or the environment) Claude does the
# talking; without one, or if a call fails, a small offline brain covers the usual small talk.
# =========================================================================== #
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


st.html(page_style(ss.view))

# =========================================================================== #
# CHAPTER 5: MISSION SCREENS
# =========================================================================== #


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


INSPO_DIR = Path(__file__).parent / "missions" / "pictures"


@st.cache_data
def _b64(path: str, mtime: float) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


def inspo_src(ref: str) -> str:
    """Screenshot of the real site (taken once, saved in missions/pictures/) as an inline image.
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


# =========================================================================== #
# CHAPTER 6: MISSION LIST
# Rail: small cards plus the line that ties the current one to the big card
# =========================================================================== #


def is_done(i: int) -> bool:
    """Mission 1: done once its question is answered (or you've continued past it), as before.
    Missions 2-7: done when all their exercises are done."""
    if i >= 1:
        return m_done(i)
    return i in ss.passed or chat_done(i)


def unlocked(i: int) -> bool:
    """No skipping ahead: a mission opens once every mission before it is done
    (unless demo mode is on)."""
    return DEMO_OPEN or i <= 1 or all(is_done(k) for k in range(1, i))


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


# =========================================================================== #
# CHAPTER 7: OVERVIEW
# =========================================================================== #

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
    ground += "".join(f'<div class="rain c{i}" style="left:{x}px;top:{y}px"><i></i><i></i></div>' for i, (x, y) in enumerate(STOPS))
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


# =========================================================================== #
# CHAPTER 8: THE PAGE
# =========================================================================== #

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
        st.html("<style>.rail .chip .lk{font:500 14px/1 var(--pixel);position:absolute;left:39px;top:14px;font-variant-ligatures:none;opacity:0;"
                "transition:opacity .3s ease;white-space:nowrap}"
                + "".join(f".st-key-rail:has(.st-key-chip{i} button:hover) .chip.c{i} .lk{{opacity:1}}"
                          f".st-key-rail:has(.st-key-chip{i} button:hover) .chip.c{i} .nm{{opacity:0}}"
                          f".st-key-chip{i} button{{cursor:not-allowed}}" for i in locked) + "</style>")

# The rail glide plays once per step change, not again on the next click inside the card.
ss.rail_from = None
save_progress()
