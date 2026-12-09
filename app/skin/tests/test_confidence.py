"""
SA-2: a 0-100 confidence score from missing answers and contradictions, shown
on the confirm and result pages, with a text-only "add a face scan" hint when low.
"""

from django.test import Client, SimpleTestCase
from django.urls import reverse

from skin.logic import (
    ISSUE_OILY_SIGNALS_ON_DRY, ISSUE_OILY_WASH_DRY_LATER, NOTE_ACNE_WITHOUT_SIGNALS,
    NOTE_DRYNESS_WITH_OILY_SKIN, NOTE_OIL_WITH_DRY_SKIN, compute_confidence, run_skin_engine,
)

from .helpers import SeededTestCase, qd, with_consent

FULL = dict(after_wash="oily", after_hours="very_oily", pores="visible", flaky="no", reaction="fine",
            age_group="adult_20_27", experience="basic", sun_exposure="medium_sun", concerns=["excess_oil"])


class ComputeConfidenceTest(SimpleTestCase):
    def test_complete_consistent_answers_score_100(self):
        self.assertEqual(compute_confidence([], []), {"score": 100, "level": "high", "reasons": [], "suggest_face_scan": False})

    def test_each_missing_answer_costs_10(self):
        result = compute_confidence(["pores", "experience"], [])
        self.assertEqual((result["score"], result["level"]), (80, "high"))
        self.assertIn("pores", result["reasons"][0])

    def test_each_contradiction_costs_15(self):
        result = compute_confidence([], [NOTE_ACNE_WITHOUT_SIGNALS, ISSUE_OILY_WASH_DRY_LATER])
        self.assertEqual((result["score"], result["level"]), (70, "moderate"))

    def test_one_root_cause_counts_once(self):
        # Excess oil chosen on a Dry type raises two texts; they share a cause.
        result = compute_confidence([], [NOTE_OIL_WITH_DRY_SKIN, ISSUE_OILY_SIGNALS_ON_DRY, ISSUE_OILY_SIGNALS_ON_DRY])
        self.assertEqual(result["score"], 85)
        self.assertIn("oily and dry", result["reasons"][0])

    def test_low_suggests_a_face_scan_and_never_goes_below_zero(self):
        every_cause = [NOTE_DRYNESS_WITH_OILY_SKIN, NOTE_ACNE_WITHOUT_SIGNALS, NOTE_OIL_WITH_DRY_SKIN, ISSUE_OILY_WASH_DRY_LATER]
        low = compute_confidence(["pores", "flaky", "reaction", "experience", "age_group"], every_cause)
        self.assertEqual((low["score"], low["level"], low["suggest_face_scan"]), (0, "low", True))


class EngineConfidenceTest(SeededTestCase):
    def test_engine_reports_confidence(self):
        self.assertEqual(run_skin_engine(qd(**FULL))["confidence"]["score"], 100)

    def test_informational_issue_costs_nothing(self):
        # Tight after washing, oily later: the engine explains it is NOT a contradiction.
        result = run_skin_engine(qd(**dict(FULL, after_wash="tight")))
        self.assertTrue(any("NOT a contradiction" in issue for issue in result["issues"]))
        self.assertEqual(result["confidence"]["score"], 100)

    def test_warning_and_card_agree(self):
        for data in (FULL, {k: v for k, v in FULL.items() if k not in ("pores", "flaky", "experience")},
                     dict(after_wash="oily", after_hours="dry", concerns=["acne"])):
            result = run_skin_engine(qd(**data))
            self.assertEqual(result["show_confidence_warning"], result["confidence"]["level"] != "high")

    def test_skips_and_contradictions_lower_it(self):
        data = {k: v for k, v in FULL.items() if k not in ("pores", "flaky", "experience")}
        data.update(after_wash="oily", after_hours="dry")
        confidence = run_skin_engine(qd(**data))["confidence"]
        self.assertLess(confidence["score"], 60)
        self.assertTrue(confidence["suggest_face_scan"])


class ConfidencePageTest(SeededTestCase):
    def test_shown_on_the_confirm_page(self):
        response = Client().post(reverse("skin_form"), with_consent(FULL))
        self.assertTemplateUsed(response, "skin_profile/confirm.html")
        self.assertContains(response, 'data-testid="confidence-score"')
        self.assertContains(response, "100/100")
        self.assertNotContains(response, 'data-testid="face-scan-hint"')

    def test_shown_on_the_result_page_with_the_face_scan_hint_when_low(self):
        data = dict(after_wash="oily", after_hours="dry", concerns=["acne"], confirmed="true")
        response = Client().post(reverse("confirm_result"), with_consent(data))
        self.assertTemplateUsed(response, "skin_profile/result.html")
        self.assertContains(response, 'data-testid="confidence-score"')
        self.assertContains(response, "Improve accuracy: add a face scan.")

    def test_no_face_scan_hint_on_a_confident_result(self):
        response = Client().post(reverse("confirm_result"), with_consent(dict(FULL, confirmed="true")))
        self.assertContains(response, "100/100")
        self.assertNotContains(response, 'data-testid="face-scan-hint"')
