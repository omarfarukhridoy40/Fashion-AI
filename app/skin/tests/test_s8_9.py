"""
S8-9 (owner decision 11): free-text red flags for possible skin cancer signs, with no new question: a changing mole,
a bleeding mole and a sore that doesn't heal, in English, Bangla and Banglish. They get the dermatologist banner,
the basics-only routine and their own advice (family "mole_or_sore").
"""

from django.test import SimpleTestCase

from skin.logic import RED_FLAG_ADVICE, RED_FLAG_FAMILIES
from skin.management.commands.load_initial_data import PLAIN_TEXT_KEYWORDS
from skin.migrations._content_2026_12_s8_9_red_flags import ADDED_RED_FLAGS
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd
from .test_red_flag import BASE, BASICS

CASES = (
    ("My mole is changing shape", "en"),
    ("there's a bleeding mole on my back", "en"),
    ("I have a sore that won't heal for 2 months", "en"),
    ("my mole has changed colour", "en"),
    ("গালের তিল বড় হচ্ছে", "bn"),
    ("তিল থেকে রক্ত পড়ে", "bn"),
    ("নাকের পাশে একটা ঘা শুকাচ্ছে না", "bn"),
    ("amar til boro hocche", "banglish"),
    ("til theke rokto pore", "banglish"),
    ("ekta gha shukacche na", "banglish"),
)


class MoleOrSoreContentTest(SimpleTestCase):
    def test_s8_9_every_new_keyword_is_seeded_and_has_the_family(self):
        family = set(RED_FLAG_FAMILIES["mole_or_sore"])
        seeded = set(PLAIN_TEXT_KEYWORDS["red_flag"])
        for word in ADDED_RED_FLAGS:
            self.assertIn(word, seeded, word)
            self.assertIn(word, family, word)
        self.assertIn("mole_or_sore", RED_FLAG_ADVICE)

    def test_s8_9_a_plain_mole_or_sesame_is_not_a_red_flag(self):
        for word in ("mole", "til", "তিল", "sore", "heal"):
            self.assertNotIn(word, ADDED_RED_FLAGS, word)


class MoleOrSoreEngineTest(SeededTestCase):
    def test_s8_9_each_sign_in_each_language_is_a_red_flag(self):
        for text, language in CASES:
            result = _run_full_analysis(qd(**dict(BASE, plain_text_input=text)))
            self.assertEqual(result["red_flag"]["families"] if result["red_flag"] else [], ["mole_or_sore"], f"{language}: {text}")
            rec = result["recommendation"]
            self.assertTrue(rec["basics_only"], text)
            for slot in ("morning", "night"):
                self.assertTrue({step["type"] for step in rec[slot]} <= BASICS, text)

    def test_s8_9_ordinary_words_stay_ordinary(self):
        for text in ("I have a small mole near my lip", "my acne heals slowly", "til er tel use kori", "a sore throat last week", "my acne marks won't heal"):
            result = _run_full_analysis(qd(**dict(BASE, plain_text_input=text)))
            self.assertFalse(result["red_flag"], text)
