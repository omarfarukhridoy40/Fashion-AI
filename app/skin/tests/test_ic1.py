"""
IC-1: the checker's ingredient knowledge (docs/design/ingredient-checker.md §1.1). ~800 INCI ingredients in the
existing Ingredient table, with aliases (English, Bangla, Banglish, CI numbers) and flags that each carry a source.
The engine still reads only its routine rows.
"""

from django.core.management import call_command
from django.test import SimpleTestCase

from skin.db_access import clear_all_caches, get_ingredient_db
from skin.ingredient_data import FLAG_SOURCES, ROUTINE_KEYS, all_rows
from skin.ingredient_data.functions import FUNCTIONS
from skin.ingredients.parse import norm
from skin.models import INGREDIENT_FLAGS, Ingredient, IngredientAlias, IngredientFlag

from . import tr1_names as trends
from .helpers import SeededTestCase

CONCERNS = {"acne", "pigmentation", "dullness", "dryness", "excess_oil", "sensitivity", "aging", "comedones", "dark_circles"}


class KnowledgeDataTest(SimpleTestCase):
    def test_ic1_about_800_ingredients(self):
        self.assertGreaterEqual(len(all_rows()), 750)

    def test_ic1_every_row_is_well_formed(self):
        flags = {f for f, _ in INGREDIENT_FLAGS}
        for row in all_rows():
            with self.subTest(row["key"]):
                self.assertRegex(row["key"], r"^[a-z][a-z0-9_]{0,59}$")
                self.assertTrue(row["inci_name"])
                self.assertTrue(row["functions"], "no function")
                self.assertLessEqual(set(row["functions"]), set(FUNCTIONS))
                self.assertLessEqual(set(row["flags"]), flags)
                self.assertLessEqual(set(row["targets"]), CONCERNS)
                if row["what_it_does"]:
                    self.assertNotRegex(row["what_it_does"].lower(), r"\b(safe|toxic|cures?|treats?|chemical-free)\b")

    def test_ic1_no_comedogenic_ratings(self):
        self.assertNotIn("may_clog_pores", {f for f, _ in INGREDIENT_FLAGS})
        for row in all_rows():
            self.assertNotIn("comedogenic", " ".join(row["flags"]))

    def test_ic1_every_flag_kind_has_a_source(self):
        for flag, _ in INGREDIENT_FLAGS:
            if flag != "eu_strength_limit":
                self.assertIn(flag, FLAG_SOURCES)
                self.assertTrue(FLAG_SOURCES[flag][1].startswith("https://"))

    def test_ic1_one_name_one_ingredient(self):
        owner = {}
        clashes = []
        for row in all_rows():
            for name in [row["inci_name"], *row["synonyms"]]:
                key = norm(name)
                if key in owner and owner[key] != row["key"]:
                    clashes.append((name, owner[key], row["key"]))
                owner.setdefault(key, row["key"])
        self.assertEqual(clashes, [])

    def test_ic1_every_function_explained_in_both_languages(self):
        for key, (english, bangla) in FUNCTIONS.items():
            self.assertTrue(english and bangla, key)

    def test_ic1_the_pregnancy_floor_families_are_flagged(self):
        flagged = {row["key"] for row in all_rows() if "pregnancy_avoid" in row["flags"]}
        self.assertLessEqual({"retinol", "salicylic_acid", "alpha_arbutin", "tranexamic_acid"}, flagged)


class KnowledgeLoadedTest(SeededTestCase):
    def test_ic1_the_engine_still_reads_only_routine_rows(self):
        clear_all_caches()
        db = get_ingredient_db()
        self.assertLessEqual(set(db), ROUTINE_KEYS)
        self.assertNotIn("aqua", db)
        self.assertGreater(Ingredient.objects.filter(is_routine=False).count(), 700)

    def test_ic1_routine_rows_keep_their_fields_and_gain_names(self):
        retinol = Ingredient.objects.get(key="retinol")
        self.assertTrue(retinol.is_routine)
        self.assertEqual(retinol.product_type, "serum/cream")
        self.assertEqual(retinol.family_key, "retinol")
        self.assertTrue(IngredientAlias.objects.filter(ingredient=retinol, norm="retinyl palmitate").exists())

    def test_ic1_flags_carry_source_and_date(self):
        flag = IngredientFlag.objects.filter(flag="eu_fragrance_allergen").select_related("ingredient").first()
        self.assertIsNotNone(flag)
        self.assertIn("2023/1545", flag.source_name)
        self.assertIsNotNone(flag.checked_on)

    def test_ic1_known_trend_names_are_all_recognised(self):
        names = set(IngredientAlias.objects.values_list("norm", flat=True))
        old = (set(trends.INCI_KEYS) | set(trends.FRAGRANCE_NAMES) | set(trends.EXFOLIANT_NAMES) | set(trends.BASE_NAMES)
               | set(trends.DRYING_ALCOHOLS))
        # Prescription retinoids are recognised by the family rule and the restricted list (IC-2), not as aliases.
        old -= {"tretinoin", "adapalene", "tazarotene"}
        # Healthcare review 8: "BHA" on a label is as often butylated hydroxyanisole, so it is no longer an exact name.
        old -= {"bha"}
        self.assertEqual(sorted(n for n in old if norm(n) not in names), [])

    def test_ic1_bangla_and_ci_names(self):
        self.assertTrue(IngredientAlias.objects.filter(lang="bn").exists())
        self.assertTrue(IngredientAlias.objects.filter(norm="ci 77891").exists())

    def test_ic1_a_second_load_keeps_an_admin_edit(self):
        Ingredient.objects.filter(key="aqua").update(what_it_does="Edited by the admin.")
        call_command("load_initial_data", verbosity=0)
        self.assertEqual(Ingredient.objects.get(key="aqua").what_it_does, "Edited by the admin.")
