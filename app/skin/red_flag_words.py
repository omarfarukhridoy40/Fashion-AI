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
    # S8-9 healthcare review (migration 0022)
    "itchy mole", "mole got bigger", "mole has grown", "mole changed colour", "mole changed color", "mole changed shape", "ulcer not healing", "sore not going away", "নতুন তিল", "তিল চুলকায়", "তিল চুলকাচ্ছে", "আঁচিল বড় হচ্ছে", "আঁচিল থেকে রক্ত", "ঘা শুকাচ্ছেনা", "ঘা সারছেনা", "ঘা ভালো হচ্ছে না", "ক্ষত ভালো হচ্ছে না", "notun til", "til chulkay", "achil boro hocche", "achil theke rokto", "gha valo hocche na", "gha shukasse na", "gha sarse na",
)

# Healthcare review H1 (S8-9): a fixed phrase misses "the mole on my arm is getting bigger". So within one sentence, a mole
# word together with a change word, or a sore word together with a not-healing phrase, is also this red flag. Sentences,
# not clauses: "my mole, it's growing" must count. "new" is not a change word here (too common); "new mole" is a phrase.
import re  # noqa: E402  (kept next to the rule it serves)

_SENTENCE = re.compile(r"[.!?;\n।]+")
_MOLE = re.compile(r"(?<![^\W\d_])(?:moles?|til(?:er|e|ta|ti)?|achil|তিল(?:টা|টি|ের|ে|গুলো)?|আঁচিল(?:টা|টি|ের|ে)?)(?![^\W\d_])",
                   re.IGNORECASE)
_MOLE_CHANGE = re.compile(
    r"(?<![^\W\d_])(?:chang\w*|grow\w*|grew|bigger|larger|darker|bleed\w*|bled|itch\w*|irregular|uneven|spreading"
    r"|boro|bodl\w*|palt\w*|rokto|rong|chulk\w*)(?![^\W\d_])"
    r"|বড়|বদল|পাল্ট|রক্ত|রং|রঙ|চুলকা|আকার", re.IGNORECASE)
_SORE = re.compile(r"(?<![^\W\d_])(?:sores?|wounds?|ulcers?|gha|ghaw|khoto)(?![^\W\d_])|ঘা|ক্ষত", re.IGNORECASE)
_NOT_HEALING = re.compile(
    r"(?:won'?t|doesn'?t|does not|didn'?t|isn'?t|is not|not|never)\s+(?:\w+\s+)?(?:heal\w*|go(?:ing)? away)"
    r"|keeps? bleeding|shuka\w*\s*na|sar\w*\s*na|valo\s+hocche\s+na|bhalo\s+hocche\s+na"
    r"|শুকা\S*\s*না|শুকাচ্ছেনা|শুকায়না|সার\S*\s*না|সারছেনা|ভালো\s+হচ্ছে\s*না", re.IGNORECASE)


def mole_or_sore_signs(text):
    """The family words for a mole-and-change or sore-and-not-healing sentence in `text` (at most one of each)."""
    found = []
    for sentence in _SENTENCE.split(text or ""):
        if _MOLE.search(sentence) and _MOLE_CHANGE.search(sentence) and "changing mole" not in found:
            found.append("changing mole")
        if _SORE.search(sentence) and _NOT_HEALING.search(sentence) and "sore that doesn't heal" not in found:
            found.append("sore that doesn't heal")
    return found
