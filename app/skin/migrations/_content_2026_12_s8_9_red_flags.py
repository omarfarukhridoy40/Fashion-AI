"""
Frozen content snapshot: S8-9 (owner decision 11, 11 December 2026), red-flag keywords for possible skin cancer signs.

Used only by migration 0021. Do NOT edit it to change content: content changes get their own data migration.
A changing or bleeding mole and a sore that doesn't heal (NICE NG12 suspected skin cancer; the British Association
of Dermatologists' mole and non-healing lesion advice), in English, Bangla and Banglish. Only phrases: a bare
"mole", "til"/"তিল" (also sesame) or "sore" is never a red flag. Bangla and Banglish are PROVISIONAL until a
native reader and the dermatologist confirm them (docs/review/clinical-decisions.md).
"""

ADDED_RED_FLAGS = [
    # English: a changing mole
    "changing mole", "mole changing", "mole is changing", "mole has changed", "mole changed", "mole is growing",
    "mole growing", "growing mole", "mole getting bigger", "mole is getting bigger", "new mole", "mole itches",
    # English: a bleeding mole
    "bleeding mole", "mole bleeding", "mole is bleeding", "mole bleeds", "mole bled",
    # English: a sore that doesn't heal
    "sore that won't heal", "sore that doesn't heal", "sore that does not heal", "sore not healing", "non-healing sore",
    "non healing sore", "sore won't heal", "sore doesn't heal", "sore not healed", "wound not healing", "wound won't heal",
    "wound that won't heal", "wound that doesn't heal",
    # Bangla
    "তিল বড় হচ্ছে", "তিল বড় হয়েছে", "তিল বদলাচ্ছে", "তিল বদলে গেছে", "তিলের রং বদলাচ্ছে", "তিল থেকে রক্ত", "তিলে রক্ত",
    "ঘা শুকাচ্ছে না", "ঘা শুকায় না", "ঘা সারছে না", "ঘা সারে না", "ক্ষত শুকাচ্ছে না", "ক্ষত সারছে না", "ক্ষত শুকায় না",
    # Banglish
    "til boro hocche", "til boro hoyeche", "til bodlacche", "til theke rokto", "tile rokto",
    "gha shukacche na", "gha shukay na", "gha sarche na", "ghaa shukacche na", "khoto shukacche na", "khoto sarche na",
]

CONTENT = {"PLAIN_TEXT_KEYWORDS": {"red_flag": ADDED_RED_FLAGS}}
