"""WHAT IT SAYS: the 7 missions, the example websites, and the ready-made ideas and answers."""

STEPS = [
    {"name": "Inspire", "title": "Which style feels like you?"},
    {"name": "Spark", "title": "What kind of page is this?"},
    {"name": "Audience", "title": "Who is it for?"},
    {"name": "Promise", "title": "What's the promise?"},
    {"name": "Proof", "title": "What proof do you have?"},
    {"name": "Prompt", "title": "How should the page be laid out?"},
    {"name": "Launch", "title": "Where do you send it first?"},
]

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
# Pixel-art sprite (see buzz/drawings.py) for each problem, its audiences and its benefits, in PACKS order.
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
