"""
Frozen content snapshot: E-15 (owner decision 6, 9 December 2026).

Used only by migration 0009. Do NOT edit it to change content: content changes
get their own data migration. Pregnancy words in the free text are no longer red
flags. They move to the information-only "pregnancy" keyword group, which
switches on the pregnancy filter and scores nothing.

"melasma pregnancy" is retired without a replacement: "pregnancy" alone catches
it, and without the two-word phrase "melasma" scores as pigmentation again
(longest-phrase matching let the phrase consume it).
"""

ADDED_KEYWORDS = {
    "pregnancy": ["pregnant", "pregnancy", "breastfeeding"],
}

RETIRED = {
    "keywords": [
        ("red_flag", "melasma pregnancy"),
        ("red_flag", "pregnant"),
        ("red_flag", "pregnancy"),
        ("red_flag", "breastfeeding"),
    ],
}

CONTENT = {"PLAIN_TEXT_KEYWORDS": ADDED_KEYWORDS}
