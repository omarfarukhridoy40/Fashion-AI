"""
Sprint 11 LOW items (PR #10 review): the product search can use its trigram index; a pasted list that is a BSTI-named
product's name gets that product's finding.
"""

from django.core.cache import cache
from django.db import connection, transaction

from skin import db_access
from skin.ingredients import service

from .helpers import SeededTestCase
from .test_ic7 import make_product


class SearchIndexTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        make_product(name="Testbrand Calming Gel")

    def test_the_search_filter_can_use_the_trigram_index(self):
        """The similarity filter was on an annotation (no index); the word-similarity operator can use product_search_trgm."""
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("SET LOCAL enable_seqscan = off")
            sql, params = db_access.product_search_queryset("calming").query.sql_with_params()
            cursor.execute("EXPLAIN " + sql, params)
            plan = "\n".join(row[0] for row in cursor.fetchall())
        self.assertIn("product_search_trgm", plan)

    def test_the_results_are_unchanged(self):
        names = [row["name"] for row in db_access.search_product_rows("calming gel")["products"]]
        self.assertIn("Testbrand Calming Gel", names)
        typo = [row["name"] for row in db_access.search_product_rows("calmin")["products"]]
        self.assertIn("Testbrand Calming Gel", typo)
        self.assertEqual(db_access.search_product_rows("zzqqxx")["products"], [])


class PastedProductNameTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def codes(self, text):
        return [f["code"] for f in service.check(service.profile_for_text(text), None)["safety"]["findings"]]

    def test_a_pasted_bsti_product_name_gets_its_finding(self):
        self.assertIn("banned_product", self.codes("Goree Whitening Cream"))
        self.assertIn("banned_product", self.codes("  goree whitening cream. "))

    def test_an_ordinary_list_does_not(self):
        self.assertNotIn("banned_product", self.codes("Aqua, Glycerin, Niacinamide"))
        self.assertNotIn("banned_product", self.codes("Goree"))       # part of a name is never a match
