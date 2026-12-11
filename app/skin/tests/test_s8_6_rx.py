"""S8-6 (owner decision 6): the app and its engine never suggest a prescription-only medicine. Checked over every
engine-corpus case (every routine step, phases included) and every ingredient the engine can recommend."""

import json
import re

from django.core.management import call_command
from django.test import TestCase

from skin.logic import run_skin_engine
from skin.models import FaceMask, FaceMaskIngredient, FaceMaskStep, Ingredient, Product, SkinGoal, SkinGoalIngredient
from skin.rx_only import rx_terms_in
from skin.tests.test_engine_corpus import CORPUS_PATH, build_query_dict


# English and Bangla warning words (avoid, never, unregulated, harmful).
WARNING = re.compile(r"\b(avoid|never|don't|do not|unregulated|instead of)\b|এড়িয়ে|কখনো|অনিয়ন্ত্রিত|ক্ষতিকর|পারদ", re.IGNORECASE)


def _steps(recommendation):
    if not isinstance(recommendation, dict):
        return []
    parts = [recommendation] + list(recommendation.get("phases") or [])
    return [step for part in parts for key in ("morning", "night") for step in (part.get(key) or []) if isinstance(step, dict)]


class EngineNeverSuggestsPrescriptionMedicineTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def test_no_ingredient_the_engine_can_recommend_is_prescription_only(self):
        for ingredient in Ingredient.objects.all():
            text = " ".join(str(getattr(ingredient, field, "") or "") for field in ("key", "name"))
            self.assertEqual(rx_terms_in(text.replace("_", " ")), [], ingredient.key)

    def test_s8_6_review_no_product_mask_or_goal_names_one(self):
        # Healthcare review M6: steroid and hydroquinone "fairness creams" are common, so the catalogue is checked too.
        for model in (Product, FaceMask, FaceMaskIngredient, FaceMaskStep, SkinGoal, SkinGoalIngredient):
            for row in model.objects.all():
                text = " ".join(str(value) for field in row._meta.concrete_fields
                                if field.get_internal_type() in ("CharField", "TextField")
                                for value in [getattr(row, field.attname)] if value)
                # A warning sentence ("Avoid any cream ... high-dose hydroquinone") names a medicine without suggesting it.
                suggesting = [part for part in re.split(r"(?<=[.!?।])\s*", text) if not WARNING.search(part)]
                self.assertEqual(rx_terms_in(" ".join(suggesting).replace("_", " ")), [], f"{model.__name__} {row.pk}")

    def test_no_routine_step_names_one_across_the_whole_corpus(self):
        with open(CORPUS_PATH, encoding="utf-8") as handle:
            corpus = json.load(handle)
        cases = corpus["cases"] if isinstance(corpus, dict) else corpus
        checked = 0
        for case in cases:
            try:
                result = run_skin_engine(build_query_dict(case.get("input") or {}))
            except Exception:          # noqa: BLE001 - crash cases are the corpus test's business, not this one's
                continue
            if not isinstance(result, dict):
                continue
            for step in _steps(result.get("recommendation")):
                text = " ".join(str(step.get(k) or "") for k in ("type", "instruction", "ingredient")).replace("_", " ")
                self.assertEqual(rx_terms_in(text), [], f"{case.get('id')}: {text}")
                checked += 1
        self.assertGreater(checked, 500)
