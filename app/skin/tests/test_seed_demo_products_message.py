"""E-12: the empty-ingredients warning names the real seed command."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase


class SeedDemoProductsMessageTest(TestCase):
    def test_points_to_load_initial_data(self):
        out = StringIO()
        call_command("seed_demo_products", stdout=out)
        self.assertIn("python manage.py load_initial_data", out.getvalue())
        self.assertNotIn("initial_db_load", out.getvalue())
