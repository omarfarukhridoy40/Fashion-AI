"""
E-3 (D-3, decided 9 Dec 2026): optional pregnancy/breastfeeding question.
"yes" removes every pregnancy_safe=False ingredient (including the salicylic acid
cleanser) in both modes, goals and the next-goal text, using the next safe
alternative. "no" and "prefer not to say" don't filter. Caution text shows for
everyone.
"""

import re

from django.test import Client
from django.urls import reverse

from skin.db_access import get_ingredient_db
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd, with_consent

# Oily, sunny, advanced, 35+: the standard routine reaches for the salicylic
# cleanser, BHA toner, tranexamic acid and (via the aging route) retinol.
STANDARD = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", reaction="fine",
                age_group="adult_35_plus", experience="advanced", sleep="7-8", sun_exposure="high_sun",
                concerns=["acne", "pigmentation", "aging"], skin_goals=["anti_aging", "even_tone", "pore_minimizing"])
PHASED = dict(STANDARD, concerns=["acne", "pigmentation"], reaction="burning")  # Sensitized -> phased
UNSAFE_WORDS = ("salicylic", "retinol", "arbutin", "tranexamic", "bha", "retinoid")


class PregnancyFilterTest(SeededTestCase):
    def setUp(self):
        db = get_ingredient_db()
        self.unsafe = {key for key, row in db.items() if not row["pregnancy_safe"]}
        self.assertEqual(self.unsafe, {"salicylic_acid", "alpha_arbutin", "tranexamic_acid", "retinol"})

    def _steps(self, rec):
        if rec["mode"] == "phased":
            return [s for p in rec["phases"] for s in p["morning"] + p["night"]]
        return rec["morning"] + rec["night"]

    def _assert_safe(self, result):
        rec = result["recommendation"]
        self.assertFalse(self.unsafe & set(rec["ingredient_keys"]), rec["ingredient_keys"])
        for step in self._steps(rec):
            self.assertNotIn(step.get("ingredient"), self.unsafe)
            self.assertFalse([w for w in UNSAFE_WORDS if w in step["instruction"].lower()], step["instruction"])
        if rec["mode"] == "phased":
            for phase in rec["phases"]:
                self.assertFalse(self.unsafe & set(phase["hero_keys"]))
        else:
            labels = " ".join(i["label"] for i in rec["ingredients_used"]).lower()
            self.assertFalse([w for w in UNSAFE_WORDS if w in labels], labels)
        self.assertFalse([w for w in UNSAFE_WORDS if re.search(rf"\b{w}\b", result["next_goal"].lower())], result["next_goal"])
        for goal in result["goal_roadmap"]:
            text = " ".join(goal["phase3_ingredients"]).lower()
            self.assertFalse([w for w in UNSAFE_WORDS if w in text], goal)
            body = goal["roadmap_text"].split(" During pregnancy")[0].lower()
            self.assertFalse([w for w in UNSAFE_WORDS if re.search(rf"\b{w}\b", body)], goal["roadmap_text"])
        for cause in result["dullness_causes"]:
            self.assertFalse(self.unsafe & set(cause["ingredients"]))

    def test_standard_mode_yes_is_pregnancy_safe(self):
        baseline = _run_full_analysis(qd(**STANDARD))
        self.assertTrue(self.unsafe & set(baseline["recommendation"]["ingredient_keys"]), "fixture must start unsafe")
        result = _run_full_analysis(qd(**STANDARD, pregnancy="yes"))
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self._assert_safe(result)
        self.assertTrue({"azelaic_acid", "peptides"} & set(result["recommendation"]["ingredient_keys"]))

    def test_phased_mode_yes_is_pregnancy_safe(self):
        result = _run_full_analysis(qd(**PHASED, pregnancy="yes"))
        self.assertEqual(result["recommendation"]["mode"], "phased")
        self._assert_safe(result)

    def test_yes_shows_the_awareness_line(self):
        # E-15 (decision 6): one awareness line replaces the "this plan leaves out ..." note.
        result = _run_full_analysis(qd(**STANDARD, pregnancy="yes"))
        self.assertIn("generally considered safe in pregnancy", result["pregnancy_awareness"])

    def test_no_and_prefer_not_do_not_filter(self):
        baseline = _run_full_analysis(qd(**STANDARD))["recommendation"]["ingredient_keys"]
        for answer in ("no", "prefer_not"):
            with self.subTest(answer=answer):
                keys = _run_full_analysis(qd(**STANDARD, pregnancy=answer))["recommendation"]["ingredient_keys"]
                self.assertEqual(keys, baseline)

    def test_invalid_answer_is_ignored(self):
        result = _run_full_analysis(qd(**STANDARD, pregnancy="maybe"))
        self.assertEqual(result["pregnancy"], "")


class CautionTextTest(SeededTestCase):
    def test_caution_shows_for_everyone(self):
        rec = _run_full_analysis(qd(**STANDARD, pregnancy="no"))["recommendation"]
        self.assertTrue(all("caution" in ing for ing in rec["ingredients_used"]))
        response = Client().post(reverse("confirm_result"), with_consent(dict(STANDARD)))
        self.assertContains(response, 'data-testid="ingredient-caution"')

    def test_form_step_metadata_covers_every_step(self):
        html = Client().get(reverse("skin_form")).content.decode()
        total = int(re.search(r"const TOTAL = (\d+);", html).group(1))
        meta = re.search(r"const stepMeta = \[(.*?)\];", html, re.S).group(1)
        self.assertEqual(meta.count("label:"), total)
        self.assertEqual(len(re.findall(r'class="step[ "][^>]*data-step=', html)), total)

    def test_alternative_never_enters_an_earlier_phase(self):
        from skin.logic import _pregnancy_alternative, pregnancy_unsafe_keys
        db = get_ingredient_db()
        self.assertIsNone(_pregnancy_alternative("alpha_arbutin", db, pregnancy_unsafe_keys(), phase_number=2))
        self.assertEqual(_pregnancy_alternative("alpha_arbutin", db, pregnancy_unsafe_keys(), phase_number=3), "azelaic_acid")

    def test_form_offers_the_question(self):
        response = Client().get(reverse("skin_form"))
        self.assertContains(response, 'name="pregnancy"')
        self.assertContains(response, 'value="prefer_not"')
