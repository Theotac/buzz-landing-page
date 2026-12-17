# Buzz: build your first landing page

A small website that teaches students to build their first landing page. **Buzz**, a pixel astronaut, texts them
through **7 short missions**. They answer in the chat, and their page builds itself next to it.

**Try it:** https://learneaiwithbuzz.streamlit.app

## How it works

```
   OVERVIEW                  EXERCISES                                  THE RESULT
   pick a mission     →      Buzz asks, you answer in the chat    →     your page, live
   on the roadmap            (one card per mission)
```

The 7 missions are the backbone. Everything in this project hangs on them:

| # | Mission | The question | What the student gets out of it |
|---|---|---|---|
| 1 | Inspire | Which style feels like you? | A look for the page |
| 2 | Spark | What kind of page is this? | An idea |
| 3 | Audience | Who is it for? | Someone to write for |
| 4 | Promise | What's the promise? | A headline and a button |
| 5 | Proof | What proof do you have? | A reason to believe it |
| 6 | Prompt | How should the page be laid out? | A clear brief for an AI |
| 7 | Launch | Where do you send it first? | A first visitor |

## Where is what?

```
app.py              START HERE. Puts the whole website together, in 8 chapters
settings.py         THE SWITCHES. Change how the website behaves, one line each

missions/           WHAT IT SAYS
  words.py            the missions, the ideas and the example answers
  pictures/           screenshots of the 4 example websites in mission 1

buzz/               BUZZ, THE ASTRONAUT
  drawings.py         the pixel drawings: Buzz, his rocket, the rake, the angel, the icons
  show.py             what he does on the overview: says hello, hops, flies his rocket
  show_rake.py        the scene with the rake and the angel
  show_mirror.py      the black hole, and the scene with the mirror and his dark twin
  show_battle.py      the scene with the wand battle
  stage.py            how long each scene takes, and where everything stands

looks/              HOW IT LOOKS
  style.py            colours, fonts, boxes and buttons
  sizes.py            how big things are and where they sit
  ripple.py           the background rippling when you hover over a mission
  paint.py            repaints the website in another colour (a switch in settings.py)
```

The rest is housekeeping: `requirements.txt` (what to install), `.streamlit/` (theme colours) and `.github/`
(visits the live site every few hours so it doesn't fall asleep).

## I want to change...

| ...this | Go to |
|---|---|
| the missions' names, the ideas or the example answers | `missions/words.py` |
| what Buzz asks in the missions | `app.py`, chapters 2 and 3 |
| how Buzz chats | `app.py`, chapter 4 |
| which scenes Buzz plays on the overview | `settings.py`, `EPISODE` |
| whether you can skip ahead to any mission | `settings.py`, `DEMO_OPEN` |
| the pixel font on the mission cards | `settings.py`, `PIXEL_FONT` |
| colours, fonts and boxes | `looks/style.py` |
| how Buzz is drawn | `buzz/drawings.py` |

Buzz has 4 scenes to choose from. The website plays `"rake"` and then `"blackhole"`. The last three start with him slipping off the heading
into the dark:

| `EPISODE` | What happens | Length |
|---|---|---|
| `"rake"` | He steps on a rake and dies. His hollow self wanders around, makes a deal with an angel and gets his life back | 1 min 15 |
| `"blackhole"` | A black hole swallows him, and a bit later he drops back in | 20 seconds |
| `"mirror"` | He meets his dark twin in a mirror | 50 seconds |
| `"battle"` | The twin climbs out and they fight with wands | 1 min 40 |

## Run it on your computer

```
pip install -r requirements.txt
streamlit run app.py --server.port 8517
```

Then open http://localhost:8517.

**Optional, a smarter Buzz:** with an Anthropic API key, Buzz can talk about anything. Without one he still handles
small talk. Put this line in `.streamlit/secrets.toml` (it's never uploaded), or on Streamlit Cloud under
Settings → Secrets:

```
ANTHROPIC_API_KEY = "..."
```

## Versions

| Name | What it is |
|---|---|
| `main` | The live website: the daring version |
| `cameron-inside-job-daring` | Where the daring version was built. New work goes live once it's merged into `main` |
| `cameron-inside-job-safe-version` (tag) | The calm version to fall back to |
| `episodes-v1`, `full-battle` (tags) | Older versions worth keeping |
