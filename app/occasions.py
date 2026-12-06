"""Small domain knowledge base: occasion -> gift-related terms.

Catalog text never says "Valentine's Day" for a bouquet, so we expand the
occasion into the words a matching product would actually use.
"""
from __future__ import annotations
import difflib
import re

OCCASIONS = {
    "birthday": ["birthday", "gift", "cake", "chocolate", "flower", "bouquet", "watch", "perfume", "jewellery", "necklace", "pen", "wrapping", "hamper", "surprise", "celebration"],
    "wedding": ["wedding", "bride", "groom", "jewellery", "necklace", "bracelet", "earrings", "saree", "suit", "kurti", "hamper", "gift", "flower", "elegant", "traditional"],
    "diwali": ["diwali", "festive", "festival", "dry fruits", "hamper", "sweets", "candle", "decor", "gift", "marigold", "traditional", "kurti", "saree", "chocolate"],
    "valentine": ["valentine", "romantic", "love", "rose", "flower", "bouquet", "chocolate", "perfume", "necklace", "bracelet", "watch", "couple", "heart"],
    "anniversary": ["anniversary", "romantic", "love", "rose", "flower", "bouquet", "chocolate", "perfume", "watch", "necklace", "bracelet", "jewellery", "couple"],
    "office party": ["office", "party", "corporate", "team", "shirt", "office wear", "polo", "pen", "executive", "notebook", "hamper", "chocolate", "gift", "wellness"],
    "corporate gifting": ["corporate", "executive", "pen", "notebook", "journal", "hamper", "wellness", "self-care", "gift", "watch", "premium"],
    "mother's day": ["mother", "mom", "flower", "bouquet", "perfume", "jewellery", "necklace", "self-care", "wellness", "saree", "kurti", "gift", "chocolate"],
    "father's day": ["father", "dad", "watch", "pen", "shirt", "executive", "wallet", "gift", "wellness", "fitness"],
    "christmas": ["christmas", "festive", "gift", "candle", "decor", "chocolate", "hamper", "wrapping", "winter"],
    "raksha bandhan": ["rakhi", "raksha bandhan", "sister", "brother", "gift", "chocolate", "dry fruits", "hamper", "sweets", "watch"],
    "housewarming": ["housewarming", "home", "decor", "plant", "planter", "candle", "bamboo", "natural", "gift", "hamper"],
    "baby shower": ["baby", "shower", "gift", "hamper", "soft", "natural", "flower", "wrapping", "chocolate"],
    "graduation": ["graduation", "congratulations", "pen", "executive", "watch", "notebook", "journal", "gift", "flower"],
    "get well soon": ["get well", "health", "wellness", "self-care", "flower", "bouquet", "fruit", "comfort", "gift"],
    "friendship day": ["friend", "friendship", "bracelet", "gift", "chocolate", "t-shirt", "watch", "journal"],
    "holi": ["holi", "festive", "colour", "color", "sweets", "hamper", "white", "t-shirt", "gift"],
    "eid": ["eid", "festive", "dry fruits", "sweets", "hamper", "perfume", "kurti", "suit", "gift"],
}

ALIASES = {
    "valentines": "valentine", "valentine's day": "valentine", "valentines day": "valentine",
    "bday": "birthday", "b'day": "birthday", "birth day": "birthday",
    "marriage": "wedding", "shaadi": "wedding", "diwali gift": "diwali", "deepavali": "diwali",
    "party": "office party", "team party": "office party", "corporate": "corporate gifting",
    "mothers day": "mother's day", "fathers day": "father's day", "xmas": "christmas",
    "rakhi": "raksha bandhan", "housewarming party": "housewarming", "new home": "housewarming",
}


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower()).strip()


def resolve(occasion: str):
    """Return (matched_occasion_or_None, expansion_terms)."""
    q = normalise(occasion)
    q = ALIASES.get(q, q)
    if q in OCCASIONS:
        return q, OCCASIONS[q]
    # substring match: "my wife's birthday party" -> birthday
    for key in OCCASIONS:
        if key in q:
            return key, OCCASIONS[key]
    # typo tolerance: "birtday" -> birthday
    close = difflib.get_close_matches(q, list(OCCASIONS) + list(ALIASES), n=1, cutoff=0.75)
    if close:
        key = ALIASES.get(close[0], close[0])
        return key, OCCASIONS[key]
    return None, []
