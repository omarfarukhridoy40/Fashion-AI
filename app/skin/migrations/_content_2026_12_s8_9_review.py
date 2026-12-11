"""
Frozen content snapshot: the S8-9 healthcare-review additions (11 December 2026), used only by migration 0022.

More phrasings of a changing, itching or bleeding mole (তিল, আঁচিল) and a sore that doesn't heal, in English, Bangla
(with না joined to the verb) and Banglish. skin.red_flag_words also flags a mole word with a change word, or a sore word
with a not-healing phrase, anywhere in one sentence. PROVISIONAL until a native reader and the dermatologist confirm.
Do NOT edit it to change content: content changes get their own data migration.
"""

ADDED_RED_FLAGS = [
    'itchy mole',
    'mole got bigger',
    'mole has grown',
    'mole changed colour',
    'mole changed color',
    'mole changed shape',
    'ulcer not healing',
    'sore not going away',
    'নতুন তিল',
    'তিল চুলকায়',
    'তিল চুলকাচ্ছে',
    'আঁচিল বড় হচ্ছে',
    'আঁচিল থেকে রক্ত',
    'ঘা শুকাচ্ছেনা',
    'ঘা সারছেনা',
    'ঘা ভালো হচ্ছে না',
    'ক্ষত ভালো হচ্ছে না',
    'notun til',
    'til chulkay',
    'achil boro hocche',
    'achil theke rokto',
    'gha valo hocche na',
    'gha shukasse na',
    'gha sarse na',
]

CONTENT = {"PLAIN_TEXT_KEYWORDS": {"red_flag": ADDED_RED_FLAGS}}
