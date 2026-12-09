"""
Sprint 2, item 1 (copy fix): the phased routine's first note gives the reason
the plan is phased. A barrier-state plan (E-6) talks about the barrier and
sensitivity; only a concern-pair plan says the concerns conflict.
"""

from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

CALM = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no", reaction="fine",
            experience="basic", age_group="adult_20_27")


class PhasedCopyTest(SeededTestCase):
    def _notes(self, **fields):
        result = _run_full_analysis(qd(**dict(CALM, **fields)))
        self.assertEqual(result["recommendation"]["mode"], "phased", result.get("phased_reason"))
        return result["phased_reason"], " ".join(result["recommendation"]["notes"])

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
