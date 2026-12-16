# Buzz: build your first landing page

A Streamlit design sample for a LearnEAI-style course. Buzz, a pixel astronaut, guides a student through
7 short missions (Inspire, Spark, Audience, Promise, Proof, Prompt, Launch). The student answers in an
iMessage-style chat and their landing page builds itself next to it.

## Run it

```
pip install -r requirements.txt
streamlit run app.py --server.port 8517
```

Then open http://localhost:8517.

To give Buzz his full AI chat (Claude), add your Anthropic API key to `.streamlit/secrets.toml`:

```
ANTHROPIC_API_KEY = "..."
```

On Streamlit Cloud, paste the same line into the app's Settings → Secrets. The secrets file is not committed.
Without a key Buzz still handles the usual small talk with a built-in set of replies.

Or use the live version: https://learneaiwithbuzz.streamlit.app

## Files

- `app.py`: the whole app (overview page with the animated rocket and Buzz, the mission cards, the chat).
- `pixel_art.py`: the pixel sprites (Buzz, rocket, moon, ships, icons).
- `inspo/`: screenshots of the four example sites shown in mission 1.
- `.streamlit/config.toml`: theme colours.

## Buzz's episodes

Once per loop on the overview, after his trip to the moon, Buzz has a big episode. They all start the same
way: he slips off the heading, the page goes dark and a black hole pulls him in. One line in `app.py` picks
which one the website plays:

```python
EPISODE = "blackhole"
```

| Episode | What happens | Length |
|---|---|---|
| `blackhole` | He's swallowed, the hole implodes, the light comes back and he drops back in | ~20s |
| `mirror` | A mirror throws him onto a 3D platform, his dark twin grins in the glass, he shoots it | ~50s |
| `battle` | The mirror, then the twin climbs out: fight card, graveyard wand duel, white hole | ~1m40s |

The live site plays `blackhole`.

## Demo mode

`DEMO_OPEN = True` in `app.py` opens every mission straight away. Set it to `False` to make students go in order.

## Branches and tags

- `main` is the live site: Streamlit Cloud deploys from it. All three episodes live here, switched by `EPISODE`.
- Tags mark versions worth keeping:
  - `full-battle`: the day the full battle was the website's episode.
  - `episodes-v1`: the first version with all three episodes behind the switch.
  - `cameron-inside-job-safe-version`: **CAMERON INSIDE JOB SAFE VERSION**, the polished version to fall back to.
- `cameron-inside-job-daring` is **CAMERON INSIDE JOB daring**: the bolder version, built on top of the safe one. It doesn't touch the live site until it's merged into `main`.
- New work goes on a branch off `main` and merges back when it's ready.

Progress is saved per browser session in a local `.progress/` folder (not committed).
