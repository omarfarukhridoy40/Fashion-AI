"""IC-6: product search (trigram, Bangla, Banglish, BSTI names, popularity tie-break) and the suggestion queue."""

from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import connection

from skin import db_access
from skin.ingredients import service
from skin.ingredients.suggest import SUGGEST_PER_DAY, save_suggestion, suggestion_allowed
from skin.models import Product, ProductSuggestion

from .helpers import SeededTestCase


def make(brand, name, variant="", aliases=(), weekly=None, **extra):
    return Product.objects.create(brand=brand, name=name, variant=variant, aliases=list(aliases), note="", ingredient_key="",
                                  is_recommendable=False, weekly_sales=weekly, **extra)


class SearchTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.gel = make("Testbrand", "Testbrand Calming Gel", "50ml", aliases=["টেস্টব্র্যান্ড জেল", "testbrand jel"], weekly=20)
        self.gel2 = make("Testbrand", "Testbrand Calming Gel Plus", "50ml", weekly=300)
        self.wash = make("Fakeco", "Fakeco Foam Wash", "100ml")

    def test_postgres_is_used(self):
        self.assertEqual(connection.vendor, "postgresql")

    def test_a_typo_finds_the_product(self):
        names = [r["name"] for r in service.search_products("testbrnd calming")["products"]]
        self.assertIn("Testbrand Calming Gel", names)
        self.assertNotIn("Fakeco Foam Wash", names)

    def test_popular_first_when_scores_are_close(self):
        names = [r["name"] for r in service.search_products("testbrand calming gel")["products"]]
        self.assertEqual(names[:2], ["Testbrand Calming Gel Plus", "Testbrand Calming Gel"])

    def test_bangla_and_banglish(self):
        self.assertEqual([r["pk"] for r in service.search_products("টেস্টব্র্যান্ড")["products"]], [self.gel.pk])
        self.assertIn(self.gel.pk, [r["pk"] for r in service.search_products("testbrand jel")["products"]])

    def test_short_or_empty_queries_return_nothing(self):
        self.assertEqual(service.search_products("a")["products"], [])
        self.assertEqual(service.search_products("   ")["products"], [])

    def test_a_long_query_is_cut(self):
        self.assertEqual(len(service.search_products("x" * 500)["query"]), 80)

    def test_demo_products_are_never_found(self):
        demo = make("Testbrand", "Testbrand Demo Cream", is_demo=True)
        self.assertNotIn(demo.pk, [r["pk"] for r in service.search_products("testbrand demo cream")["products"]])

    def test_a_bsti_named_cream_is_found(self):
        banned = service.search_products("goree whitening")["banned"]
        self.assertTrue(banned)
        self.assertEqual(banned[0]["regulator"], "BSTI")

    def test_the_fallback_without_postgres(self):
        with mock.patch.object(db_access, "connection") as fake:
            fake.vendor = "sqlite"
            rows = db_access.search_product_rows("calming gel")
        self.assertEqual({r["pk"] for r in rows["products"]}, {self.gel.pk, self.gel2.pk})

    def test_search_is_cached_per_content_version(self):
        service.search_products("fakeco foam")
        with self.assertNumQueries(0):      # served from the cache
            service.search_products("fakeco foam")


class SuggestionTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.user = get_user_model().objects.create_user(
            first_name="S", last_name="G", email="sg@example.com", username="suggester", phone_number="01700000099",
            password="x-Pass-12345")

    def test_a_new_product_and_a_correction(self):
        new = save_suggestion(self.user, {"brand": "Fakeco", "name": "Fakeco Night Cream", "inci_text": "Aqua"})
        product = make("Fakeco", "Fakeco Foam Wash")
        fix = save_suggestion(self.user, {"name": "Fakeco Foam Wash", "note": "The list changed"}, product.pk)
        self.assertEqual((new.kind, new.status, fix.kind, fix.product), ("new", "new", "correction", product))

    def test_ten_a_day(self):
        allowed = [suggestion_allowed(self.user) for _ in range(SUGGEST_PER_DAY + 1)]
        self.assertEqual(allowed, [True] * SUGGEST_PER_DAY + [False])

    def test_a_suggestion_does_not_bump_the_content_version(self):
        from skin.content_cache import content_version
        before = content_version()
        save_suggestion(self.user, {"name": "Fakeco Night Cream"})
        self.assertEqual(content_version(), before)
        self.assertEqual(ProductSuggestion.objects.count(), 1)
