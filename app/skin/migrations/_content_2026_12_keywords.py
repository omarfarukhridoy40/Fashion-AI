"""
Frozen content snapshot: the E-13 + Q1 keyword change of 9 December 2026.

Used only by migration 0007. Do NOT edit it to change content: content changes
get their own data migration. Only the added keywords are listed; sync_content
creates them and leaves every other keyword alone. RETIRED deactivates the two
prefix keywords that whole-word matching can no longer match.
"""

ADDED_KEYWORDS = {
    # Q1: marks and scars left by past acne are pigmentation, not active acne.
    # Longest-phrase matching means these consume the word "acne".
    "pigmentation": ["old acne", "acne mark", "acne marks", "acne scar", "acne scars", "scarring", "patchy"],
    # Prefix keywords replaced by the whole words they were meant to catch.
    "dehydration":  ["dehydrated", "dehydration"],
    "sensitivity":  ["irritated", "irritation", "irritating", "irritate", "sensitivity", "reactive", "itching", "stinging"],
    # Word forms the old substring test matched implicitly ("dry" in "dryness").
    "dryness":      ["dryness", "tightness"],
    "oiliness":     ["oiliness"],
    "dullness":     ["dullness", "glowing", "brightening"],
    "aging":        ["wrinkled"],
    # Healthcare review: "fungal" no longer matched inside "antifungal".
    "red_flag":     ["antifungal"],
    # Healthcare review decision on Q1: pitted/textured scars are information-only
    # (no score, no routine change); the engine adds a "see a dermatologist" note.
    # Single words only (plus "ice pick"), so no phrase consumes "scar".
    "pitted_scars": ["pitted", "pit", "pits", "ice pick", "boxcar", "hole", "holes", "dent", "dents", "dented", "crater", "craters", "gorto"],
}

RETIRED = {
    "keywords": [("dehydration", "dehydrat"), ("sensitivity", "irritat")],
}

CONTENT = {"PLAIN_TEXT_KEYWORDS": ADDED_KEYWORDS}
