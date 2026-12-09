"""
Follow-up 1: the pregnancy filter must not fail open. A deactivated or edited
Ingredient row (retinol is_active=False, or pregnancy_safe flipped to True)
must not let a pregnancy-unsafe ingredient back in for pregnancy=yes. A code
floor (PREGNANCY_UNSAFE_FLOOR) is unioned with the DB set.
"""

from skin.db_access import clear_all_caches
from skin.logic import make_recommendation_pregnancy_safe, run_skin_engine
from skin.models import Ingredient

from .helpers import SeededTestCase, qd
from .test_pregnancy import PHASED, STANDARD

# Balanced skin, aging only: no BHA toner, so the night routine uses retinol.
RETINOL = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no", reaction="fine",
               age_group="adult_35_plus", experience="advanced", sun_exposure="medium_sun", concerns=["aging"])
FLOOR = {"retinol", "salicylic_acid", "alpha_arbutin", "tranexamic_acid"}


def _night_text(rec):
    phases = rec["phases"] if rec["mode"] == "phased" else [rec]
    steps = [s for p in phases for s in p["morning"] + p["night"]]
    return " ".join(s["instruction"] for s in steps).lower(), {s.get("ingredient") for s in steps}


class PregnancyFloorTest(SeededTestCase):
    def _check(self, data):
        rec = run_skin_engine(qd(**dict(data, pregnancy="yes")))["recommendation"]
        text, keys = _night_text(rec)
        self.assertFalse(FLOOR & keys, keys)
        self.assertFalse(FLOOR & set(rec["ingredient_keys"]), rec["ingredient_keys"])
        for word in ("retinol", "retinoid", "salicylic", "arbutin", "tranexamic"):
            self.assertNotIn(word, text)

    def _break(self, **fields):
        Ingredient.objects.filter(key__in=FLOOR).update(**fields)
        clear_all_caches()

    def test_deactivated_rows_do_not_fail_open(self):
        self._break(is_active=False)
        for data in (STANDARD, PHASED, RETINOL):
            self._check(data)

    def test_rows_edited_to_safe_do_not_fail_open(self):
        self._break(pregnancy_safe=True)
        for data in (STANDARD, PHASED, RETINOL):
            self._check(data)

    def test_inactive_alternatives_drop_the_step_instead_of_leaving_it_unsafe(self):
        Ingredient.objects.filter(key__in=("azelaic_acid", "peptides", "niacinamide")).update(is_active=False)
        clear_all_caches()
        for data in (STANDARD, PHASED, RETINOL):
            self._check(data)

    def test_note_names_an_inactive_floor_row_readably(self):
        self._break(is_active=False)
        # E-15: the engine shows the one-line awareness text; the removed-ingredient
        # note is still available from make_recommendation_pregnancy_safe.
        rec = make_recommendation_pregnancy_safe(run_skin_engine(qd(**RETINOL))["recommendation"])
        notes = " ".join(rec["notes"])
        self.assertIn("Retinol", notes)
        self.assertNotIn("salicylic_acid", notes)
        self.assertNotIn("retinol,", notes)

    def test_control_inputs_do_use_the_floor_ingredients(self):
        # Without pregnancy=yes the same inputs reach retinol and the salicylic toner.
        self.assertIn("retinol", run_skin_engine(qd(**RETINOL))["recommendation"]["ingredient_keys"])
        self.assertIn("salicylic_acid", run_skin_engine(qd(**STANDARD))["recommendation"]["ingredient_keys"])


class PregnancyFloorGoalsTest(SeededTestCase):
    def test_goal_roadmap_drops_retinol_even_when_its_row_is_inactive(self):
        from skin.goals import build_goal_roadmap

        Ingredient.objects.filter(key__in=FLOOR).update(is_active=False)
        clear_all_caches()
        normal = build_goal_roadmap(["anti_aging"], ["aging"], False)
        self.assertTrue(any("retinol" in i.lower() for g in normal for i in g["phase3_ingredients"]), normal)
        for goal in build_goal_roadmap(["anti_aging", "even_tone", "pore_minimizing"], ["aging"], False, pregnant=True):
            for ingredient in goal["phase3_ingredients"]:
                self.assertNotRegex(ingredient.lower(), r"retinol|salicylic|arbutin|tranexamic")
            self.assertNotIn("retinol is", goal["roadmap_text"].split(" During pregnancy")[0].lower())
