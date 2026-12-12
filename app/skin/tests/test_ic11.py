"""
IC-11 (owner decision N-16): both sides for the common actives. Data (skin/ingredient_data/both_sides.py), the seed and
migration 0048, the checker's per-ingredient output (paste result, product page, ingredient page), Bangla, N-15 words.
"""

from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation

from skin.ingredient_data.both_sides import BOTH_SIDES, PROPOSED, RINSE_OFF_VARIANTS
from skin.ingredients import service
from skin.models import Ingredient

from .helpers import SeededTestCase
from .test_ic7 import make_product
from .test_ic8c import problems

TEXT_FIELDS = ("may_do", "to_know", "pregnancy")


class DataTest(SimpleTestCase):
    def test_every_entry_has_both_sides_and_a_checked_source(self):
        self.assertGreaterEqual(len(BOTH_SIDES), 25)
        for key, entry in {**BOTH_SIDES, **RINSE_OFF_VARIANTS}.items():
            self.assertTrue(entry["may_do"] and entry["to_know"], key)
            self.assertTrue(entry["may_do_bn"] and entry["to_know_bn"], key)
            self.assertEqual(bool(entry["pregnancy"]), bool(entry["pregnancy_bn"]), key)
            self.assertTrue(entry["sources"], key)
            for source in entry["sources"]:
                self.assertTrue(source["url"].startswith("https://") and source["name"] and source["checked"] == "2026-12-12", key)

    def test_the_texts_use_calm_words(self):          # N-15 and N-5, the test_ic8c scan
        for key, entry in {**BOTH_SIDES, **RINSE_OFF_VARIANTS, **PROPOSED}.items():
            for field in TEXT_FIELDS:
                self.assertEqual(problems(entry[field]), [], (key, field))
                self.assertLessEqual(len(entry[field]), 300, (key, field))

    def test_proposed_keys_are_not_seeded(self):
        # Expectation changed in Sprint 12 (IC-13, owner decision N-19c): the six proposed keys are now seeded (test_ic13).
        self.assertEqual(sorted(PROPOSED), [])
        self.assertFalse(set(PROPOSED) & set(BOTH_SIDES))


class SeedTest(SeededTestCase):
    def test_the_seed_fills_the_existing_rows(self):
        rows = {i.key: i for i in Ingredient.objects.filter(key__in=BOTH_SIDES)}
        self.assertEqual(set(rows), set(BOTH_SIDES))
        niacinamide = rows["niacinamide"]
        self.assertEqual(niacinamide.may_do, BOTH_SIDES["niacinamide"]["may_do"])
        self.assertEqual(niacinamide.to_know_bn, BOTH_SIDES["niacinamide"]["to_know_bn"])
        self.assertEqual(niacinamide.both_sides_sources, BOTH_SIDES["niacinamide"]["sources"])

    def test_an_admin_edit_survives_a_reload(self):
        Ingredient.objects.filter(key="niacinamide").update(may_do="Edited by the dermatologist.")
        call_command("load_initial_data", verbosity=0)
        self.assertEqual(Ingredient.objects.get(key="niacinamide").may_do, "Edited by the dermatologist.")


class CheckerTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def item(self, result, key):
        return next(i for i in result["ingredients"] if i["key"] == key)

    def test_a_paste_shows_both_sides(self):
        result = service.check(service.profile_for_text("Aqua, Niacinamide, Glycerin"), None)
        both = self.item(result, "niacinamide")["both_sides"]
        self.assertEqual(both["may_do"], BOTH_SIDES["niacinamide"]["may_do"])
        self.assertEqual(both["to_know"], BOTH_SIDES["niacinamide"]["to_know"])
        self.assertTrue(both["sources"] and both["sources"][0]["url"].startswith("https://"))
        self.assertIsNone(self.item(result, "glycerin").get("both_sides"))

    def test_bangla(self):
        with translation.override("bn"):
            result = service.check(service.profile_for_text("Aqua, Niacinamide"), None)
        self.assertEqual(self.item(result, "niacinamide")["both_sides"]["may_do"], BOTH_SIDES["niacinamide"]["may_do_bn"])

    def test_salicylic_acid_in_a_shampoo_reads_the_rinse_off_text(self):
        product = make_product(name="Testbrand Anti-Dandruff Shampoo", category_id="shampoo", inci_raw="Aqua, Salicylic Acid")
        shampoo = service.check(service.profile_for_product(product), None)
        self.assertEqual(self.item(shampoo, "salicylic_acid")["both_sides"]["may_do"], RINSE_OFF_VARIANTS["salicylic_acid"]["may_do"])
        paste = service.check(service.profile_for_text("Aqua, Salicylic Acid"), None)
        self.assertEqual(self.item(paste, "salicylic_acid")["both_sides"]["may_do"], BOTH_SIDES["salicylic_acid"]["may_do"])

    def test_the_paste_page_and_the_ingredient_page_show_it_collapsed(self):
        response = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Niacinamide"})
        self.assertContains(response, 'class="ic-both-sides"')
        self.assertContains(response, BOTH_SIDES["niacinamide"]["to_know"][:40])
        page = self.client.get(reverse("ingredient_detail", args=["niacinamide"]))
        self.assertContains(page, BOTH_SIDES["niacinamide"]["may_do"][:40])
