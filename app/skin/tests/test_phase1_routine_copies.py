"""
E-10: build_phase1_routine must not share step dicts between morning and night.

The cleanser and hydration serum dicts were appended to both lists, and each
list is renumbered in place, so editing one routine silently changed the other.
"""

import copy

from django.test import SimpleTestCase

from skin.routine import build_phase1_routine
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

SENSITIZED = [{"state": "Sensitized"}]


class Phase1RoutineCopiesTest(SimpleTestCase):
    def test_no_step_dict_is_shared(self):
        for skin_type, states, dehydrated in [
            ("Oily", SENSITIZED, True), ("Dry", [], False), ("Combination", [], True), ("Normal", SENSITIZED, False),
            ("Dry", SENSITIZED, True),
        ]:
            with self.subTest(skin_type=skin_type, dehydrated=dehydrated):
                morning, night = build_phase1_routine(skin_type, states, dehydrated)
                shared = {id(step) for step in morning} & {id(step) for step in night}
                self.assertFalse(shared, "morning and night share step dicts")

    def test_editing_night_leaves_morning_alone(self):
        morning, night = build_phase1_routine("Oily", SENSITIZED, True)
        before = copy.deepcopy(morning)
        for step in night:
            step["step"] = 99
            step["instruction"] = "changed"
        self.assertEqual(morning, before)

    def test_steps_numbered_from_one(self):
        morning, night = build_phase1_routine("Oily", SENSITIZED, True)
        self.assertEqual([s["step"] for s in morning], list(range(1, len(morning) + 1)))
        self.assertEqual([s["step"] for s in night], list(range(1, len(night) + 1)))


class ThreePhasePlanCopiesTest(SeededTestCase):
    def test_full_plan_phase1_shares_no_step_dicts(self):
        result = _run_full_analysis(qd(
            after_wash="tight", after_hours="oily_tzone", pores="visible", flaky="no", reaction="burning",
            experience="none", age_group="adult_20_27", sleep="7-8", concerns=["acne", "sensitivity"],
        ))
        phase1 = result["three_phase_plan"]["phase1"]
        shared = {id(step) for step in phase1["morning"]} & {id(step) for step in phase1["night"]}
        self.assertFalse(shared)
