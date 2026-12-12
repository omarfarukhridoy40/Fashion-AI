"""
OD-3 (Sprint 12, owner decision N-19b): a product a BSTI notice names for mercury reads "Not suggested", like any mercury
finding (N-18b), as the safety label and as the personal label, signed in or out. BannedProduct.substance links the substance
the notice names (admin-editable). Other BSTI-named products stay "Caution". The exact full-name match rule stays.

Each notice's own text, checked 12 Dec 2026: 13 July 2022 (TBS News: 17 products, all for mercury, two also for hydroquinone)
and 4 August 2026 (UNB: 8 creams, all for mercury above the BDS 1382 limit). So all 25 seeded rows are linked to mercury.
"""

import datetime

from django.contrib import admin
from django.core.cache import cache
from django.test import RequestFactory
from django.urls import reverse
from django.utils import translation

from doctor.tests.helpers import make_user
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import service
from skin.models import BannedProduct, SafetySubstance

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_red_flag import BASE

NOTICE_2022 = datetime.date(2022, 7, 13)
NOTICE_2026 = datetime.date(2026, 8, 4)


def paste(text, lang="en"):
    with translation.override(lang):
        return service.check(service.profile_for_text(text), None)


def other_product(name, substance=None):
    return BannedProduct.objects.create(name=name, regulator="BSTI", reason="Named by a regulator (test row).",
                                        source_url="https://example.com/notice", source_date=datetime.date(2026, 1, 1),
                                        substance=substance)


class DataTest(SeededTestCase):
    def test_every_seeded_notice_names_mercury(self):
        self.assertEqual(safety_seed.BSTI_SUBSTANCE, {NOTICE_2022: "mercury", NOTICE_2026: "mercury"})
        self.assertEqual({notice[3] for _, notice in safety_seed.BSTI_PRODUCTS}, set(safety_seed.BSTI_SUBSTANCE))
        self.assertEqual(BannedProduct.objects.count(), 25)
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        self.assertTrue(mercury.not_suggested)
        self.assertEqual(BannedProduct.objects.filter(substance=mercury).count(), 25)

    def test_the_seed_keeps_an_admin_change(self):
        row = BannedProduct.objects.get(name="Goree Whitening Cream")
        row.substance = None
        row.save()
        from skin.models import Ingredient
        safety_seed.load_safety(SafetySubstance, BannedProduct, Ingredient)
        self.assertIsNone(BannedProduct.objects.get(pk=row.pk).substance)

    def test_the_admin_can_edit_the_link(self):
        request = RequestFactory().get("/")
        request.user = make_user(1901)
        request.user.is_staff = request.user.is_superuser = True
        model_admin = admin.site._registry[BannedProduct]
        self.assertIn("substance", model_admin.get_form(request).base_fields)
        self.assertIn("substance", model_admin.list_display)


class LabelTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_a_pasted_mercury_product_reads_not_suggested(self):
        for name in ("Goree Whitening Cream", "Navia Beauty Cream", "  chandni whitening cream. "):
            result = paste(name)
            self.assertIn("banned_product", [f["code"] for f in result["safety"]["findings"]], name)
            self.assertEqual(result["safety"]["level_label"], "Not suggested", name)
            self.assertIsNone(result["personal"])
        self.assertEqual(paste("Goree Whitening Cream", "bn")["safety"]["level_label"], paste("Aqua, Mercury", "bn")["safety"]["level_label"])

    def test_the_full_name_rule_stays(self):
        for text in ("Goree", "Aqua, Goree Whitening Cream, Glycerin", "Goree Whitening Cream and Navia Beauty Cream"):
            result = paste(text)
            self.assertNotIn("banned_product", [f["code"] for f in result["safety"]["findings"]], text)
            self.assertNotEqual(result["safety"]["level_label"], "Not suggested", text)

    def test_a_product_named_for_something_else_stays_caution(self):
        other_product("Testbrand Old Cream")
        hydroquinone = SafetySubstance.objects.filter(not_suggested=False, level="restricted", term="hydroquinone").first()
        self.assertIsNotNone(hydroquinone)
        other_product("Testbrand Spot Cream", substance=hydroquinone)
        cache.clear()
        for name in ("Testbrand Old Cream", "Testbrand Spot Cream"):
            result = paste(name)
            self.assertIn("banned_product", [f["code"] for f in result["safety"]["findings"]], name)
            self.assertEqual(result["safety"]["level_label"], "Caution", name)

    def test_an_inactive_substance_row_does_not_count(self):
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        mercury.is_active = False
        mercury.save()
        cache.clear()
        self.assertEqual(paste("Goree Whitening Cream")["safety"]["level_label"], "Caution")

    def test_the_product_page_signed_out_and_in(self):
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="Aqua, Glycerin", source_kind="manufacturer")
        url = reverse("product_check", args=[product.pk])
        self.assertContains(self.client.get(url), 'data-testid="ic-level">Not suggested<')
        self.client.force_login(make_user(1902))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(url)
        self.assertContains(page, 'data-testid="ic-level">Not suggested<')
        self.assertContains(page, '<span class="chip">Not suggested</span>', html=True)
        self.assertNotContains(page, '<span class="chip">Use with care</span>', html=True)
        body = self.client.get(f"/api/v1/products/{product.pk}/check/").json()
        self.assertEqual(body["safety"]["level_label"], "Not suggested")

    def test_signed_in_a_product_named_for_something_else_reads_use_with_care(self):
        other_product("Testbrand Old Cream")
        product = make_product(brand="Testbrand", name="Old Cream", variant="", inci_raw="Aqua, Glycerin", source_kind="manufacturer")
        self.client.force_login(make_user(1903))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(reverse("product_check", args=[product.pk]))
        self.assertContains(page, 'data-testid="ic-level">Caution<')
        self.assertContains(page, '<span class="chip">Use with care</span>', html=True)
