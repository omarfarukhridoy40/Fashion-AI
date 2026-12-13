"""Sprint 9 security and Django review follow-up: written first, each test failed before its fix."""

import time

from django.core.cache import cache
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.ingredients import service
from skin.ingredients.match import _FREE_CLAIM
from skin.models import Product, ProductSuggestion
import csv
import tempfile
from pathlib import Path

from skin.product_import import import_checker_files
from skin.tests.helpers import SeededTestCase


class RegexDosTest(SeededTestCase):
    def test_free_claim_is_linear_on_hyphen_and_bangla_runs(self):
        for text in ("-" * 5000, "- " * 2500, "a-" * 2500, "ক" * 5000, "a" * 5000 + " fre"):
            started = time.perf_counter()
            _FREE_CLAIM.sub(" ", text)
            self.assertLess(time.perf_counter() - started, 0.2, text[:10])

    def test_free_claims_still_removed(self):
        for text in ("mercury-free", "hydroquinone free", "paraben - free", "পারদমুক্ত", "no parabens", "0% alcohol"):
            self.assertEqual(_FREE_CLAIM.sub(" ", text).strip(), "", text)
        self.assertEqual(_FREE_CLAIM.sub(" ", "aqua, glycerin").strip(), "aqua, glycerin")

    def test_paste_of_hyphens_is_quick(self):
        # QA-3: the knowledge base is built first. The limit is for reading the paste (about 0.02 s); the first build of the
        # knowledge base (about 0.8 s on its own) went past 3 s under a parallel test run and made this test flaky.
        # T5 (written reason): the first request of a test process also loads the URL resolver, the middleware and the
        # other cold tables (1.4 s on its own on the dev database, 3.7 s under load), so one request with a different
        # paste goes first. The 5000 hyphens are not in the paste cache (its key is the paste's hash), so they are still
        # read in full; backtracking on them would take far longer than 3 s.
        service.knowledge()
        self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua"}, content_type="application/json")
        started = time.perf_counter()
        self.client.post("/api/v1/ingredients/check/", {"inci": "-" * 5000}, content_type="application/json")
        self.assertLess(time.perf_counter() - started, 3)


class InputTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_nul_in_search_is_not_a_500(self):
        self.assertEqual(self.client.get(reverse("ingredient_search"), {"q": "ab\x00cd"}).status_code, 200)
        self.assertEqual(self.client.get("/api/v1/products/search/", {"q": "ab\x00cd"}).status_code, 200)
        self.assertEqual(service.search_products("\x00\x00")["products"], [])

    def test_unicode_digit_product_id_is_not_a_500(self):
        self.client.force_login(make_user(741))
        self.assertEqual(self.client.get(reverse("product_suggest"), {"product": "²"}).status_code, 200)


class SuggestLimitTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user(742)
        self.client.force_login(self.user)

    def test_web_and_api_share_one_daily_count(self):
        for n in range(10):
            self.client.post(reverse("product_suggest"), {"name": f"Fakeco Cream {n}"})
        late = self.client.post("/api/v1/products/suggest/", {"name": "Fakeco Late"}, content_type="application/json")
        self.assertEqual(late.status_code, 429)
        self.assertEqual(ProductSuggestion.objects.count(), 10)

    def test_unknown_product_is_400(self):
        bad = self.client.post("/api/v1/products/suggest/", {"name": "X", "product": 999999}, content_type="application/json")
        self.assertEqual(bad.status_code, 400)


class ImportKeepsCuratedTest(SeededTestCase):
    def test_a_csv_row_never_overwrites_a_curated_product(self):
        curated = Product.objects.create(brand="Fakeco", name="Fakeco Routine Serum", variant="30ml", category_id="serum",
                                         is_recommendable=True, ingredient_key="niacinamide", note="Curated",
                                         inci_raw="Aqua, Niacinamide")
        before = curated.inci_raw
        header = open(Path(__file__).parent / "fixtures/ic_addendum/research_madeup.csv", encoding="utf-8").readline().strip().split(",")
        row = dict.fromkeys(header, "")
        row.update(brand=curated.brand, product_name=curated.name, variant_or_size=curated.variant, category="moisturiser",
                   sold_at="Shopone", ingredients_exact="Aqua, Mercury", ingredients_source_url="https://example.com/x",
                   source_type="retailer", bangladesh_version="unknown", date_collected="2026-12-11", confidence="high")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.csv"
            with open(path, "w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=header)
                writer.writeheader()
                writer.writerow(row)
            import_checker_files([str(path)])
        curated.refresh_from_db()
        self.assertEqual(curated.inci_raw, before)
        self.assertTrue(curated.is_recommendable)


class LinkTest(SeededTestCase):
    def test_only_web_links_are_rendered(self):
        from skin.ingredients.urls import web_url
        self.assertEqual([web_url(u) for u in ("javascript:alert(1)", "ftp://x", " https://example.com/a", None)],
                         ["", "", "https://example.com/a", ""])
