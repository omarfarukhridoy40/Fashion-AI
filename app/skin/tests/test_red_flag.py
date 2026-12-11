"""
E-2 (D-2, decided 9 Dec 2026): a red-flag keyword shows a "see a dermatologist"
banner and limits the routine to cleanser, moisturiser and SPF: no actives, no
masks, no goal actives. The "Book a dermatologist" button renders only if its
URL name resolves (the doctor route arrives in Sprint 4).
"""

from unittest import mock

from django.test import Client
from django.urls import reverse

from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd, with_consent

BASE = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
            age_group="adult_20_27", experience="advanced", sleep="7-8", sun_exposure="high_sun",
            concerns=["acne", "pigmentation"], skin_goals=["glow"])
BASICS = {"Cleanser", "Moisturizer", "SPF"}


class RedFlagRoutingTest(SeededTestCase):
    def _run(self, text, **overrides):
        return _run_full_analysis(qd(**dict(BASE, plain_text_input=text, **overrides)))

    def test_red_flag_limits_routine_to_basics(self):
        result = self._run("I have painful cystic acne on my jaw")
        self.assertEqual(result["red_flag"]["families"], ["severe_acne"])
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "standard")
        self.assertTrue(rec["basics_only"])
        for slot in ("morning", "night"):
            self.assertTrue({step["type"] for step in rec[slot]} <= BASICS, rec[slot])
        self.assertEqual(rec["ingredients_used"], [])
        self.assertNotIn("salicylic_acid", rec["ingredient_keys"])
        self.assertIn("spf", rec["ingredient_keys"])
        self.assertEqual(result["masks"], [])
        self.assertEqual(result["goal_roadmap"], [])

    def test_red_flag_overrides_phased_mode(self):
        self.assertEqual(self._run("my skin flares up", reaction="burning")["phased_reason"], "barrier_state")
        result = self._run("my eczema flares up", reaction="burning")
        self.assertTrue(result["recommendation"]["basics_only"])
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self.assertIsNone(result["phased_reason"])
        spf = [s for s in result["recommendation"]["morning"] if s["type"] == "SPF"][0]
        self.assertIn("mineral", spf["instruction"])

    def test_no_phases_or_timeline_for_red_flag(self):
        result = self._run("cystic acne")
        self.assertIsNone(result["three_phase_plan"])
        self.assertIsNone(result["timeline"])
        self.assertIn("dermatologist", result["next_goal"])

    def test_fungal_gets_oil_free_moisturizer_and_steroid_warning(self):
        result = self._run("ringworm on my neck")
        moisturizer = result["recommendation"]["morning"][1]
        self.assertIn("oil-free", moisturizer["instruction"])
        self.assertNotIn("ceramides", result["recommendation"]["ingredient_keys"])
        self.assertTrue(any("steroid" in line for line in result["red_flag"]["advice"]))

    def test_swollen_face_gets_urgent_advice_first(self):
        advice = self._run("I have a swollen face")["red_flag"]["advice"]
        self.assertIn("emergency", advice[0])

    def test_families_are_reported_once_each_in_order(self):
        result = self._run("on isotretinoin and my rosacea and eczema are bad")
        self.assertEqual(result["red_flag"]["families"], ["prescription", "skin_condition"])

    def test_no_red_flag_is_unchanged(self):
        result = self._run("my skin is oily")
        self.assertIsNone(result["red_flag"])
        self.assertFalse(result["recommendation"].get("basics_only", False))


class RedFlagPageTest(SeededTestCase):
    def test_banner_renders_without_a_booking_route(self):
        # DR-5: the book_dermatologist route now exists, so "no route" is simulated (the guard still matters).
        data = dict(BASE, plain_text_input="there is pus and oozing")
        with mock.patch("skin.views._optional_url", return_value=None):
            response = Client().post(reverse("confirm_result"), with_consent(data))
        self.assertContains(response, 'data-testid="red-flag-banner"')
        self.assertContains(response, "dermatologist")
        self.assertNotContains(response, "Book a dermatologist")

    def test_no_banner_without_red_flag(self):
        response = Client().post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="oily skin")))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Skin Type")
        self.assertNotContains(response, 'data-testid="red-flag-banner"')

    def test_book_button_renders_when_the_route_resolves(self):
        with mock.patch("skin.views._optional_url", return_value="/doctors/"):
            response = Client().post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="cystic acne")))
        self.assertContains(response, 'href="/doctors/"')
        self.assertContains(response, "Book a dermatologist")
