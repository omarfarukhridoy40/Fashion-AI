"""Sprint 11 batched reviews (django, security): the regression tests for the fixes."""

from unittest import mock

from django.db import connection
from django.test import SimpleTestCase

from e2e import seed_snapshot
from skin import db_access
from skin.ingredient_data.both_sides import BOTH_SIDES, RINSE_OFF_VARIANTS
from skin.ingredient_data.safety import BANNED
from skin.ingredients import service
from skin.ingredients.verdict import MEDICATED_NOTE
from skin.models import SafetySubstance

from .helpers import SeededTestCase
from .test_ic7 import make_product


class SearchThresholdTest(SeededTestCase):
    def setting(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT word_similarity('', '')")
            cursor.execute("SELECT current_setting('pg_trgm.word_similarity_threshold')")
            return cursor.fetchone()[0]

    def test_the_search_puts_the_threshold_back(self):
        """Django review M2: inside an outer transaction (a TestCase, or ATOMIC_REQUESTS) the 0.3 cut must not outlive the search."""
        before = self.setting()
        db_access.search_product_rows("calming")
        self.assertEqual(self.setting(), before)


class BothSidesShapeTest(SimpleTestCase):
    def test_a_malformed_admin_entry_never_breaks_the_page(self):
        """Security review L3: the sources are admin-editable JSON."""
        rows = {"x": {"both_sides": {"may_do": "May help.", "to_know": "Can sting.", "rinse_off": "not a dict",
                                     "sources": [{"name": "No url"}, "text", {"url": "javascript:alert(1)", "name": "Bad"},
                                                 {"url": "https://example.org/a", "name": "Good", "checked": "2026-12-12"}]}}}
        both = service.both_sides("x", rows, shampoo=True)
        self.assertEqual(both["may_do"], "May help.")
        self.assertEqual([s["name"] for s in both["sources"]], ["Good"])
        self.assertIsNotNone(service.both_sides("x", {"x": {"both_sides": {"may_do": "M", "to_know": "T", "sources": "oops"}}}))


class SeedSnapshotGuardTest(SimpleTestCase):
    def test_it_refuses_a_database_that_is_not_a_test_database(self):
        """Security review L1: restore_seed_content() flushes and truncates; only ever on a test database."""
        with mock.patch.dict(connection.settings_dict, {"NAME": "skinapp"}):
            with self.assertRaises(RuntimeError):
                seed_snapshot.restore_seed_content()


class HealthcareReviewTest(SimpleTestCase):
    """Sprint 11 healthcare review: texts checked against the sources in docs/research/ic11-actives-part-a.md and -part-b.md."""

    def test_zinc_pyrithione_is_about_an_unborn_baby_not_fertility(self):        # #2, SCCS/1614/19: H360D
        reason = next(row for row in BANNED if row[0] == "zinc pyrithione")[2]
        self.assertNotIn("fertility", reason)
        self.assertIn("unborn baby", reason)

    def test_tranexamic_acid_claims_only_what_its_sources_say(self):              # #4
        entry = BOTH_SIDES["tranexamic_acid"]
        self.assertNotIn("placebo", entry["may_do"])
        self.assertNotIn("প্লাসেবো", entry["may_do_bn"])
        self.assertIn("blood clot", entry["to_know"])

    def test_the_curly_hair_advice_is_not_read_as_a_condition(self):              # #9
        for entry in (BOTH_SIDES["zinc_pyrithione"], RINSE_OFF_VARIANTS["salicylic_acid"]):
            self.assertNotIn("only for curly", entry["to_know"])

    def test_the_medicated_note_does_not_assume_a_prescription(self):            # #8
        self.assertIn("if one prescribed it", MEDICATED_NOTE)
        self.assertNotIn("the doctor who prescribed it", MEDICATED_NOTE)


class RinseOffTextTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        from django.core.cache import cache
        cache.clear()

    def text(self, product):
        result = service.check(service.profile_for_product(product), None)
        return next(i for i in result["ingredients"] if i["key"] == "salicylic_acid")["both_sides"]["may_do"]

    def test_only_a_shampoo_reads_the_dandruff_text(self):                       # #3
        wash = make_product(name="Testbrand Clear Body Wash", category_id="body_wash", inci_raw="Aqua, Salicylic Acid")
        self.assertEqual(self.text(wash), BOTH_SIDES["salicylic_acid"]["may_do"])
        shampoo = make_product(name="Testbrand Clear Shampoo", category_id="shampoo", inci_raw="Aqua, Salicylic Acid")
        self.assertEqual(self.text(shampoo), RINSE_OFF_VARIANTS["salicylic_acid"]["may_do"])


class SeededTextsTest(SeededTestCase):
    def test_the_database_has_the_reviewed_texts(self):                          # 0050 and the seed agree
        self.assertNotIn("fertility", SafetySubstance.objects.get(term="zinc pyrithione").reason)
