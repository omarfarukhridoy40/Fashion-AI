"""
SA-3 (owner decision Q6, 9 Dec 2026): the RS-11 questionnaire as written.
Reworded items, midday blotting check, new optional `mark_tendency`, age
"prefer not to say" (`unknown`), and `sleep` dropped from the form and from
recommended_fields (the engine still reads it on legacy rows).
"""

from django.test import Client
from django.urls import reverse

from skin.logic import run_skin_engine, validate_minimum_data

from .helpers import SeededTestCase, qd

OILY_ACNE = dict(after_wash="oily", after_hours="very_oily", pores="visible", flaky="no", reaction="fine",
                 age_group="adult_20_27", experience="advanced", sun_exposure="medium_sun", concerns=["acne"])


class MarkTendencyTest(SeededTestCase):
    def _scores(self, **overrides):
        return run_skin_engine(qd(**dict(OILY_ACNE, **overrides)))["scores"]

    def test_lingers_adds_one_to_pigmentation_when_acne_selected(self):
        self.assertEqual(self._scores(mark_tendency="lingers")["pigmentation"],
                         self._scores(mark_tendency="fades")["pigmentation"] + 1)

    def test_lingers_adds_nothing_without_acne_or_pigmentation(self):
        balanced = dict(after_wash="normal", after_hours="normal", pores="not_visible", concerns=["dullness"])
        self.assertEqual(self._scores(mark_tendency="lingers", **balanced)["pigmentation"],
                         self._scores(mark_tendency="fades", **balanced)["pigmentation"])

    def test_lingers_starts_the_bha_toner_low(self):
        rec = run_skin_engine(qd(**dict(OILY_ACNE, mark_tendency="lingers")))["recommendation"]
        toner = [s for s in rec["night"] if s.get("ingredient") == "salicylic_acid"]
        self.assertTrue(toner)
        self.assertIn("0.5-1%", toner[0]["instruction"])

    def test_unsure_and_missing_behave_like_fades(self):
        fades = run_skin_engine(qd(**dict(OILY_ACNE, mark_tendency="fades")))
        for value in ("unsure", None):
            data = dict(OILY_ACNE) if value is None else dict(OILY_ACNE, mark_tendency=value)
            result = run_skin_engine(qd(**data))
            self.assertEqual(result["scores"], fades["scores"])
            self.assertEqual(result["recommendation"]["ingredient_keys"], fades["recommendation"]["ingredient_keys"])

    def test_invalid_value_normalizes_to_unsure(self):
        self.assertEqual(run_skin_engine(qd(**dict(OILY_ACNE, mark_tendency="maybe")))["mark_tendency"], "unsure")

    def test_note_shows_without_acne_but_not_with_a_red_flag(self):
        from skin.logic import MARK_TENDENCY_NOTE
        balanced = dict(OILY_ACNE, after_wash="normal", after_hours="normal", pores="not_visible",
                        concerns=["none"], mark_tendency="lingers")
        self.assertIn(MARK_TENDENCY_NOTE, run_skin_engine(qd(**balanced))["recommendation"]["notes"])
        flagged = run_skin_engine(qd(**dict(balanced, plain_text_input="cystic acne")))
        self.assertNotIn(MARK_TENDENCY_NOTE, flagged["recommendation"]["notes"])

    def test_detected_pigmentation_triggers_the_boost(self):
        # Pigmentation not selected, but scored >= 2 by the 35+ age boost.
        base = dict(concerns=["dullness"], age_group="adult_35_plus", after_wash="normal", after_hours="normal", pores="not_visible")
        self.assertEqual(self._scores(mark_tendency="lingers", **base)["pigmentation"],
                         self._scores(mark_tendency="fades", **base)["pigmentation"] + 1)


class SleepDroppedTest(SeededTestCase):
    def test_unknown_sleep_keeps_the_dehydration_fallback(self):
        data = dict(after_wash="tight", after_hours="dry", pores="not_visible", flaky="sometimes", reaction="fine",
                    age_group="adult_20_27", experience="basic", sun_exposure="low_sun", concerns=["dullness"])
        causes = [c["cause"] for c in run_skin_engine(qd(**data))["dullness_causes"]]
        self.assertNotIn("sleep_deprivation", causes)
        self.assertIn("dehydration", causes)

    def test_sleep_is_not_recommended(self):
        ok, missing, filled, penalty = validate_minimum_data(qd(**OILY_ACNE))
        self.assertTrue(ok)
        self.assertNotIn("sleep", missing)
        self.assertEqual(penalty, 0)
        self.assertEqual(filled.get("sleep", ""), "")

    def test_legacy_sleep_answer_still_scores(self):
        short = run_skin_engine(qd(**dict(OILY_ACNE, sleep="<5")))["scores"]
        none = run_skin_engine(qd(**OILY_ACNE))["scores"]
        self.assertGreater(short["dark_circles"], none["dark_circles"])


class FormTest(SeededTestCase):
    def setUp(self):
        self.html = Client().get(reverse("skin_form")).content.decode()

    def test_new_and_removed_questions(self):
        self.assertIn('name="mark_tendency"', self.html)
        self.assertIn('name="age_group" id="ag5" value="unknown"', self.html)
        self.assertNotIn('name="sleep"', self.html)

    def test_midday_blotting_wording(self):
        self.assertIn("press a tissue on your forehead, nose and cheeks", self.html)
        self.assertNotIn("2–3 hours later", self.html)

    def test_reaction_no_longer_mentions_breakouts(self):
        self.assertNotIn("redness, bumps or breakouts", self.html)
