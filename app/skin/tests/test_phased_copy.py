"""
Sprint 2, item 1 (copy fix): the phased routine's first note gives the reason
the plan is phased. A barrier-state plan (E-6) talks about barrier repair;
only a concern-pair plan says the concerns conflict.
"""

from skin.logic import PHASED_NEUTRAL_NOTE, PHASED_REASON_NOTES, _build_phased_routine
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

CALM = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no", reaction="fine",
            experience="basic", age_group="adult_20_27")


class PhasedCopyTest(SeededTestCase):
    def _notes(self, **fields):
        result = _run_full_analysis(qd(**dict(CALM, **fields)))
        self.assertEqual(result["recommendation"]["mode"], "phased", result.get("phased_reason"))
        notes = result["recommendation"]["notes"]
        self.assertEqual(notes[0], PHASED_REASON_NOTES[result["phased_reason"]])
        return result["phased_reason"], " ".join(notes)

    def test_barrier_state_plan_does_not_say_conflicting_concerns(self):
        reason, notes = self._notes(reaction="burning", concerns=["dryness"])
        self.assertEqual(reason, "barrier_state")
        self.assertNotIn("conflicting concerns", notes)
        self.assertIn("barrier", notes.lower())

    def test_compromised_barrier_plan_does_not_say_conflicting_concerns(self):
        reason, notes = self._notes(flaky="yes_often", reaction="slight", concerns=["dullness"])
        self.assertEqual(reason, "barrier_state")
        self.assertNotIn("conflicting concerns", notes)

    def test_concern_conflict_plan_says_the_concerns_conflict(self):
        reason, notes = self._notes(reaction="redness", concerns=["acne", "sensitivity"])
        self.assertEqual(reason, "concern_conflict")
        self.assertIn("conflicting concerns", notes)

    def test_no_reason_gives_a_neutral_first_note(self):
        notes = _build_phased_routine(["sensitivity"], True, False)["notes"]
        self.assertEqual(notes[0], PHASED_NEUTRAL_NOTE)
        self.assertNotIn("conflicting concerns", " ".join(notes))
