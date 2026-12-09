"""
E-8: a missing age defaults to "unknown" (not the invalid "adult_25_35"), and an
unknown or invalid age keeps the aging gate closed and adds no age boosts.
"""

from django.test import SimpleTestCase

from skin.logic import calculate_concerns, calculate_skin_type, detect_skin_states, validate_concerns, validate_minimum_data
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd

BASE = dict(
    after_wash="normal", after_hours="normal", pores="visible", flaky="sometimes",
    reaction="fine", experience="basic", sleep="7-8", concerns=["aging", "dullness"],
)


class AgeDefaultTest(SimpleTestCase):
    def test_missing_age_defaults_to_unknown(self):
        ok, _, filled, _ = validate_minimum_data(qd(**BASE))
        self.assertTrue(ok)
        self.assertEqual(filled["age_group"], "unknown")


class AgeGateTest(SeededTestCase):
    def _analyse(self, age_group):
        fields = dict(BASE) if age_group is None else dict(BASE, age_group=age_group)
        result = _run_full_analysis(qd(**fields))
        self.assertFalse(result.get("error"), result)
        return result

    def _scores(self, age_group):
        _, _, data, _ = validate_minimum_data(qd(**dict(BASE, age_group=age_group)))
        skin_type, oil, dry = calculate_skin_type(data)
        states = detect_skin_states(data, oil, dry)
        scores = calculate_concerns(data, skin_type, states, oil, dry, {}, data["age_group"])
        adjusted, _ = validate_concerns(data, scores, skin_type, oil, dry)
        return scores, adjusted

    def test_unknown_or_invalid_age_closes_aging_gate(self):
        for age in ["unknown", "adult_25_35", "garbage"]:
            with self.subTest(age=age):
                _, adjusted = self._scores(age)
                self.assertEqual(adjusted["aging"], 0)

    def test_unknown_age_adds_no_age_boost(self):
        unknown, _ = self._scores("unknown")
        young, _ = self._scores("adult_20_27")
        self.assertEqual(unknown["pigmentation"], young["pigmentation"])
        self.assertEqual(unknown["dullness"], young["dullness"])

    def test_known_older_age_still_opens_gate(self):
        _, adjusted = self._scores("adult_35_plus")
        self.assertGreater(adjusted["aging"], 0)

    def test_missing_age_never_gets_retinol_or_peptides_for_aging(self):
        result = self._analyse(None)
        self.assertNotIn("aging", result["top_concerns"])
        keys = result["recommendation"]["ingredient_keys"]
        self.assertNotIn("retinol", keys)
        self.assertNotIn("peptides", keys)
