"""
E-10: build_phase1_routine must not share step dicts between morning and night.

The cleanser and hydration serum dicts were appended to both lists, and each
list is renumbered in place, so editing one routine silently changed the other.
"""

from django.test import SimpleTestCase

from skin.routine import build_phase1_routine

SENSITIZED = [{"state": "Sensitized"}]


class Phase1RoutineCopiesTest(SimpleTestCase):
    def test_no_step_dict_is_shared(self):
        for skin_type, states, dehydrated in [
            ("Oily", SENSITIZED, True), ("Dry", [], False), ("Combination", [], True), ("Normal", SENSITIZED, False),
        ]:
            with self.subTest(skin_type=skin_type, dehydrated=dehydrated):
                morning, night = build_phase1_routine(skin_type, states, dehydrated)
                shared = {id(step) for step in morning} & {id(step) for step in night}
                self.assertFalse(shared, "morning and night share step dicts")

    def test_editing_night_leaves_morning_alone(self):
        morning, night = build_phase1_routine("Oily", SENSITIZED, True)
        before = [dict(step) for step in morning]
        for step in night:
            step["step"] = 99
            step["instruction"] = "changed"
        self.assertEqual(morning, before)

    def test_steps_numbered_from_one(self):
        morning, night = build_phase1_routine("Oily", SENSITIZED, True)
        self.assertEqual([s["step"] for s in morning], list(range(1, len(morning) + 1)))
        self.assertEqual([s["step"] for s in night], list(range(1, len(night) + 1)))
