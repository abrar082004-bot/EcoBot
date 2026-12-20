"""
chatbot.py - the "brain" of EcoBot.

How it works (rule-based intent recognition):
  1. The user's message is cleaned up (lower-case, no punctuation).
  2. Every intent (topic) has a list of keywords. We count how many keywords
     from each intent appear in the message and give each match a score.
  3. The intent with the highest score wins.
  4. If nothing matches well enough, a polite fallback reply is returned.

No internet connection, API key or paid service is needed.

Keyword notes:
  * A keyword ending with "*" matches any word that starts that way,
    e.g. "recycl*" matches recycle, recycling, recycled.
  * Multi-word keywords (e.g. "save water") score higher than single words.
"""

import random
import re

MAX_MESSAGE_LENGTH = 500

# ---------------------------------------------------------------------------
# Fixed messages
# ---------------------------------------------------------------------------

WELCOME_MESSAGE = (
    "Hello! I'm **EcoBot** 🌿, your friendly guide to protecting the environment.\n\n"
    "I can tell you about:\n"
    "• Climate change and pollution\n"
    "• Recycling and waste\n"
    "• Saving water and electricity\n"
    "• Sustainable living\n\n"
    "Tap a quick question below or type your own!"
)

WELCOME_SUGGESTIONS = [
    "What is climate change?",
    "How can I save water?",
    "How can I reduce plastic waste?",
    "What causes air pollution?",
]

FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't understand your question. I can help you with "
    "climate change, pollution, recycling, water conservation and sustainable living.\n\n"
    "Try one of the suggestions below or rephrase your question."
)

FALLBACK_SUGGESTIONS = [
    "What is climate change?",
    "How can I save electricity?",
    "What is recycling?",
    "How can students protect the environment?",
]

EMPTY_MESSAGE = "Please type a question first. For example: \"How can I save water?\""

# ---------------------------------------------------------------------------
# Intents: keywords, answers (several variants) and follow-up questions
# ---------------------------------------------------------------------------
# Order matters only when two intents get exactly the same score
# (the intent listed first wins).

INTENTS = {
    # ------------------------------ Topics ---------------------------------
    "climate_change": {
        "keywords": [
            "climate*", "global warming", "warming", "greenhouse*",
            "carbon*", "co2", "fossil fuel*", "sea level", "ice caps",
        ],
        "responses": [
            "**Climate change** is a long-term shift in Earth's temperatures and weather "
            "patterns. Today's fast change is mainly caused by human activities, especially "
            "burning coal, oil and gas, which release greenhouse gases that trap heat in the "
            "atmosphere. This is also called **global warming**.\n\n"
            "You can help by:\n"
            "• Saving electricity at home\n"
            "• Walking, cycling or using public transport\n"
            "• Wasting less food and plastic\n"
            "• Planting trees and spreading awareness",

            "**Global warming** happens when greenhouse gases like carbon dioxide and methane "
            "build up in the air and trap extra heat. Cutting down forests makes it worse, "
            "because trees absorb carbon dioxide.\n\n"
            "Common effects include hotter days, melting ice, rising sea levels and more "
            "extreme weather such as floods, droughts and heat waves.\n\n"
            "Small habits count:\n"
            "• Switch off lights and fans when not needed\n"
            "• Choose public transport or carpooling\n"
            "• Buy only what you need\n"
            "• Plant and protect trees",
        ],
        "followups": [
            "How can I save electricity?",
            "Why are trees important?",
            "What is sustainable living?",
        ],
    },

    "plastic": {
        "keywords": [
            "plastic*", "plastic waste", "polythene", "single use",
            "microplastic*", "carry bag*",
        ],
        "responses": [
            "**Plastic waste** is a big problem because plastic takes a very long time to "
            "break down and often ends up in rivers, oceans and landfills, harming animals "
            "and nature.\n\n"
            "How to reduce it:\n"
            "• Carry a cloth bag and a reusable water bottle\n"
            "• Say no to plastic straws, cutlery and cups\n"
            "• Choose refillable or loose products instead of packaged ones\n"
            "• Reuse plastic containers at home\n"
            "• Put clean plastic in the right recycling bin",

            "Here's a simple plan to cut down plastic:\n\n"
            "• **Refuse** – skip single-use items like carry bags and disposable cups\n"
            "• **Reduce** – buy fewer packaged goods\n"
            "• **Reuse** – use bottles, jars and containers again and again\n"
            "• **Recycle** – keep clean plastic separate from wet waste\n\n"
            "Tip: keep a cloth bag in your school bag so you always have one.",
        ],
        "followups": [
            "What is recycling?",
            "How can I reduce household waste?",
            "How can students protect the environment?",
        ],
    },

    "water_saving": {
        "keywords": [
            "save water", "saving water", "conserve water", "water conservation",
            "water saving", "water usage", "water wastage", "waste of water",
            "reduce water", "drought*", "rainwater", "water scarcity",
            "water shortage", "water",
        ],
        "responses": [
            "Every drop counts! Easy ways to **save water**:\n"
            "• Turn off the tap while brushing or washing your hands\n"
            "• Fix leaking taps and pipes quickly\n"
            "• Take shorter showers or use a bucket\n"
            "• Run washing machines only with full loads\n"
            "• Water plants with a can instead of a hose, early morning or evening\n"
            "• Collect rainwater where possible",

            "**Water conservation** means using water wisely so there is enough for "
            "everyone. Try these habits:\n"
            "• Reuse water from washing vegetables to water plants\n"
            "• Use a bucket and mug instead of letting a hose run\n"
            "• Close taps tightly and report leaks at home or school\n"
            "• Pour leftover drinking water on plants instead of throwing it away\n"
            "• Learn about rainwater harvesting",
        ],
        "followups": [
            "What is water pollution?",
            "How can I reduce plastic waste?",
            "Give me an eco tip",
        ],
    },

    "water_pollution": {
        "keywords": [
            "water pollution", "polluted water", "contaminated water", "dirty water",
            "clean water", "sewage", "oil spill*", "ocean pollution", "river*",
            "wastewater", "lake*",
        ],
        "responses": [
            "**Water pollution** happens when harmful substances such as sewage, chemicals, "
            "oil and garbage enter rivers, lakes and oceans. It harms aquatic life and can "
            "make water unsafe for people.\n\n"
            "Common causes:\n"
            "• Untreated sewage and factory waste\n"
            "• Chemicals and fertilisers washed in from farms\n"
            "• Plastic and garbage dumped in water\n"
            "• Oil spills\n\n"
            "How to help:\n"
            "• Never throw garbage, oil or paint into drains or rivers\n"
            "• Use fewer harsh chemicals at home\n"
            "• Join river or beach clean-up drives",
        ],
        "followups": [
            "How can I save water?",
            "How can I reduce plastic waste?",
            "What causes air pollution?",
        ],
    },

    "air_pollution": {
        "keywords": [
            "air pollution", "air quality", "smog", "pm2 5", "pm10", "aqi",
            "exhaust*", "smoke", "vehicle emission*", "polluted air", "haze",
        ],
        "responses": [
            "**Air pollution** happens when harmful gases, smoke and dust get into the air "
            "we breathe. Common causes:\n"
            "• Smoke from vehicles and traffic\n"
            "• Factories and power plants burning fuels\n"
            "• Burning garbage, crop residue or wood\n"
            "• Dust from construction and roadworks\n\n"
            "Natural sources like dust storms and wildfires also add to it.\n\n"
            "To help: use public transport, carpool, avoid burning waste and save energy.",

            "Breathing polluted air can affect our lungs and health, so clean air matters. "
            "It mostly comes from burning fuels in vehicles, factories and power plants, "
            "burning waste, and dust from construction.\n\n"
            "What you can do:\n"
            "• Walk, cycle or take public transport for short trips\n"
            "• Never burn garbage or dry leaves\n"
            "• Keep vehicles well maintained\n"
            "• Plant trees and save electricity",
        ],
        "followups": [
            "How can I save electricity?",
            "Why are trees important?",
            "What is climate change?",
        ],
    },

    "electricity": {
        "keywords": [
            "electric*", "energy", "power consumption", "power saving", "save power",
            "led", "solar", "renewable*", "power bill", "light bulb*", "appliance*",
        ],
        "responses": [
            "Saving electricity cuts costs and helps the environment. Try this:\n"
            "• Switch off lights, fans and chargers when not in use\n"
            "• Use LED bulbs instead of old bulbs\n"
            "• Open curtains and use daylight when you can\n"
            "• Choose energy-efficient (star-rated) appliances\n"
            "• Unplug devices you aren't using, since many still use a little power on standby\n"
            "• Set the AC at a moderate temperature or use a fan",

            "**Energy-saving habits** anyone can start today:\n"
            "• Turn off the TV, computer and lights when you leave a room\n"
            "• Use a fan before turning on the AC\n"
            "• Keep the fridge door closed and let hot food cool before storing it\n"
            "• Air-dry clothes when the weather allows\n"
            "• Ask about solar power for your home or school",
        ],
        "followups": [
            "What is climate change?",
            "What is sustainable living?",
            "Give me an eco tip",
        ],
    },

    "recycling": {
        "keywords": [
            "recycl*", "recyclable*", "reuse*", "upcycl*", "reduce reuse recycle", "3r*",
        ],
        "responses": [
            "**Recycling** means turning used materials such as paper, glass, metal and some "
            "plastics into new products instead of throwing them away. It saves raw materials, "
            "reduces waste in landfills and often uses less energy than making things from scratch.\n\n"
            "Remember the 3 Rs: **Reduce, Reuse, Recycle**.\n\n"
            "To recycle well:\n"
            "• Separate dry waste (paper, plastic, metal, glass) from wet waste (food)\n"
            "• Rinse containers before recycling\n"
            "• Follow your local rules for what goes in which bin",

            "Think of recycling as giving things a second life. Paper can become new paper, "
            "metal cans can be melted into new items, and glass can be reused or recycled.\n\n"
            "Good habits:\n"
            "• Keep separate bins for paper, plastic, glass and metal\n"
            "• Don't mix food waste with recyclables\n"
            "• Take old electronics to authorised e-waste collection points\n"
            "• Remember: reducing and reusing come before recycling",
        ],
        "followups": [
            "How can I reduce household waste?",
            "How can I reduce plastic waste?",
            "How can students protect the environment?",
        ],
    },

    "waste_management": {
        "keywords": [
            "waste*", "household waste", "waste management", "food waste", "e waste",
            "ewaste", "zero waste", "garbage", "trash", "rubbish", "litter*",
            "compost*", "landfill*", "dustbin*", "segregat*",
        ],
        "responses": [
            "Good **waste management** starts at home:\n"
            "• Segregate waste into wet (food) and dry (paper, plastic, metal)\n"
            "• Compost kitchen scraps and garden leaves\n"
            "• Buy only what you need to avoid food waste\n"
            "• Repair, reuse or donate items instead of throwing them away\n"
            "• Take e-waste and batteries to authorised collection points",

            "Follow the **5 Rs** to reduce household waste:\n"
            "• **Refuse** things you don't need\n"
            "• **Reduce** what you buy and use\n"
            "• **Reuse** jars, bags and bottles\n"
            "• **Recycle** paper, glass and metal\n"
            "• **Rot** food scraps by composting\n\n"
            "Start with one habit this week.",
        ],
        "followups": [
            "What is recycling?",
            "How can I reduce plastic waste?",
            "Give me an eco tip",
        ],
    },

    "protect_environment": {
        "keywords": [
            "student*", "school*", "college*", "protect*", "environment*", "nature",
            "eco club", "green habit*", "save earth", "save the earth", "earth day",
            "planet", "what can i do",
        ],
        "responses": [
            "Students can make a real difference! Easy ways to **protect the environment**:\n"
            "• Carry a reusable bottle, lunch box and cloth bag\n"
            "• Use both sides of paper and recycle old notebooks\n"
            "• Switch off lights and fans when leaving a classroom\n"
            "• Walk, cycle or use the school bus instead of private vehicles\n"
            "• Plant and care for a tree or join a school garden\n"
            "• Start or join an eco-club and spread awareness",

            "Protecting nature starts with small daily choices:\n"
            "• Don't litter – use dustbins and keep your school clean\n"
            "• Say no to single-use plastic at events and parties\n"
            "• Save water and electricity at home and school\n"
            "• Plant native trees and look after them\n"
            "• Organise a poster, quiz or clean-up drive to inspire friends\n\n"
            "Even one habit, repeated daily, helps.",
        ],
        "followups": [
            "Suggest some awareness activities",
            "Why are trees important?",
            "Give me an eco tip",
        ],
    },

    "sustainable_living": {
        "keywords": [
            "sustainab*", "sustainable living", "eco friendly", "green living",
            "lifestyle*", "go green", "minimalis*",
        ],
        "responses": [
            "**Sustainable living** means meeting our needs without harming the environment "
            "or using up resources that future generations will need.\n\n"
            "Simple ways to start:\n"
            "• Buy less and choose durable, repairable items\n"
            "• Prefer local and seasonal food\n"
            "• Save water and electricity\n"
            "• Walk, cycle or use public transport\n"
            "• Reduce waste and recycle\n\n"
            "You don't need to do everything at once – one small step at a time works.",

            "A **sustainable lifestyle** is about making greener choices every day:\n"
            "• Carry your own bag, bottle and lunch box\n"
            "• Cook only what you need and avoid wasting food\n"
            "• Buy second-hand, borrow, share or repair\n"
            "• Use energy-efficient appliances and switch things off\n"
            "• Support eco-friendly products and local shops\n\n"
            "Small changes add up when many people do them.",
        ],
        "followups": [
            "How can I reduce household waste?",
            "How can I save electricity?",
            "Suggest some awareness activities",
        ],
    },

    "trees": {
        "keywords": [
            "tree*", "forest*", "deforestation", "afforestation", "plantation",
            "biodiversity", "wildlife", "green cover", "habitat*",
        ],
        "responses": [
            "**Trees** are nature's helpers. They absorb carbon dioxide, give us oxygen, "
            "cool the air, shelter wildlife and protect soil.\n\n"
            "What you can do:\n"
            "• Plant native trees and look after them while they grow\n"
            "• Don't waste paper, since paper comes from trees\n"
            "• Take part in tree plantation drives\n"
            "• Protect existing green spaces and forests\n"
            "• Learn about **deforestation** and why forests matter",
        ],
        "followups": [
            "What is climate change?",
            "What causes air pollution?",
            "Suggest some awareness activities",
        ],
    },

    "activities": {
        "keywords": [
            "awareness activit*", "activit*", "awareness campaign*", "campaign*",
            "poster*", "slogan*", "clean up drive", "cleanup drive",
        ],
        "responses": [
            "Here are some fun **environmental awareness activities** for school or college:\n"
            "• An eco-club with monthly green challenges\n"
            "• Poster, slogan or quiz competitions\n"
            "• Tree plantation and clean-up drives\n"
            "• A plastic-free week challenge\n"
            "• Street plays (nukkad natak) on pollution and waste\n"
            "• Waste segregation and composting demonstrations\n"
            "• Models of rainwater harvesting or solar energy",
        ],
        "followups": [
            "How can students protect the environment?",
            "How can I reduce plastic waste?",
            "Give me an eco tip",
        ],
    },

    "tips": {
        "keywords": [
            "tip*", "advice", "suggestion*", "suggest*", "recommend*", "resource*", "ideas",
        ],
        "responses": [
            "Here's a quick eco tip for you! 🌱\n\n"
            "**Reduce household waste**\n"
            "• Keep two bins: wet and dry\n"
            "• Compost kitchen scraps\n"
            "• Repair or donate items before throwing them out",

            "Here's a quick eco tip for you! 🌱\n\n"
            "**Save water**\n"
            "• Fix leaks promptly\n"
            "• Turn off the tap while brushing\n"
            "• Reuse vegetable-washing water for plants",

            "Here's a quick eco tip for you! 🌱\n\n"
            "**Save energy**\n"
            "• Switch to LED bulbs\n"
            "• Unplug chargers when not in use\n"
            "• Use daylight and fans wisely",

            "Here's a quick eco tip for you! 🌱\n\n"
            "**Try an awareness activity**\n"
            "• Organise a clean-up drive\n"
            "• Run a poster or slogan competition\n"
            "• Start a plastic-free challenge with friends",

            "Here's a quick eco tip for you! 🌱\n\n"
            "**Live more sustainably**\n"
            "• Carry a reusable bottle and cloth bag\n"
            "• Walk or cycle for short distances\n"
            "• Buy only what you need",
        ],
        "followups": [
            "Give me another eco tip",
            "What is sustainable living?",
            "Suggest some awareness activities",
        ],
    },

    "pollution_general": {
        # One keyword only (weight 2), so "air pollution" / "water pollution" (weight 3) win
        "keywords": ["pollut*"],
        "responses": [
            "**Pollution** is the release of harmful substances into nature. It can affect "
            "the air, water, soil and even create noise that disturbs people and animals.\n\n"
            "Which type would you like to learn about? I can explain air pollution or "
            "water pollution, and how you can help reduce them.",
        ],
        "followups": [
            "What causes air pollution?",
            "What is water pollution?",
            "How can I reduce plastic waste?",
        ],
    },

    # ---------------------- About EcoBot and conversation ------------------
    "about_bot": {
        "keywords": [
            "who are you", "what are you", "your name", "what can you do", "help*",
            "about you", "about ecobot", "what do you know", "topics", "menu",
            "features", "introduce yourself",
        ],
        "responses": [
            "I'm **EcoBot** 🌿, a friendly chatbot that teaches you about the environment "
            "and simple ways to live sustainably.\n\n"
            "You can ask me about:\n"
            "• Climate change and global warming\n"
            "• Air and water pollution\n"
            "• Recycling and waste\n"
            "• Saving water and electricity\n"
            "• Reducing plastic\n"
            "• How students can protect nature\n\n"
            "I match keywords in your question, so short and clear questions work best!",
        ],
        "followups": [
            "What is climate change?",
            "How can I save water?",
            "Give me an eco tip",
        ],
    },

    "restart": {
        "keywords": [
            "restart", "start over", "start again", "reset", "new chat",
            "begin again", "clear chat",
        ],
        "responses": [WELCOME_MESSAGE],
        "followups": WELCOME_SUGGESTIONS,
    },

    # Social intents: their score is reduced so a real topic always wins
    "greeting": {
        "social": True,
        "keywords": [
            "hello", "hi", "hii", "hey", "namaste", "good morning",
            "good afternoon", "good evening", "greetings", "howdy",
        ],
        "responses": [
            "Hello! 👋 I'm EcoBot. I can help you learn about climate change, pollution, "
            "recycling, saving water and energy, and sustainable living. What would you like to know?",
            "Hi there! 🌱 Great to meet you. Ask me anything about protecting the "
            "environment, or tap one of the suggestions below.",
            "Hey! 🌍 Ready to learn how to help our planet? Ask a question or pick a topic.",
        ],
        "followups": WELCOME_SUGGESTIONS,
    },

    "how_are_you": {
        "social": True,
        "keywords": ["how are you", "how r u", "how do you do", "whats up"],
        "responses": [
            "I'm doing great, thank you for asking! 🌿 I'm always happy to talk about the "
            "environment. What would you like to learn today?",
        ],
        "followups": WELCOME_SUGGESTIONS,
    },

    "thanks": {
        "social": True,
        "keywords": ["thanks", "thank you", "thankyou", "thx", "appreciate*"],
        "responses": [
            "You're welcome! 🌱 Every small action helps. Would you like to explore another topic?",
            "Happy to help! Keep up the green habits 🌍",
        ],
        "followups": [
            "Give me an eco tip",
            "What is sustainable living?",
            "Suggest some awareness activities",
        ],
    },

    "goodbye": {
        "social": True,
        "keywords": ["bye", "goodbye", "see you", "good night", "take care", "exit", "quit"],
        "responses": [
            "Goodbye! 🌍 Remember: small actions, done by many people, make a big "
            "difference. Come back anytime!",
        ],
        "followups": ["Start over"],
    },

    "continue": {
        "social": True,
        "keywords": ["yes", "yeah", "yep", "sure", "ok", "okay", "more", "continue", "go on", "next"],
        "responses": [
            "Great! 🌱 Pick a topic below or type your own question about the environment.",
        ],
        "followups": [
            "What is climate change?",
            "How can I save electricity?",
            "What is recycling?",
            "Give me an eco tip",
        ],
    },

    "no": {
        "social": True,
        "keywords": ["no", "nope", "not now", "no thanks"],
        "responses": [
            "No problem! I'm here whenever you want to learn more. 🌿",
        ],
        "followups": WELCOME_SUGGESTIONS,
    },
}

# ---------------------------------------------------------------------------
# Matching engine
# ---------------------------------------------------------------------------

SOCIAL_SCORE_FACTOR = 0.6   # greetings etc. lose against real topics
MIN_SCORE = 1.0             # below this the fallback reply is used


def _normalize(text):
    """Lower-case the text, drop apostrophes and turn punctuation into spaces."""
    text = text.lower().replace("'", "").replace("\u2019", "")
    text = re.sub(r"[\W_]+", " ", text)
    return text.strip()


def _compile_keyword(keyword):
    """Turn a keyword into (compiled regex, weight)."""
    wildcard = keyword.endswith("*")
    base = _normalize(keyword.rstrip("*"))
    pattern = r"\b" + re.escape(base) + (r"\w*" if wildcard else r"\b")
    weight = 3 if " " in base else 2
    return re.compile(pattern), weight


# Compile every keyword once when the program starts (faster replies).
_COMPILED = {
    name: [_compile_keyword(k) for k in data["keywords"]]
    for name, data in INTENTS.items()
}

# Remembers the last variant used per intent so replies don't repeat in a row.
_last_choice = {}


def _score_intents(clean_text):
    """Return a list of (intent_name, score) for every intent that matched."""
    scores = []
    for name, keywords in _COMPILED.items():
        score = sum(weight for regex, weight in keywords if regex.search(clean_text))
        if score and INTENTS[name].get("social"):
            score *= SOCIAL_SCORE_FACTOR
        if score:
            scores.append((name, score))
    return scores


def detect_intent(message):
    """Return the best matching intent name, or None if nothing matches."""
    if not isinstance(message, str):
        return None
    clean_text = _normalize(message[:MAX_MESSAGE_LENGTH])
    if not clean_text:
        return None
    scores = _score_intents(clean_text)
    if not scores:
        return None
    # max() keeps the first intent when scores are equal
    best_name, best_score = max(scores, key=lambda item: item[1])
    return best_name if best_score >= MIN_SCORE else None


def _pick_response(intent, responses):
    """Choose a response variant, avoiding the one used last time."""
    if len(responses) == 1:
        return responses[0]
    last = _last_choice.get(intent)
    options = [i for i in range(len(responses)) if i != last]
    index = random.choice(options)
    _last_choice[intent] = index
    return responses[index]


# ---------------------------------------------------------------------------
# Public functions used by app.py
# ---------------------------------------------------------------------------

def get_welcome():
    """The first message shown when the chat opens (or is cleared)."""
    return {
        "reply": WELCOME_MESSAGE,
        "suggestions": list(WELCOME_SUGGESTIONS),
        "intent": "welcome",
    }


def get_response(message):
    """
    Take the user's message and return a dictionary:
        reply       - the text EcoBot says
        suggestions - follow-up questions to show as buttons
        intent      - the intent that was recognised (handy for testing)
    This function never raises an error for unexpected input.
    """
    if not isinstance(message, str) or not message.strip():
        return {
            "reply": EMPTY_MESSAGE,
            "suggestions": list(WELCOME_SUGGESTIONS),
            "intent": "empty",
        }

    intent = detect_intent(message)
    if intent is None:
        return {
            "reply": FALLBACK_MESSAGE,
            "suggestions": list(FALLBACK_SUGGESTIONS),
            "intent": "fallback",
        }

    data = INTENTS[intent]
    return {
        "reply": _pick_response(intent, data["responses"]),
        "suggestions": list(data["followups"]),
        "intent": intent,
    }


# ---------------------------------------------------------------------------
# Optional: chat with EcoBot in the terminal  ->  python chatbot.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8")  # so emojis print on Windows
    except Exception:
        pass

    print("EcoBot (terminal mode). Type 'quit' to leave.\n")
    print(get_welcome()["reply"], "\n")
    while True:
        try:
            user_text = input("You: ")
        except (EOFError, KeyboardInterrupt):
            break
        if user_text.strip().lower() in {"quit", "exit"}:
            break
        print("\nEcoBot:", get_response(user_text)["reply"], "\n")
