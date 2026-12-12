"""
IC-2: the safety lists (docs/design/ingredient-checker.md §1.2). Every row has a source and a date; the restricted
list is one list with the S8-6 prescription list (skin/rx_only.py stays the code floor); BSTI products come only
from BSTI notices.
"""

from django.test import SimpleTestCase

from skin.ingredient_data.safety import BANNED, BSTI_PRODUCTS, restricted_rows
from skin.models import BannedProduct, SafetySubstance
from skin.rx_only import PREGNANCY_UNSAFE_TERMS, RX_BRAND_TERMS, RX_ONLY_TERMS, term_key

from .helpers import SeededTestCase


class SafetySeedTest(SimpleTestCase):
    def test_ic2_every_entry_has_a_source_and_date(self):
        for row in BANNED:
            self.assertTrue(row[5].startswith("https://") and row[6], row[0])
        for row in restricted_rows():
            self.assertTrue(row[4].startswith("https://") and row[5], row[0])
        for name, (_, _, url, day) in BSTI_PRODUCTS:
            self.assertTrue(url.startswith("https://") and day, name)

    def test_ic2_mercury_is_banned(self):
        self.assertIn("mercury", {row[0] for row in BANNED})

    def test_ic2_bsti_names_come_from_a_bsti_notice(self):
        for name, (reason, _, _, _) in BSTI_PRODUCTS:
            self.assertIn("BSTI", reason, name)


class SafetyLoadedTest(SeededTestCase):
    def test_ic2_every_prescription_term_has_an_active_restricted_row(self):
        terms = set(SafetySubstance.objects.filter(level="restricted", rx_only=True, is_active=True).values_list("term", flat=True))
        # IC-9 (owner rule d, 12 Dec 2026): brand names are never paste-scanned, so they have no restricted row; generic names do.
        # OD-1 (owner decision N-18c, 12 Dec 2026): changed from the four steroid brands to every brand (RX_BRAND_TERMS).
        self.assertEqual(sorted({term_key(t) for t in RX_ONLY_TERMS} - RX_BRAND_TERMS - terms), [])
        self.assertEqual(terms & RX_BRAND_TERMS, set())
        self.assertIn("oral tranexamic acid", terms)

    def test_ic2_pregnancy_unsafe_follows_the_prescription_list(self):
        for term in PREGNANCY_UNSAFE_TERMS - RX_BRAND_TERMS:     # OD-1 (N-18c): brands have no restricted row
            self.assertTrue(SafetySubstance.objects.get(level="restricted", term=term).pregnancy_unsafe, term)

    def test_ic2_banned_rows_and_bsti_products_loaded(self):
        self.assertTrue(SafetySubstance.objects.filter(level="banned", term="mercury").exists())
        self.assertEqual(BannedProduct.objects.filter(regulator="BSTI").count(), len(BSTI_PRODUCTS))
        self.assertEqual(BannedProduct.objects.filter(norm="chandni whitening cream").count(), 2)

    def test_ic2_an_admin_addition_survives_a_reload(self):
        from django.core.management import call_command
        SafetySubstance.objects.create(level="banned", term="Test Substance", reason="r", source_name="s",
                                       source_url="https://example.com", source_date="2026-12-11")
        SafetySubstance.objects.filter(term="mercury").update(reason_bn="")
        call_command("load_initial_data", verbosity=0)
        self.assertTrue(SafetySubstance.objects.filter(term="test substance").exists())
        self.assertEqual(SafetySubstance.objects.get(term="mercury").reason_bn, "")
