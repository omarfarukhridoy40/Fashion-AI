"""
S8-9 (owner decision 11): the red-flag words of the "mole_or_sore" family (possible skin cancer signs, NICE NG12):
a changing or bleeding mole and a sore that doesn't heal, in English, Bangla and Banglish. Pure constants, kept out of
logic.py so sync_engine_text doesn't list them as sentences to translate. The same words are seeded as content by
load_initial_data and migration 0021; skin.tests.test_s8_9 keeps the three lists equal.
"""

MOLE_OR_SORE_WORDS = (
    "changing mole", "mole changing", "mole is changing", "mole has changed", "mole changed", "mole is growing",
    "mole growing", "growing mole", "mole getting bigger", "mole is getting bigger", "new mole", "mole itches",
    "bleeding mole", "mole bleeding", "mole is bleeding", "mole bleeds", "mole bled",
    "sore that won't heal", "sore that doesn't heal", "sore that does not heal", "sore not healing", "non-healing sore",
    "non healing sore", "sore won't heal", "sore doesn't heal", "sore not healed", "wound not healing", "wound won't heal",
    "wound that won't heal", "wound that doesn't heal",
    "তিল বড় হচ্ছে", "তিল বড় হয়েছে", "তিল বদলাচ্ছে", "তিল বদলে গেছে", "তিলের রং বদলাচ্ছে", "তিল থেকে রক্ত", "তিলে রক্ত",
    "ঘা শুকাচ্ছে না", "ঘা শুকায় না", "ঘা সারছে না", "ঘা সারে না", "ক্ষত শুকাচ্ছে না", "ক্ষত সারছে না", "ক্ষত শুকায় না",
    "til boro hocche", "til boro hoyeche", "til bodlacche", "til theke rokto", "tile rokto",
    "gha shukacche na", "gha shukay na", "gha sarche na", "ghaa shukacche na", "khoto shukacche na", "khoto sarche na",
)
