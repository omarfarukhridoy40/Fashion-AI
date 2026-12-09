"""
E-4: the engine exposes ingredient KEYS, and product matching uses them.

Before E-4, views reverse-mapped display labels to keys. Phased mode's
"Centella Asiatica" / "Panthenol" didn't match their labels, and SPF was never a
key, so those ingredients never got product cards.
"""

import json
from pathlib import Path

from skin.db_access import get_ingredient_db
from skin.logic import run_skin_engine
from skin.models import Product
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd
from .test_engine_corpus import build_query_dict

PHASED_INPUT = dict(
    after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no",
    reaction="burning", experience="none", age_group="adult_20_27", sleep="7-8",
    concerns=["acne", "sensitivity"],
)
STANDARD_INPUT = dict(
    after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no",
    reaction="fine", experience="basic", age_group="adult_20_27", sleep="7-8",
    concerns=["acne"],
)

DRY_INPUT = dict(
    after_wash="tight", after_hours="dry", pores="not_visible", flaky="yes",
    reaction="fine", experience="basic", age_group="adult_20_27", sleep="7-8",
    concerns=["dryness"],
)


class ProductMatchingByKeyTest(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for key in ["centella", "panthenol", "spf", "niacinamide", "azelaic_acid", "salicylic_acid"]:
            Product.objects.create(
                ingredient_key=key, name=f"Test {key}", note="", buy_link="https://example.com/p",
                compatible_skin_types="", sensitivity_safe=True, budget_tier="low",
            )

    def _matched_keys(self, fields):
        result = _run_full_analysis(qd(**fields))
        return result, [group["ingredient_key"] for group in result["product_matches"]]

    def test_phased_routine_exposes_keys_per_phase(self):
        result = _run_full_analysis(qd(**PHASED_INPUT))
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "phased")
        for phase in rec["phases"]:
            self.assertIn("ingredient_keys", phase)
            self.assertIn("spf", phase["morning_keys"])
        self.assertIn("centella", rec["phases"][0]["night_keys"])
        self.assertIn("panthenol", rec["phases"][0]["night_keys"])
        self.assertIn("azelaic_acid", rec["phases"][2]["night_keys"])

    def test_phased_mode_gets_centella_and_panthenol_products(self):
        _, keys = self._matched_keys(PHASED_INPUT)
        self.assertIn("centella", keys)
        self.assertIn("panthenol", keys)
        self.assertIn("spf", keys)

    def test_standard_routine_gets_spf_products(self):
        result, keys = self._matched_keys(STANDARD_INPUT)
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self.assertIn("spf", result["recommendation"]["ingredient_keys"])
        self.assertIn("spf", keys)

    def test_products_follow_routine_order(self):
        result, keys = self._matched_keys(STANDARD_INPUT)
        routine_keys = result["recommendation"]["ingredient_keys"]
        self.assertEqual(keys, [k for k in routine_keys if k in keys])
        self.assertEqual(len(routine_keys), len(set(routine_keys)))

    def test_key_without_a_product_gets_no_card(self):
        # Dry/dehydrated routine names ceramides/glycerin; no Product rows exist
        # for them here, so no product group may appear for those keys.
        result, keys = self._matched_keys(DRY_INPUT)
        self.assertIn("ceramides", result["recommendation"]["ingredient_keys"])
        self.assertNotIn("ceramides", keys)
        self.assertTrue(set(keys) <= set(Product.objects.values_list("ingredient_key", flat=True)))

    def test_unsafe_product_is_not_shown_to_sensitized_user(self):
        Product.objects.filter(ingredient_key="centella").update(sensitivity_safe=False)
        _, keys = self._matched_keys(PHASED_INPUT)
        self.assertNotIn("centella", keys)


class EmittedKeysExistTest(SeededTestCase):
    """Every key any corpus routine emits must be a real Ingredient key (catches typos)."""

    def test_all_corpus_keys_are_ingredient_keys(self):
        known = set(get_ingredient_db())
        corpus = json.loads((Path(__file__).parent / "fixtures" / "engine_corpus.json").read_text(encoding="utf-8"))
        checked = 0
        for case in corpus:
            rec = (run_skin_engine(build_query_dict(case["input"])) or {}).get("recommendation") or {}
            routines = rec.get("phases", []) if rec.get("mode") == "phased" else [rec]
            for routine in routines:
                unknown = set(routine.get("ingredient_keys", [])) - known
                self.assertFalse(unknown, f"{case['id']}: unknown keys {unknown}")
                checked += bool(routine.get("ingredient_keys"))
        self.assertGreater(checked, 100)
