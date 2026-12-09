"""
E-13 (Q2): free-text keywords match whole words, with plural folding and
longest-phrase-first consumption. Q1: "old acne", "acne mark(s)", "acne scar(s)"
count as pigmentation, not active acne.
"""

from django.test import SimpleTestCase

from skin.db_access import get_plain_text_keywords
from skin.logic import PITTED_SCAR_NOTE, _words, extract_plain_text_signals, match_keywords

from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

KEYWORDS = {
    "acne": ["acne", "pimple", "breakout"],
    "pigmentation": ["dark spot", "dark spots", "acne mark", "acne scar", "old acne", "patch"],
    "sensitivity": ["red", "burn", "burning"],
    "dullness": ["tired"],
    "dark_circles": ["tired eyes"],
    "red_flag": ["pus"],
}


def concerns(text):
    detected, _ = match_keywords(text, KEYWORDS)
    return detected


class MatchKeywordsTest(SimpleTestCase):
    def test_no_substring_matches(self):
        self.assertEqual(concerns("I always look tired"), {"dullness": 1})   # not "red"
        self.assertEqual(concerns("I push my hair back"), {})                # not "pus"
        self.assertEqual(concerns("heartburn"), {})                          # not "burn"

    def test_plural_folding(self):
        self.assertEqual(concerns("pimples and breakouts"), {"acne": 2})
        self.assertEqual(concerns("dark patches"), {"pigmentation": 1})

    def test_singular_and_plural_count_once(self):
        self.assertEqual(concerns("a dark spot, then more dark spots"), {"pigmentation": 1})

    def test_longest_phrase_wins_and_consumes(self):
        self.assertEqual(concerns("my tired eyes"), {"dark_circles": 1})
        self.assertEqual(concerns("acne scars"), {"pigmentation": 1})
        self.assertEqual(concerns("marks from old acne"), {"pigmentation": 1})

    def test_bare_acne_still_counts(self):
        self.assertEqual(concerns("active acne and acne marks"), {"acne": 1, "pigmentation": 1})

    def test_case_and_punctuation(self):
        self.assertEqual(concerns("RED, Burning!"), {"sensitivity": 2})

    def test_matched_list_reports_each_keyword_once(self):
        _, matched = match_keywords("pimples, pimple", KEYWORDS)
        self.assertEqual(matched, [{"keyword": "pimple", "maps_to": "acne"}])

    def test_bengali_word_is_one_token(self):
        detected, _ = match_keywords("আমার মুখে দাগ আছে", {"pigmentation": ["দাগ"], "acne": ["দ"]})
        self.assertEqual(detected, {"pigmentation": 1})

    def test_fold_edge_cases(self):
        keywords = {"red_flag": ["pus"], "x": ["glass"], "y": ["eye"]}
        self.assertEqual(match_keywords("pus", keywords)[0], {"red_flag": 1})
        self.assertEqual(match_keywords("glasses and eyes", keywords)[0], {"x": 1, "y": 1})
        self.assertEqual(match_keywords("always", {"z": ["always"]})[0], {"z": 1})

    def test_apostrophes_and_hyphens(self):
        self.assertEqual(concerns("dark-spots won't fade"), {"pigmentation": 1})

    def test_empty_text(self):
        self.assertEqual(match_keywords("", KEYWORDS), ({}, []))


class SeededKeywordContentTest(SeededTestCase):
    """The seeded keyword content (E-13 + Q1) behaves as decided."""

    def _detected(self, text):
        return extract_plain_text_signals(text)[0]

    def test_q1_phrases_are_pigmentation(self):
        for text in ["old acne", "acne marks", "acne mark", "acne scars", "acne scar"]:
            with self.subTest(text=text):
                detected = self._detected(f"I have {text}")
                self.assertIn("pigmentation", detected)
                self.assertNotIn("acne", detected)

    def test_prefix_keywords_became_whole_words(self):
        self.assertIn("dehydration", self._detected("my skin feels dehydrated"))
        self.assertIn("sensitivity", self._detected("it gets irritated easily"))

    def test_common_word_forms_still_match(self):
        self.assertIn("dryness", self._detected("dryness on my cheeks"))
        self.assertIn("sensitivity", self._detected("very sensitive skin, sensitivity everywhere"))
        self.assertIn("oiliness", self._detected("oiliness by noon"))

    def test_no_cross_concern_keyword_collisions(self):
        owner = {}
        for concern, keywords in get_plain_text_keywords().items():
            for keyword in keywords:
                phrase = tuple(_words(keyword))
                self.assertEqual(owner.setdefault(phrase, concern), concern, f"{keyword!r} folds onto another concern's keyword")

    def test_age_is_not_old_acne(self):
        for text in ["I am 19 years old. Acne on my chin", "19 years old acne on my chin", "I'm 22 yo, acne everywhere"]:
            with self.subTest(text=text):
                detected = self._detected(text)
                self.assertIn("acne", detected)
                self.assertNotIn("pigmentation", detected)

    def test_antifungal_is_a_red_flag(self):
        self.assertIn("red_flag", self._detected("I used an antifungal cream"))

    def test_pitted_scars_add_note_without_scoring(self):
        base = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no", reaction="fine",
                    experience="basic", age_group="adult_20_27", sleep="7-8", concerns=["none"])
        plain = _run_full_analysis(qd(**base, plain_text_input="acne scars on my cheeks"))
        pitted = _run_full_analysis(qd(**base, plain_text_input="pitted acne scars on my cheeks"))
        self.assertEqual(plain["top_concerns"], pitted["top_concerns"])
        self.assertIn(PITTED_SCAR_NOTE, pitted["recommendation"]["notes"])
        self.assertNotIn(PITTED_SCAR_NOTE, plain["recommendation"]["notes"])
        self.assertIn("pigmentation", pitted["top_concerns"])

    def test_tired_is_not_red(self):
        self.assertNotIn("sensitivity", self._detected("I look tired"))
