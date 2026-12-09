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

    def test_burning_never_gets_salicylic_cleanser(self):
        # With "burning" this profile goes phased (barrier repair), so there is
        # no salicylic acid cleanser either way.
        result = _run(reaction="burning")
        first = result["recommendation"].get("morning") or result["recommendation"]["phases"][0]["morning"]
        self.assertNotIn("Salicylic", first[0]["instruction"])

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
        self.assertEqual(cleanser.get("ingredient"), "salicylic_acid")
        self.assertNotIn(REACTIVE_CLEANSER_NOTE, rec["notes"])

    def test_fine_keeps_salicylic_cleanser(self):
        rec, cleanser = self._cleanser(_run(reaction="fine"))
        self.assertEqual(cleanser.get("ingredient"), "salicylic_acid")

    def test_redness_and_pregnancy_has_no_salicylic_anywhere(self):
        rec, cleanser = self._cleanser(_run(reaction="redness", pregnancy="yes"))
        self.assertIsNone(cleanser.get("ingredient"))
        self.assertNotIn("salicylic_acid", rec["ingredient_keys"])
