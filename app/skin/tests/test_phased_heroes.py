"""
E-5: phased hero ingredients come from each phase's own keys.

Before E-5, phase 1 always promised Hyaluronic Acid (even when the routine had
none), and result.html hard-coded every phase's heroes.
"""

from django.test import Client
from django.urls import reverse

from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd, with_consent

BASE = dict(
    after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no",
    reaction="burning", experience="none", age_group="adult_20_27", sleep="7-8",
)


class PhasedHeroesTest(SeededTestCase):
    def _phases(self, concerns, **overrides):
        rec = _run_full_analysis(qd(concerns=concerns, **dict(BASE, **overrides)))["recommendation"]
        self.assertEqual(rec["mode"], "phased")
        return rec["phases"]

    def test_heroes_match_phase_keys(self):
        for phase in self._phases(["acne", "sensitivity"]):
            self.assertTrue(phase["hero_keys"])
            self.assertTrue(set(phase["hero_keys"]) <= set(phase["ingredient_keys"]))
            self.assertNotIn("spf", phase["hero_keys"])
            self.assertEqual(len(phase["hero_ingredients"]), len(phase["hero_keys"]))

    def test_no_hyaluronic_hero_without_dehydration(self):
        phase1 = self._phases(["acne", "sensitivity"])[0]
        self.assertNotIn("hyaluronic_acid", phase1["hero_keys"])
        self.assertNotIn("Hyaluronic Acid", phase1["hero_ingredients"])

    def test_phase3_heroes_in_routine_order(self):
        phase3 = self._phases(["acne", "sensitivity"])[2]
        self.assertEqual(phase3["hero_keys"], ["niacinamide", "azelaic_acid"])

    def test_eye_cream_is_keyed_but_not_a_hero(self):
        # Deliberate: heroes are the phase's treatment serums (and the phase-1
        # moisturizer); the caffeine eye cream still gets product cards via keys.
        phase2 = self._phases(["acne", "sensitivity", "dark_circles"])[1]
        self.assertIn("caffeine", phase2["morning_keys"])
        self.assertNotIn("caffeine", phase2["hero_keys"])

    def test_different_routines_show_different_heroes(self):
        plain = self._phases(["acne", "sensitivity"])[0]
        dehydrated = self._phases(["acne", "sensitivity"], after_wash="tight")[0]  # tight + oily T-zone = Dehydrated
        self.assertIn("hyaluronic_acid", dehydrated["hero_keys"])
        self.assertNotEqual(plain["hero_keys"], dehydrated["hero_keys"])

    def test_result_page_renders_engine_heroes(self):
        client = Client()
        data = dict(BASE, concerns=["acne", "sensitivity"])
        response = client.post(reverse("confirm_result"), with_consent(data))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("Hero Ingredients Across All Phases", html)
        hero_card = html.split('data-testid="phased-heroes"')[1].split('class="card-label"')[0]
        self.assertIn("Centella Asiatica (Cica)", hero_card)
        self.assertIn("Azelaic Acid 10%", hero_card)
        self.assertNotIn("Hyaluronic Acid", hero_card)
