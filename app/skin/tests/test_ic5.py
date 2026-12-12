"""
IC-5: product-ingredient CSV import for the checker (skin/product_import.py). No real product CSV is in docs/data/
yet, so these tests use a made-up fixture (fictional brands on example.com): never real products.
"""

import os
import tempfile
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import SimpleTestCase

from skin.db_access import get_product_db
from skin.ingredients.importer import validate_checker_row
from skin.models import Product

from .helpers import SeededTestCase, seed_categories

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures", "ic5")
GOOD = os.path.join(FIXTURES, "products_madeup.csv")
BAD = os.path.join(FIXTURES, "products_bad.csv")


class RowRulesTest(SimpleTestCase):
    def test_ic5_required_columns_and_safe_links(self):
        row = {"brand": "B", "name": "", "source_url": "javascript:alert(1)", "checked_on": "11/12/2026"}
        _, errors, _ = validate_checker_row(row, seed_categories())
        self.assertTrue(any(e.startswith("name") for e in errors))
        self.assertTrue(any(e.startswith("source_url") for e in errors))
        self.assertTrue(any(e.startswith("checked_on") for e in errors))

    def test_ic5_a_whitening_cream_without_a_list_is_flagged(self):
        _, errors, warnings = validate_checker_row({"brand": "B", "name": "Glow Fairness Cream", "category": "other",
                                                    "source_url": "https://example.com/x"}, seed_categories())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, ["no ingredient list on a whitening/beauty cream"])


class ImportTest(SeededTestCase):
    def run_import(self, *paths, dry_run=False):
        report = os.path.join(tempfile.mkdtemp(), "unknown.md")
        out = StringIO()
        call_command("import_products", *paths, "--report", report, *(["--dry-run"] if dry_run else []), stdout=out, stderr=StringIO())
        return out.getvalue(), report

    def test_ic5_import_dedupes_and_never_recommends(self):
        out, report = self.run_import(GOOD)
        self.assertIn("Imported 3 product(s): 3 new", out)
        gel = Product.objects.get(name="Madeup Gentle Gel")
        self.assertTrue(gel.inci_raw.endswith("Quimtral 9"))             # the later row of the same product wins
        self.assertEqual(gel.inci_list[:2], ["Aqua", "Glycerin"])
        self.assertTrue(gel.has_inci)
        self.assertFalse(gel.is_recommendable)
        self.assertIn("madeup gel", gel.search_text)
        self.assertNotIn(gel.name, [p.get("name") for products in get_product_db().values() for p in products])
        self.assertIn("same brand + name + variant", out)
        text = open(report, encoding="utf-8").read()
        self.assertIn("| zorblax essence | 1 |", text)
        self.assertIn("Madeup Fairness Beauty Cream", text)
        self.assertFalse(Product.objects.get(name="Madeup Fairness Beauty Cream").has_inci)

    def test_ic5_a_second_import_updates(self):
        self.run_import(GOOD)
        out, _ = self.run_import(GOOD)
        self.assertIn("0 new, 3 updated", out)

    def test_ic5_one_bad_row_imports_nothing(self):
        with self.assertRaises(CommandError):
            self.run_import(GOOD, BAD)
        self.assertFalse(Product.objects.filter(brand="Testbrand").exists())

    def test_ic5_dry_run_writes_nothing(self):
        out, report = self.run_import(GOOD, dry_run=True)
        self.assertIn("Dry run", out)
        self.assertFalse(Product.objects.filter(brand="Testbrand").exists())
        self.assertFalse(os.path.exists(report))
