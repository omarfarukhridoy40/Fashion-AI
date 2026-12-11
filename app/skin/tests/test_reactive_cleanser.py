"""
E-16 (Sprint 3 decision 3): no salicylic acid cleanser on reactive skin.

When the reaction answer is "Often, with redness" (redness) or "Very easily;
many products burn" (burning), the oily-skin salicylic acid gel cleanser becomes
a gentle non-active cleanser. "Sometimes, mildly" (slight) keeps it. Exfoliating
acids are a known irritant for reactive skin; a doctor can add it back (DR-6).
"""

from skin.logic import REACTIVE_CLEANSER, REACTIVE_CLEANSER_NOTE, _build_standard_routine, run_skin_engine

from .helpers import SeededTestCase, qd

# Corpus F-117: oily, comedones, reaction redness, and no sensitivity in the top
# three, so the standard routine used to start with the salicylic acid cleanser.
OILY_REACTIVE = dict(
    after_wash="normal", after_hours="very_oily", pores="not_visible", flaky="sometimes",
    concerns=["comedones"], age_group="adult_35_plus", experience="advanced",
    sleep="5-6", sun_exposure="medium_sun",
)


def _run(**overrides):
    fields = dict(OILY_REACTIVE)
    fields.update(overrides)
    return run_skin_engine(qd(**fields))


class ReactiveSkinCleanserTest(SeededTestCase):
    def _cleanser(self, result):
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "standard")
        cleanser = rec["morning"][0]
        self.assertEqual(cleanser["type"], "Cleanser")
        return rec, cleanser

    def test_redness_gets_gentle_cleanser(self):
        result = _run(reaction="redness")
        self.assertEqual(result["skin_type"], "Oily")
        self.assertNotIn("sensitivity", result["top_concerns"])
        rec, cleanser = self._cleanser(result)
        self.assertEqual(cleanser["instruction"], REACTIVE_CLEANSER)
        self.assertIsNone(cleanser.get("ingredient"))
        self.assertNotIn("salicylic_acid", rec["morning_keys"])
        self.assertIn(REACTIVE_CLEANSER_NOTE, rec["notes"])

    def test_burning_never_gets_salicylic_anywhere(self):
        # With "burning" this profile goes phased (barrier repair): no step in any
        # phase may carry salicylic acid.
        rec = _run(reaction="burning")["recommendation"]
        steps = rec.get("morning", []) + rec.get("night", [])
        for phase in rec.get("phases", []):
            steps += phase["morning"] + phase["night"]
        self.assertTrue(steps)
        for step in steps:
            self.assertNotEqual(step.get("ingredient"), "salicylic_acid", step)
            self.assertNotIn("salicylic", step["instruction"].lower(), step)

    def test_burning_gate_in_standard_builder(self):
        # The standard builder itself swaps the cleanser for "burning" too, so a
        # future scoring change cannot bring the acid cleanser back.
        rec = _build_standard_routine(
            qd(**dict(OILY_REACTIVE, reaction="burning")), "Oily", [], ["comedones", "aging", "pigmentation"],
            False, False, False, False, [], "adult_35_plus",
        )
        self.assertEqual(rec["morning"][0]["instruction"], REACTIVE_CLEANSER)
        self.assertNotIn("salicylic_acid", rec["morning_keys"])
        self.assertIn(REACTIVE_CLEANSER_NOTE, rec["notes"])

    def test_slight_keeps_salicylic_cleanser(self):
        rec, cleanser = self._cleanser(_run(reaction="slight"))
        # S8-11 C4 (owner decision 13, RS-2 #1): salicylic acid is night-only; the morning cleanser has no active.
        self.assertIsNone(cleanser.get("ingredient"))
        self.assertIn("salicylic_acid", rec["night_keys"])
        self.assertNotIn(REACTIVE_CLEANSER_NOTE, rec["notes"])

    def test_fine_keeps_salicylic_cleanser(self):
        rec, cleanser = self._cleanser(_run(reaction="fine"))
        self.assertIsNone(cleanser.get("ingredient"))      # S8-11 C4: night-only
        self.assertIn("salicylic_acid", rec["night_keys"])

    def test_redness_and_pregnancy_has_no_salicylic_anywhere(self):
        rec, cleanser = self._cleanser(_run(reaction="redness", pregnancy="yes"))
        self.assertIsNone(cleanser.get("ingredient"))
        self.assertNotIn("salicylic_acid", rec["ingredient_keys"])

    def test_camera_redness_with_fine_answer_keeps_answer_based_cleanser(self):
        # The gate follows the user's own reaction answer; photo redness alone
        # works through the sensitivity score (cautious), not this gate.
        result = _run(reaction="fine", camera_redness="marked")
        cleanser = (result["recommendation"].get("morning") or result["recommendation"]["phases"][0]["morning"])[0]
        if "sensitivity" in result["top_concerns"]:
            self.assertIsNone(cleanser.get("ingredient"))
        self.assertNotIn(REACTIVE_CLEANSER_NOTE, result["recommendation"].get("notes", []))

    def test_next_goal_has_no_acid_for_reactive_skin(self):
        result = _run(reaction="redness")
        self.assertTrue(result["reactive_filter"])
        self.assertNotRegex(result["next_goal"].lower(), r"bha|salicylic|lactic|glycolic")

    def test_goal_roadmap_drops_acids_for_reactive_skin(self):
        from skin.goals import build_goal_roadmap
        from skin.logic import REACTIVE_ACID_PATTERN
        plain = build_goal_roadmap(["pore_minimizing"], ["comedones"], phased=False)
        reactive = build_goal_roadmap(["pore_minimizing"], ["comedones"], phased=False, reactive=True)
        self.assertTrue(REACTIVE_ACID_PATTERN.search(plain[0]["roadmap_text"] + " ".join(plain[0]["phase3_ingredients"])))
        self.assertFalse(REACTIVE_ACID_PATTERN.search(reactive[0]["roadmap_text"]))
        self.assertFalse(any(REACTIVE_ACID_PATTERN.search(i) for i in reactive[0]["phase3_ingredients"]))
