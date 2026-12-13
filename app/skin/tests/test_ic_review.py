"""Sprint 9 django-reviewer follow-up on IC-1 … IC-4 (H1 admin edits survive a reload, H2 no 500 on unique names,
H3 bounded matching, M5 big pasted lists not cached, M6 Product.save(update_fields), L13 no click-out for imports)."""

import time
from unittest import mock

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.urls import reverse
from hypothesis import given, settings
from hypothesis import strategies as st

from core.hypothesis_profiles import db_examples
from skin.ingredient_data import load_knowledge

from skin.ingredients import service
from skin.ingredients.match import match_label
from skin.models import Ingredient, IngredientAlias, IngredientFlag, Product, SafetySubstance

from .helpers import SeededPropertyTestCase, SeededTestCase


class ReviewFollowUpTest(SeededTestCase):
    def test_h1_a_reload_keeps_admin_aliases_flags_and_text(self):
        aqua = Ingredient.objects.get(key="aqua")
        IngredientAlias.objects.create(ingredient=aqua, alias="Pani Test", lang="banglish")
        IngredientFlag.objects.filter(ingredient__key="retinol", flag="pregnancy_avoid").update(note="Admin note")
        Ingredient.objects.filter(key="retinol").update(what_it_does="Admin text.")
        call_command("load_initial_data", "--update", verbosity=0)
        self.assertTrue(IngredientAlias.objects.filter(norm="pani test").exists())
        self.assertEqual(IngredientFlag.objects.get(ingredient__key="retinol", flag="pregnancy_avoid").note, "Admin note")
        self.assertEqual(Ingredient.objects.get(key="retinol").what_it_does, "Admin text.")

    def test_h1_a_reload_restores_a_deleted_seed_alias(self):
        IngredientAlias.objects.filter(norm="retinyl palmitate").delete()
        call_command("load_initial_data", "--update", verbosity=0)
        self.assertTrue(IngredientAlias.objects.filter(norm="retinyl palmitate").exists())

    def test_h2_duplicate_names_are_form_errors_not_500s(self):
        with self.assertRaises(ValidationError):
            IngredientAlias(ingredient=Ingredient.objects.get(key="aqua"), alias="  Retinyl PALMITATE ").full_clean()
        with self.assertRaises(ValidationError):
            SafetySubstance(level="banned", term="MERCURY", reason="r", source_name="s", source_url="https://example.com",
                            source_date="2026-12-11").full_clean()
        Product.objects.create(brand="Testbrand", name="Madeup Gel", note="", is_recommendable=False)
        with self.assertRaises(ValidationError):
            Product(brand="testbrand", name="MADEUP gel", note="n", is_recommendable=False).full_clean()

    def test_h3_huge_input_is_cut_and_fast(self):
        kb = service.knowledge()
        text = ", ".join(f"Zorblaxium Mercurox Variant {i}" for i in range(2000)) + ", Mercury"
        start = time.perf_counter()
        profile = match_label(text, kb)
        self.assertLess(time.perf_counter() - start, 2.0)
        self.assertTrue(profile["truncated"])

    def test_m5_a_big_paste_is_not_cached(self):
        service.knowledge()
        with mock.patch.object(service.cache, "set") as cache_set:
            service.profile_for_text(", ".join(["Aqua"] * 400))
            cache_set.assert_not_called()
            service.profile_for_text("Aqua, Glycerin")
            cache_set.assert_called_once()

    def test_m6_save_with_update_fields_writes_derived_fields(self):
        product = Product.objects.create(brand="Testbrand", name="Madeup Gel", note="", is_recommendable=False)
        product.inci_raw = "Aqua, Glycerin"
        product.save(update_fields=["inci_raw"])
        product.refresh_from_db()
        self.assertEqual(product.inci_list, ["Aqua", "Glycerin"])
        self.assertTrue(product.has_inci)

    def test_l13_an_imported_product_has_no_click_out(self):
        product = Product.objects.create(brand="Testbrand", name="Madeup Gel", note="", is_recommendable=False,
                                         buy_link="https://www.daraz.com.bd/x")
        response = self.client.get(reverse("product_go", args=[product.pk]))
        self.assertEqual(response.status_code, 404)


class R76PropertyTest(SeededPropertyTestCase):
    """QA-3, ledger R-76 (priority): any admin edit to a seeded ingredient (its text, a flag note, an added alias) survives a reload."""

    # A reload reads every seed row (about 1.5 s): no per-example deadline.
    @settings(max_examples=db_examples(), deadline=None)
    @given(st.integers(min_value=0), st.sampled_from(["inci_name", "what_it_does", "what_it_does_bn"]),
           st.text(alphabet="abcdefghij klmn", min_size=3, max_size=40), st.integers(min_value=0), st.booleans())
    def test_r76_any_admin_edit_survives_a_reload(self, index, field, text, flag_index, add_alias):
        ingredients = list(Ingredient.objects.order_by("key"))
        ingredient = ingredients[index % len(ingredients)]
        value = f"Admin {text}".strip()
        Ingredient.objects.filter(pk=ingredient.pk).update(**{field: value})
        flags = list(IngredientFlag.objects.order_by("pk"))
        flag = flags[flag_index % len(flags)]
        IngredientFlag.objects.filter(pk=flag.pk).update(note=f"Admin note {text}".strip())
        if add_alias:
            IngredientAlias.objects.create(ingredient=ingredient, alias=f"Zq Admin {text}", lang="en")
        counts = (Ingredient.objects.count(), IngredientAlias.objects.count(), IngredientFlag.objects.count())
        load_knowledge(Ingredient, IngredientAlias, IngredientFlag)
        self.assertEqual((Ingredient.objects.count(), IngredientAlias.objects.count(), IngredientFlag.objects.count()), counts)
        self.assertEqual(getattr(Ingredient.objects.get(pk=ingredient.pk), field), value)
        self.assertEqual(IngredientFlag.objects.get(pk=flag.pk).note, f"Admin note {text}".strip())
        self.assertEqual(IngredientAlias.objects.filter(ingredient=ingredient, alias=f"Zq Admin {text}").exists(), add_alias)
