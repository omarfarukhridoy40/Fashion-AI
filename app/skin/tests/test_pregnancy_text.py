"""
E-15 (owner decision 6, 9 Dec 2026): pregnancy words in the free text are not
red flags. They switch on the same pregnancy filter as answering "yes", even if
the question was answered "no" or skipped, and the user sees one awareness line.
The question gets the same single line.
"""

from django.test import Client
from django.urls import reverse

from skin.logic import PREGNANCY_AWARENESS, pregnancy_unsafe_keys, unsafe_word_pattern
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, all_routine_keys, qd, with_consent

# The same oily/aging profile test_pregnancy.py uses: without the filter it gets
# the salicylic cleanser, BHA toner, tranexamic acid and retinol.
STANDARD = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", reaction="fine",
                age_group="adult_35_plus", experience="advanced", sun_exposure="high_sun",
                concerns=["acne", "pigmentation", "aging"], skin_goals=["anti_aging", "even_tone"])
PHASED = dict(STANDARD, concerns=["acne", "pigmentation"], reaction="burning")


class PregnancyTextTest(SeededTestCase):
    def _run(self, **fields):
        result = _run_full_analysis(qd(**fields))
        self.assertFalse(result.get("error"), result)
        return result

    def _assert_filtered(self, result):
        self.assertTrue(result["pregnancy_filter"])
        unsafe = pregnancy_unsafe_keys() & set(all_routine_keys(result["recommendation"]))
        self.assertEqual(unsafe, set(), "unsafe ingredient left in the routine")
        self.assertEqual(result["pregnancy_awareness"], PREGNANCY_AWARENESS)

    def test_text_alone_is_not_a_red_flag(self):
        result = self._run(**STANDARD, plain_text_input="I am pregnant and getting dark patches")
        self.assertIsNone(result["red_flag"])
        self.assertFalse(result["recommendation"].get("basics_only", False))
        self.assertEqual(result["pregnancy_sources"], ["text"])
        self._assert_filtered(result)

    def test_text_wins_over_a_no_answer(self):
        result = self._run(**STANDARD, pregnancy="no", plain_text_input="breastfeeding my baby, skin is oily")
        self._assert_filtered(result)

    def test_text_with_a_skipped_question_in_phased_mode(self):
        result = self._run(**PHASED, plain_text_input="pregnancy melasma on my cheeks")
        self.assertEqual(result["recommendation"]["mode"], "phased")
        self._assert_filtered(result)

    def test_melasma_still_scores_as_pigmentation(self):
        result = self._run(**STANDARD, plain_text_input="melasma pregnancy")
        self.assertIn("pigmentation", result["plain_text_signals"])
        self.assertIn("pregnancy", result["plain_text_signals"])

    def test_goals_drop_unsafe_ingredients_for_text(self):
        result = self._run(**STANDARD, plain_text_input="I'm pregnant")
        phase3 = " ".join(i for goal in result["goal_roadmap"] for i in goal["phase3_ingredients"]).lower()
        for word in ("retinol", "salicylic", "arbutin", "tranexamic"):
            self.assertNotIn(word, phase3)

    def test_question_yes_gets_the_same_single_line(self):
        result = self._run(**STANDARD, pregnancy="yes")
        self.assertEqual(result["pregnancy_sources"], ["question"])
        self._assert_filtered(result)
        self.assertFalse(any("leaves out" in note for note in result["recommendation"]["notes"]))

    def test_text_with_another_red_flag_keeps_that_red_flag(self):
        result = self._run(**STANDARD, plain_text_input="pregnant and I have cystic acne")
        self.assertEqual(result["red_flag"]["families"], ["severe_acne"])
        self.assertTrue(result["pregnancy_filter"])

    def test_no_mention_no_filter(self):
        result = self._run(**STANDARD, pregnancy="no", plain_text_input="oily skin and dark spots")
        self.assertFalse(result["pregnancy_filter"])
        self.assertEqual(result["pregnancy_awareness"], "")
        self.assertTrue(pregnancy_unsafe_keys() & set(all_routine_keys(result["recommendation"])))

    def test_result_page_shows_the_awareness_line(self):
        client = Client()
        data = dict(STANDARD, plain_text_input="I am pregnant")
        response = client.post(reverse("confirm_result"), with_consent(qd(**data)))
        self.assertContains(response, PREGNANCY_AWARENESS)
        self.assertNotContains(response, 'data-testid="red-flag-banner"')

    def test_negated_mention_still_filters(self):
        # Deliberate: whole-word matching can't read "not pregnant", and switching
        # the filter on only swaps in milder ingredients (fails safe).
        result = self._run(**STANDARD, pregnancy="no", plain_text_input="I'm not pregnant")
        self.assertTrue(result["pregnancy_filter"])


class PregnancyTextLeakTest(SeededTestCase):
    """healthcare-reviewer: no user-facing text names an unsafe active once text switches the filter on."""

    def _texts(self, result):
        rec = result["recommendation"]
        texts = [result.get("next_goal") or ""] + list(rec.get("notes", []))
        texts += [i["label"] if isinstance(i, dict) else i for i in rec.get("ingredients_used", [])]
        for phase in rec.get("phases", []):
            texts += [h["label"] if isinstance(h, dict) else str(h) for h in phase.get("hero_ingredients", [])]
            texts += [s["instruction"] for s in phase["morning"] + phase["night"]]
        texts += [s["instruction"] for s in rec.get("morning", []) + rec.get("night", [])]
        for goal in result["goal_roadmap"]:
            texts += [goal["roadmap_text"]] + list(goal["phase3_ingredients"])
        for cause in result.get("dullness_causes", []):
            texts += list(cause.get("ingredients", []))
        return texts

    def test_no_unsafe_word_anywhere(self):
        pattern = unsafe_word_pattern()
        for name, fields in (("standard", STANDARD), ("phased", PHASED)):
            with self.subTest(mode=name):
                result = _run_full_analysis(qd(**fields, plain_text_input="I am pregnant"))
                leaks = [t for t in self._texts(result) if pattern.search(t)]
                self.assertEqual(leaks, [])


class PregnancyKeywordMigrationTest(SeededTestCase):
    def test_0009_moves_the_words_out_of_red_flag(self):
        from django.apps import apps
        import importlib

        from skin.models import PlainTextKeyword

        # An old database: the words are still red flags.
        PlainTextKeyword.objects.filter(concern_key="pregnancy").delete()
        for word in ("melasma pregnancy", "pregnant", "pregnancy", "breastfeeding"):
            PlainTextKeyword.objects.update_or_create(concern_key="red_flag", keyword=word, defaults={"is_active": True})
        importlib.import_module("skin.migrations.0009_pregnancy_keywords").forwards(apps, None)
        active = PlainTextKeyword.objects.filter(is_active=True)
        self.assertFalse(active.filter(concern_key="red_flag", keyword__in=["pregnant", "pregnancy", "breastfeeding", "melasma pregnancy"]).exists())
        self.assertEqual(set(active.filter(concern_key="pregnancy").values_list("keyword", flat=True)), {"pregnant", "pregnancy", "breastfeeding"})
