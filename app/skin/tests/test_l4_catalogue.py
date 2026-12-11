"""L-4 + P-1: catalogue structure, matching on every key, pregnancy flag, demo rows, the logged redirect, CSV import."""

import os
import tempfile
from io import StringIO
from types import SimpleNamespace

from django.core.management import CommandError, call_command
from django.test import SimpleTestCase, override_settings
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.catalogue import match_products, product_fits, safe_shop_url, validate_row, with_affiliate
from skin.models import Product, ProductClick, ShopAffiliate, UserSkinProfile
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE


def item(pk, **kw):
    base = dict(pk=pk, ingredient_key="niacinamide", ingredient_keys=[], is_active=True, is_demo=False, pregnancy_safe=False,
                sensitivity_safe=False, compatible_skin_types="", budget_tier="medium", price_bdt=None, name=f"P{pk}")
    return SimpleNamespace(**dict(base, **kw))


class CatalogueRulesTest(SimpleTestCase):
    def test_matching_uses_every_ingredient_key_once(self):
        multi = item(1, ingredient_key="hyaluronic_acid", ingredient_keys=["niacinamide", "zinc"])
        groups = match_products(["niacinamide", "hyaluronic_acid"], [multi], "Oily")
        self.assertEqual(list(groups), ["niacinamide"])               # listed once, under the first routine key

    def test_pregnant_users_only_get_pregnancy_safe_products(self):
        self.assertFalse(product_fits(item(1), "Oily", pregnant=True))
        self.assertTrue(product_fits(item(1, pregnancy_safe=True), "Oily", pregnant=True))

    def test_demo_rows_only_with_show_demo(self):
        self.assertFalse(product_fits(item(1, is_demo=True), "Oily"))
        self.assertTrue(product_fits(item(1, is_demo=True), "Oily", show_demo=True))

    def test_normal_skin_type_and_sort(self):
        rows = [item(1, compatible_skin_types="Oily"), item(2, compatible_skin_types="Normal", price_bdt=900),
                item(3, price_bdt=300), item(4, budget_tier="low", price_bdt=1200)]
        self.assertEqual([p.pk for p in match_products(["niacinamide"], rows, "Normal")["niacinamide"]], [4, 3, 2])

    def test_affiliate_tag_and_safe_urls(self):
        self.assertEqual(with_affiliate("https://shop.test/p?a=1&aff=old", "aff", "X1"), "https://shop.test/p?a=1&aff=X1")
        self.assertEqual(with_affiliate("https://shop.test/p", "", ""), "https://shop.test/p")
        self.assertEqual(with_affiliate("https://shop.test/p", "bad param", "x"), "https://shop.test/p")
        for bad in ("http://shop.test/p", "javascript:alert(1)", "https://user:pw@shop.test/", "//shop.test", ""):
            self.assertFalse(safe_shop_url(bad), bad)
        self.assertTrue(safe_shop_url("https://www.daraz.com.bd/products/x.html"))

    def test_csv_row_validation(self):
        good = {"name": "Toner", "shop": "daraz", "url": "https://www.daraz.com.bd/t", "price_bdt": "450",
                "ingredient_keys": "niacinamide; zinc", "skin_types": "normal;oily", "pregnancy_safe": "yes"}
        clean, errors = validate_row(good, {"niacinamide", "zinc"})
        self.assertEqual(errors, [])
        self.assertEqual((clean["ingredient_key"], clean["ingredient_keys"], clean["compatible_skin_types"], clean["pregnancy_safe"]),
                         ("niacinamide", ["niacinamide", "zinc"], "Normal,Oily", True))
        _, errors = validate_row(dict(good, shop="ebay", url="http://x", price_bdt="0", ingredient_keys="made_up",
                                      skin_types="Purple", pregnancy_safe="maybe"), {"niacinamide"})
        self.assertEqual(len(errors), 6, errors)


class CatalogueOnSiteTest(SeededTestCase):
    def setUp(self):
        self.user = make_user(611)

    def product(self, **kw):
        defaults = dict(ingredient_key="hyaluronic_acid", ingredient_keys=["niacinamide"], name="Multi Serum", note="n",
                        buy_link="https://www.daraz.com.bd/multi", shop="daraz", price_bdt=650, budget_tier="low", sensitivity_safe=True)
        return Product.objects.create(**dict(defaults, **kw))

    def result(self, **answers):
        return self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="", **answers)))

    def names(self, page):
        return [p.name for group in page.context["product_matches"] for p in group["products"]]

    def test_a_secondary_key_matches_and_the_card_links_to_go(self):
        product = self.product()
        page = self.result()
        self.assertIn("Multi Serum", self.names(page))
        self.assertContains(page, reverse("product_go", args=[product.pk]))
        self.assertNotContains(page, 'href="https://www.daraz.com.bd/multi"')
        self.assertContains(page, "৳650")

    def test_pregnant_user_sees_only_pregnancy_safe_products(self):
        self.product()
        self.product(name="Bump Safe", buy_link="https://www.daraz.com.bd/safe", pregnancy_safe=True)
        names = self.names(self.result(pregnancy="yes"))
        self.assertIn("Bump Safe", names)
        self.assertNotIn("Multi Serum", names)

    # HD-6 (Sprint 7): the switch moved from DEBUG to SHOW_DEMO_PRODUCTS (on for development and staging, never in
    # production), so the tests set it instead of relying on the test runner's DEBUG off. Same behaviour protected.
    @override_settings(SHOW_DEMO_PRODUCTS=False)
    def test_demo_products_are_hidden_with_debug_off(self):
        self.product(is_demo=True)
        self.assertNotIn("Multi Serum", self.names(self.result()))
        with override_settings(SHOW_DEMO_PRODUCTS=True, ALLOW_DEMO=True, ENVIRONMENT="staging"):   # S8-4: the demo switch on too
            page = self.result()
            self.assertIn("Multi Serum", self.names(page))
            self.assertContains(page, 'data-testid="demo-product"')

    def test_go_logs_the_click_and_redirects_with_the_affiliate_tag(self):
        product = self.product()
        self.client.force_login(self.user)
        with override_settings(AFFILIATE_TAGS={"daraz": {"param": "aff", "value": "ENV1"}}):
            response = self.client.get(reverse("product_go", args=[product.pk]))
            self.assertEqual(response["Location"], "https://www.daraz.com.bd/multi?aff=ENV1")
            ShopAffiliate.objects.create(shop="daraz", param="aff_id", value="ADMIN1")
            response = self.client.get(reverse("product_go", args=[product.pk]))
            self.assertEqual(response["Location"], "https://www.daraz.com.bd/multi?aff_id=ADMIN1")
        self.assertEqual(response["Cache-Control"], "no-store")
        clicks = ProductClick.objects.filter(product=product)
        self.assertEqual(clicks.count(), 1)          # review M3: one count per client and product in 10 minutes
        self.assertEqual(clicks.first().user, self.user)

    def test_go_without_a_tag_and_anonymous(self):
        product = self.product()
        response = self.client.get(reverse("product_go", args=[product.pk]))
        self.assertEqual(response["Location"], "https://www.daraz.com.bd/multi")
        self.assertIsNone(ProductClick.objects.get().user)

    @override_settings(SHOW_DEMO_PRODUCTS=False)       # HD-6: was the test runner's DEBUG off
    def test_go_refuses_inactive_demo_and_unsafe_links(self):
        for kw in ({"is_active": False}, {"is_demo": True}, {"buy_link": "http://shop.test/plain"}):
            product = self.product(name=str(kw), buy_link=kw.get("buy_link", f"https://shop.test/{len(str(kw))}"),
                                   **{k: v for k, v in kw.items() if k != "buy_link"})
            self.assertEqual(self.client.get(reverse("product_go", args=[product.pk])).status_code, 404, kw)
        self.assertFalse(ProductClick.objects.exists())

    def test_delete_my_data_unlinks_clicks(self):
        product = self.product()
        self.client.force_login(self.user)
        self.client.get(reverse("product_go", args=[product.pk]))
        self.client.post(reverse("delete_my_data"))
        self.assertIsNone(ProductClick.objects.get().user)
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=self.user).exists())

    def test_api_products_carry_the_go_url(self):
        product = self.product()
        result = self.client.post("/api/v1/skin/analyze/", dict(BASE, consent=True), content_type="application/json").json()["result"]
        found = next(p for m in result["product_matches"] for p in m["products"] if p["name"] == "Multi Serum")
        self.assertEqual((found["go_url"], found["shop"], found["price_bdt"]), (reverse("product_go", args=[product.pk]), "daraz", 650))


class ImportProductsTest(SeededTestCase):
    HEADER = "name,shop,url,price_bdt,ingredient_keys,pregnancy_safe,skin_types,sensitivity_safe,budget_tier,note,active,demo\n"

    def run_csv(self, body, *args):
        handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        handle.write(self.HEADER + body)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        out, err = StringIO(), StringIO()
        call_command("import_products", handle.name, *args, stdout=out, stderr=err)
        return out.getvalue(), err.getvalue()

    def test_valid_file_imports_and_reimport_updates(self):
        row = "Gel Cleanser,brand_site,https://daraz.test/g,420,niacinamide,yes,Normal;Oily,yes,low,Gentle,yes,no\n"
        out, _ = self.run_csv(row)
        self.assertIn("1 new", out)
        self.run_csv(row.replace(",420,", ",480,"))
        product = Product.objects.get(buy_link="https://daraz.test/g")
        self.assertEqual((product.price_bdt, product.pregnancy_safe, product.compatible_skin_types), (480, True, "Normal,Oily"))

    def test_one_bad_row_imports_nothing(self):
        body = ("Good,brand_site,https://daraz.test/a,300,niacinamide,,,,,,,\n"
                "Bad,brand_site,http://daraz.test/b,300,unknown_key,,,,,,,\n")
        with self.assertRaises(CommandError):
            self.run_csv(body)
        self.assertFalse(Product.objects.filter(buy_link__startswith="https://daraz.test/").exists())

    def test_dry_run_changes_nothing(self):
        out, _ = self.run_csv("Good,brand_site,https://daraz.test/a,300,niacinamide,,,,,,,\n", "--dry-run")
        self.assertIn("Dry run", out)
        self.assertFalse(Product.objects.filter(buy_link="https://daraz.test/a").exists())


class CatalogueReviewFollowUpTest(CatalogueOnSiteTest):
    def setUp(self):
        super().setUp()
        from django.core.cache import cache
        cache.clear()
        self.addCleanup(cache.clear)

    def test_affiliate_tag_only_on_the_shops_own_host(self):
        product = self.product(buy_link="https://other-site.test/p")
        ShopAffiliate.objects.create(shop="daraz", param="aff_id", value="ADMIN1")
        self.assertEqual(self.client.get(reverse("product_go", args=[product.pk]))["Location"], "https://other-site.test/p")
        _, errors = validate_row({"name": "x", "shop": "daraz", "url": "https://other-site.test/p", "price_bdt": "10",
                                  "ingredient_keys": "niacinamide"}, {"niacinamide"})
        self.assertIn("url: not a daraz address", errors)

    def test_admin_validation_and_bad_keys_never_break_the_page(self):
        from django.core.exceptions import ValidationError
        bad = Product(ingredient_key="niacinamide", name="Bad", note="n", buy_link="javascript:alert(1)", shop="daraz", ingredient_keys="zinc")
        with self.assertRaises(ValidationError) as ctx:
            bad.full_clean()
        self.assertEqual(set(ctx.exception.message_dict) & {"buy_link", "ingredient_keys"}, {"buy_link", "ingredient_keys"})
        self.product(ingredient_keys=7)                     # saved around admin validation
        self.assertEqual(self.result().status_code, 200)

    def test_a_failed_click_log_still_redirects(self):
        from unittest import mock

        from django.db import DatabaseError
        product = self.product()
        with mock.patch.object(ProductClick.objects, "create", side_effect=DatabaseError("down")):
            response = self.client.get(reverse("product_go", args=[product.pk]))
        self.assertEqual(response.status_code, 302)

    def test_head_requests_are_not_counted(self):
        product = self.product()
        self.client.head(reverse("product_go", args=[product.pk]))
        self.assertFalse(ProductClick.objects.exists())


class ImportReviewFollowUpTest(ImportProductsTest):
    def test_a_non_utf8_file_is_a_clean_error(self):
        handle = tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False)
        handle.write((self.HEADER + "Cr\xe8me,brand_site,https://b.test/c,300,niacinamide,,,,,,,\n").encode("latin-1"))
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        with self.assertRaises(CommandError):
            call_command("import_products", handle.name, stdout=StringIO(), stderr=StringIO())

    def test_existing_duplicate_links_are_reported(self):
        for n in (1, 2):
            Product.objects.create(ingredient_key="niacinamide", name=f"Dup {n}", note="n", buy_link="https://b.test/dup")
        with self.assertRaises(CommandError):
            self.run_csv("Dup,brand_site,https://b.test/dup,300,niacinamide,,,,,,,\n")
