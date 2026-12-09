"""
E-6 (D-1, decided 9 Dec 2026): phased mode triggers on a Sensitized or
Compromised Barrier state. The two sensitivity concern pairs stay as a backup
trigger. The result says why it is phased (`phased_reason`).
"""

from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

CALM = dict(after_wash="normal", after_hours="normal", pores="not_visible", flaky="no", reaction="fine",
            experience="basic", age_group="adult_20_27", sleep="7-8")


class PhasedTriggerTest(SeededTestCase):
    def _run(self, **fields):
        result = _run_full_analysis(qd(**dict(CALM, **fields)))
        self.assertFalse(result.get("error"), result)
        return result

    def test_sensitized_state_alone_triggers_phased(self):
        result = self._run(reaction="burning", concerns=["dryness"])
        self.assertIn("Sensitized", [s["state"] for s in result["skin_states"]])
        self.assertEqual(result["recommendation"]["mode"], "phased")
        self.assertEqual(result["phased_reason"], "barrier_state")

    def test_compromised_barrier_alone_triggers_phased(self):
        result = self._run(flaky="yes_often", reaction="slight", concerns=["dullness"])
        self.assertIn("Compromised Barrier", [s["state"] for s in result["skin_states"]])
        self.assertEqual(result["recommendation"]["mode"], "phased")
        self.assertEqual(result["phased_reason"], "barrier_state")

    def test_concern_pair_is_a_backup_trigger(self):
        result = self._run(reaction="redness", concerns=["acne", "sensitivity"])
        states = [s["state"] for s in result["skin_states"]]
        self.assertNotIn("Sensitized", states)
        self.assertNotIn("Compromised Barrier", states)
        self.assertEqual(result["recommendation"]["mode"], "phased")
        self.assertEqual(result["phased_reason"], "concern_conflict")

    def test_barrier_state_wins_when_both_triggers_hold(self):
        result = self._run(reaction="burning", concerns=["acne", "sensitivity"])
        self.assertTrue(result["conflict_detected"])
        self.assertEqual(result["phased_reason"], "barrier_state")

    def test_mild_dehydration_tendency_is_not_a_trigger(self):
        result = self._run(after_wash="tight", concerns=["dullness"])
        self.assertIn("Mild Dehydration Tendency", [s["state"] for s in result["skin_states"]])
        self.assertIsNone(result["phased_reason"])

    def test_blocked_goal_text_fits_a_barrier_state_user(self):
        result = _run_full_analysis(qd(**dict(CALM, reaction="burning", concerns=["dryness"], skin_goals=["glow"])))
        goal = result["goal_roadmap"][0]
        self.assertTrue(goal["is_blocked"])
        self.assertNotIn("conflicting concerns", goal["blocking_reason"])

    def test_no_state_no_pair_is_standard(self):
        result = self._run(concerns=["dullness"])
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self.assertIsNone(result["phased_reason"])
        self.assertFalse(result["conflict_detected"])
