"""THE SWITCHES. Change a line here to change how the website behaves."""

# Demo mode: every mission opens straight away. Set to False to make students go in order again.
DEMO_OPEN = True

# Buzz's big episode, once per loop after the moon trip. All three start the same way: he slips off the
# heading, the page goes dark and a black hole pulls him in. Set EPISODE to the one the website plays:
EPISODES = {
    "blackhole": "Swallowed by the black hole; it implodes, the light comes back, he drops back in (~20s)",
    "mirror": "A mirror throws him onto a 3D platform, his dark twin grins in the glass, he shoots it (~50s)",
    "battle": "The mirror, then the twin climbs out: fight card, graveyard wand duel, white hole (~1m40s)",
}
EPISODE = "blackhole"
assert EPISODE in EPISODES, f"EPISODE must be one of {list(EPISODES)}"

# The pixel font on the mission cards: for the titles, and for the small numbers above them.
PIXEL_FONTS = {
    "geist": ("'Geist Pixel'", "'Geist Pixel'"),          # cleaner and sharper, drawn by Vercel
    "pixelify": ("'Pixelify Sans'", "Silkscreen"),         # rounder and more playful
}
PIXEL_FONT = "geist"
