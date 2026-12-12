"""
SP-1: the e2e seed snapshot. Runs in the normal gate (pattern test*.py); it imports no Playwright.
Each e2e test must start from the same seeded state, whatever the test before it wrote.
"""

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
