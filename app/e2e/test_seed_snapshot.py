"""
SP-1: the e2e seed snapshot. Runs in the normal gate (pattern test*.py); it imports no Playwright.
Each e2e test must start from the same seeded state, whatever the test before it wrote.
"""

from pathlib import Path
from unittest import mock

from django.db import connection
from django.test import TransactionTestCase

from e2e import seed_snapshot
from skin.models import Ingredient, Product

NEW = dict(variant="1 ml", note="", ingredient_key="", is_recommendable=False, category_id="moisturiser", sold_at=[])


def _drop_snapshot():
    with connection.cursor() as cursor:
        cursor.execute(f"DROP SCHEMA IF EXISTS {seed_snapshot.SNAPSHOT_SCHEMA} CASCADE")
    seed_snapshot._snapshot_tables = None


class SeedSnapshotTest(TransactionTestCase):

    def setUp(self):
        seed_snapshot._snapshot_tables = None
        self.addCleanup(_drop_snapshot)

    def test_restore_undoes_whatever_a_test_wrote(self):
        seed_snapshot.restore_seed_content()
        ingredients = Ingredient.objects.count()
        products = Product.objects.count()
        self.assertGreater(ingredients, 100, "the seed content was loaded")
        first = Ingredient.objects.order_by("pk").first()
        name = first.inci_name

        # What an e2e test might do: add rows, edit seed rows, delete seed rows.
        Product.objects.create(name="Leftover from another test", **NEW)
        Ingredient.objects.filter(pk=first.pk).update(inci_name="edited by a test")
        Ingredient.objects.exclude(pk=first.pk).order_by("pk")[:1].get().delete()

        seed_snapshot.restore_seed_content()
        self.assertEqual(Ingredient.objects.count(), ingredients)
        self.assertEqual(Product.objects.count(), products)
        self.assertFalse(Product.objects.filter(name="Leftover from another test").exists())
        self.assertEqual(Ingredient.objects.get(pk=first.pk).inci_name, name)

    def test_seed_loaders_run_once_per_run(self):
        with mock.patch.object(seed_snapshot, "call_command", wraps=seed_snapshot.call_command) as called:
            for _ in range(3):
                seed_snapshot.restore_seed_content()
        loaders = [c.args[0] for c in called.call_args_list if c.args[0] != "flush"]
        self.assertEqual(loaders, ["load_initial_data", "load_fashion_data"])

    def test_new_rows_after_a_restore_get_fresh_ids(self):
        seed_snapshot.restore_seed_content()
        top = Product.objects.order_by("-pk").values_list("pk", flat=True).first() or 0
        seed_snapshot.restore_seed_content()
        made = Product.objects.create(name="New after restore", **NEW)
        self.assertGreater(made.pk, top)

    def test_the_class_clean_up_empties_every_table_without_a_flush(self):
        # QA-3: each e2e class ends with one TRUNCATE in place of flush (no post_migrate re-creating content types and
        # permissions for every app): nothing a class wrote reaches the next class, and the next test restores the seed.
        seed_snapshot.restore_seed_content()
        Product.objects.create(name="Leftover from a class", **NEW)
        with mock.patch.object(seed_snapshot, "call_command") as called:
            seed_snapshot.empty_tables()
        called.assert_not_called()
        with connection.cursor() as cursor:
            for table in connection.introspection.django_table_names(only_existing=True, include_views=False):
                cursor.execute(f"SELECT EXISTS (SELECT 1 FROM {connection.ops.quote_name(table)})")
                self.assertFalse(cursor.fetchone()[0], table)
        seed_snapshot.restore_seed_content()
        self.assertGreater(Ingredient.objects.count(), 100)
        self.assertFalse(Product.objects.filter(name="Leftover from a class").exists())

    def test_the_e2e_classes_end_with_the_truncate(self):
        source = (Path(__file__).parent / "base.py").read_text(encoding="utf-8")
        self.assertTrue("cls.addClassCleanup(empty_tables)" in source, "base.py: the class clean-up is empty_tables")
        self.assertFalse('"flush"' in source, "base.py: no flush")
