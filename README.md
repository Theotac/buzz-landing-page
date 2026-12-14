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

Or use the live version: https://learneaiwithbuzz.streamlit.app

## Files

- `app.py`: the whole app (overview page with the animated rocket and Buzz, the mission cards, the chat).
- `pixel_art.py`: the pixel sprites (Buzz, rocket, moon, ships, icons).
- `inspo/`: screenshots of the four example sites shown in mission 1.
- `.streamlit/config.toml`: theme colours.

Progress is saved per browser session in a local `.progress/` folder (not committed).
