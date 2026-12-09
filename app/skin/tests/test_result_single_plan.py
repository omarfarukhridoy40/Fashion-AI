"""
Follow-up 3 (E-5 open item): the result page showed two plans that disagree:
the engine's phases and routine.three_phase_plan's own Phase 1/2 step lists.
The engine recommendation is now the only source of routine steps on the page.
"""

from django.test import Client
from django.urls import reverse

from .helpers import SeededTestCase, with_consent

PHASED = dict(after_wash="oily", after_hours="very_oily", pores="visible", flaky="no", reaction="burning",
              age_group="adult_20_27", experience="basic", sun_exposure="medium_sun", concerns=["acne", "pigmentation"],
              skin_goals=["even_tone"], confirmed="true")
STANDARD = dict(PHASED, reaction="fine", concerns=["excess_oil"])


class SinglePlanTest(SeededTestCase):
    def _page(self, data):
        response = Client().post(reverse("confirm_result"), with_consent(data))
        self.assertTemplateUsed(response, "skin_profile/result.html")
        return response.context["recommendation"], response.content.decode()

    def _engine_steps(self, rec):
        phases = rec["phases"] if rec["mode"] == "phased" else [rec]
        count = sum(len(p["morning"]) + len(p["night"]) for p in phases)
        self.assertGreater(count, 0)
        return count

    def test_phased_page_renders_only_the_engine_steps(self):
        rec, html = self._page(PHASED)
        self.assertEqual(rec["mode"], "phased")
        self.assertEqual(html.count('class="step-row"'), self._engine_steps(rec))
        self.assertIn("Follow the phases in order", html)
        self.assertEqual(html.count('data-testid="steps-pointer"'), 0)
        # The guide's safety text now sits on the engine phase cards.
        self.assertIn('data-testid="sequencing-note"', html)
        self.assertEqual(html.count("What to expect:"), 3)  # phases 1 and 2, plus the goals card

    def test_standard_page_renders_only_the_engine_steps(self):
        rec, html = self._page(STANDARD)
        self.assertEqual(rec["mode"], "standard")
        self.assertEqual(html.count('class="step-row"'), self._engine_steps(rec))
        self.assertEqual(html.count('data-testid="steps-pointer"'), 2)
        self.assertNotIn("Follow the phases in order", html)

    def test_goals_card_still_shown(self):
        _, html = self._page(PHASED)
        self.assertIn("Phase 3 ingredients for this goal", html)
