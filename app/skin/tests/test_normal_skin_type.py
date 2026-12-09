"""
E-9 (D-4, decided 9 Dec 2026): fully balanced answers (normal after washing,
normal later, pores not visible, no flaking) are the Normal skin type.
"""

from django.test import Client, SimpleTestCase
from django.urls import reverse

from skin.logic import calculate_skin_type
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd, with_consent

BALANCED = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no")


class NormalSkinTypeTest(SimpleTestCase):
    def test_fully_balanced_is_normal(self):
        self.assertEqual(calculate_skin_type(BALANCED)[0], "Normal")

    def test_scores_keep_the_balance_floor(self):
        self.assertEqual(calculate_skin_type(BALANCED), ("Normal", 2, 2))

    def test_any_imbalance_is_not_normal(self):
        for field, value in [("after_wash", "tight"), ("after_wash", "oily"), ("after_hours", "oily_tzone"),
                             ("after_hours", "dry"), ("pores", "visible"), ("flaky", "sometimes"), ("flaky", "seasonal"),
                             ("after_hours", "very_oily"), ("pores", "very_visible"), ("flaky", "yes_often")]:
            with self.subTest(**{field: value}):
                self.assertNotEqual(calculate_skin_type(dict(BALANCED, **{field: value}))[0], "Normal")


class NormalSkinResultTest(SeededTestCase):
    def test_normal_result_renders_and_gets_a_routine(self):
        result = _run_full_analysis(qd(**BALANCED, reaction="fine", experience="basic", age_group="adult_20_27",
                                       sleep="7-8", concerns=["dullness"]))
        self.assertFalse(result.get("error"))
        self.assertEqual(result["skin_type"], "Normal")
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self.assertIn("spf", result["recommendation"]["ingredient_keys"])
        self.assertTrue(result["masks"])
        self.assertIn("balanced", result["skin_story"].lower())

    def test_normal_with_no_concerns(self):
        result = _run_full_analysis(qd(**BALANCED, reaction="fine", experience="basic", age_group="adult_20_27",
                                       sleep="7-8", concerns=["none"]))
        self.assertEqual(result["skin_type"], "Normal")
        self.assertIn("spf", result["recommendation"]["ingredient_keys"])


class NormalCopyTest(SeededTestCase):
    def test_result_page_describes_normal_skin(self):
        data = dict(BALANCED, reaction="fine", experience="basic", age_group="adult_20_27", sleep="7-8",
                    sun_exposure="low_sun", concerns=["none"])
        response = Client().post(reverse("confirm_result"), with_consent(data))
        self.assertContains(response, "Balanced oil and moisture, no flaking")
