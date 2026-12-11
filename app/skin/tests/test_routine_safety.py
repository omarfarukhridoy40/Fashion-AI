"""
E-14: three routine-safety problems in _build_standard_routine (RS-2 #1, #2, §4).

(a) The oily-skin salicylic acid cleanser must carry the `salicylic_acid` key, so
    pregnancy routing (E-3) and product matching can see it.
(b) A salicylic acid toner and retinol must never land on the same night.
(c) The has_barrier_dmg -> azelaic acid branch was unreachable; it is removed, and
    barrier-damage acne gets the barrier-repair route only.
"""

from skin.logic import run_skin_engine

from .helpers import SeededTestCase, all_night_key_lists, qd


OILY_NOT_SENSITIVE = dict(
    after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no",
    reaction="fine", sleep="7-8", sun_exposure="medium_sun",
)


class SalicylicCleanserIsKeyedTest(SeededTestCase):
    def test_oily_cleanser_carries_salicylic_key(self):
        result = run_skin_engine(qd(**OILY_NOT_SENSITIVE, experience="basic", age_group="adult_20_27", concerns=["acne"]))
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "standard")
        # S8-11 C4 (owner decision 13, RS-2 #1): the salicylic acid cleanser is night-only.
        cleanser = rec["night"][0]
        self.assertEqual(cleanser["type"], "Cleanser")
        self.assertIn("Salicylic", cleanser["instruction"])
        self.assertEqual(cleanser.get("ingredient"), "salicylic_acid")
        self.assertIn("salicylic_acid", rec["ingredient_keys"])
        self.assertIn("salicylic_acid", rec["night_keys"])
        self.assertIsNone(rec["morning"][0].get("ingredient"))
        self.assertNotIn("salicylic_acid", rec["morning_keys"])

    def test_gentle_cleanser_has_no_active_key(self):
        # Dehydrated oily skin gets the gentle gel cleanser: no active, no key.
        result = run_skin_engine(qd(
            after_wash="tight", after_hours="very_oily", pores="visible", flaky="no",
            reaction="fine", experience="basic", age_group="adult_20_27", sleep="7-8",
        ))
        self.assertEqual(result["skin_type"], "Oily")
        cleanser = result["recommendation"]["morning"][0]
        self.assertTrue(cleanser["instruction"].startswith("Gentle gel cleanser"), cleanser["instruction"])
        self.assertIsNone(cleanser.get("ingredient"))


class NoBhaAndRetinolSameNightTest(SeededTestCase):
    def _acne_aging_advanced(self, **overrides):
        fields = dict(OILY_NOT_SENSITIVE, experience="advanced", age_group="adult_35_plus", concerns=["acne", "aging"])
        fields.update(overrides)
        return run_skin_engine(qd(**fields))

    def test_toner_and_retinol_never_share_a_night(self):
        result = self._acne_aging_advanced()
        self.assertIn("aging", result["top_concerns"])
        self.assertIn("acne", result["top_concerns"])
        for night in all_night_key_lists(result["recommendation"]):
            self.assertFalse(
                "salicylic_acid" in night and "retinol" in night,
                f"salicylic acid and retinol on the same night: {night}",
            )

    def test_aging_still_gets_collagen_support_when_bha_toner_present(self):
        rec = self._acne_aging_advanced()["recommendation"]
        self.assertIn("peptides", rec["night_keys"])
        self.assertTrue(any("retinol" in note.lower() for note in rec["notes"]))

    def test_bha_toner_night_uses_an_active_free_cleanser(self):
        # Acne, intermediate: salicylic toner (PM). Two salicylic acid products must not share the night,
        # and since S8-11 C4 the morning cleanser has no active either.
        result = run_skin_engine(qd(**OILY_NOT_SENSITIVE, experience="intermediate", age_group="adult_20_27", concerns=["acne"]))
        rec = result["recommendation"]
        self.assertIsNone(rec["morning"][0].get("ingredient"))
        self.assertTrue(any(s.get("ingredient") == "salicylic_acid" for s in rec["night"][1:]))
        self.assertIsNone(rec["night"][0].get("ingredient"))

    def test_cleanser_active_not_listed_as_toner_ingredient(self):
        rec = run_skin_engine(qd(**OILY_NOT_SENSITIVE, experience="basic", age_group="adult_20_27", concerns=["acne"]))["recommendation"]
        self.assertIn("salicylic_acid", rec["ingredient_keys"])
        self.assertNotIn("Salicylic Acid 1-2%", [i["label"] for i in rec["ingredients_used"]])

    def test_retinol_night_uses_an_active_free_cleanser(self):
        # Aging only (no acne/comedones): retinol is chosen, so the salicylic
        # cleanser must not be used on the retinol night.
        result = self._acne_aging_advanced(concerns=["aging"], pores="not_visible")
        rec = result["recommendation"]
        self.assertIn("retinol", rec["night_keys"])
        self.assertNotIn("salicylic_acid", rec["night_keys"])
        self.assertIsNone(rec["night"][0].get("ingredient"))


class BarrierDamageAcneRouteTest(SeededTestCase):
    def test_barrier_damage_acne_gets_barrier_repair_not_azelaic(self):
        # Low oil, high dry, acne selected -> barrier_damage_acne scores.
        result = run_skin_engine(qd(
            after_wash="tight", after_hours="dry", pores="visible", flaky="sometimes",
            reaction="fine", experience="basic", age_group="adult_20_27", sleep="7-8",
            concerns=["acne"],
        ))
        self.assertIn("barrier_damage_acne", result["top_concerns"])
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "standard")
        self.assertIn("centella", rec["ingredient_keys"])
        self.assertIn("panthenol", rec["ingredient_keys"])
        self.assertNotIn("azelaic_acid", rec["ingredient_keys"])
