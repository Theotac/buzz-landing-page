"""THE SWITCHES. Change a line here to change how the website behaves."""

# Demo mode: every mission opens straight away. Set to False to make students go in order again.
DEMO_OPEN = True

# Buzz's big episodes, after his rocket trip. EPISODE lists the ones the website plays, in that order:
EPISODES = {
    "rake": "He steps on a rake and dies; his hollow self wanders around, makes a deal with an angel, comes back (~1m15s)",
    "blackhole": "Swallowed by the black hole; it implodes, the light comes back, he drops back in (~20s)",
    "mirror": "A mirror throws him onto a 3D platform, his dark twin grins in the glass, he shoots it (~50s)",
    "battle": "The mirror, then the twin climbs out: fight card, graveyard wand duel, white hole (~1m40s)",
}
EPISODE = ["rake", "blackhole"]
assert set(EPISODE) <= set(EPISODES), f"EPISODE can only hold {list(EPISODES)}"
assert len(set(EPISODE) - {"rake"}) <= 1, "blackhole, mirror and battle are versions of one scene: pick one of them"

# The pixel font on the mission cards: for the titles, and for the small numbers above them.
PIXEL_FONTS = {
    "geist": ("'Geist Pixel'", "'Geist Pixel'"),          # cleaner and sharper, drawn by Vercel
    "pixelify": ("'Pixelify Sans'", "Silkscreen"),         # rounder and more playful
}
PIXEL_FONT = "geist"

# The colour of the whole website: "mint" (the original) or "pink".
COLOUR = "mint"
