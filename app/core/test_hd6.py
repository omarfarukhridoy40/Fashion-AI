"""
HD-6 (Sprint 7): seed_demo fills a staging site with demo data for showing the app (DEMO_SCRIPT.md).
It refuses when DEBUG is off unless --force-staging, and always in production. Everything it makes is marked demo.
"""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from doctor.models import Booking, Doctor, Slot
from skin.models import Product, TrendItem, UserSkinProfile


def seed(*args):
    out = StringIO()
    call_command("load_initial_data", stdout=StringIO())
    call_command("seed_demo", *args, stdout=out)
    return out.getvalue()


# CI runs with DEBUG off, where ENVIRONMENT defaults to production: pin a development site here.
@override_settings(DEBUG=True, ENVIRONMENT="development", ALLOW_DEMO=True)       # S8-4: the demo switch on
class SeedDemoTest(TestCase):
    def test_makes_the_whole_demo(self):
        output = seed()
        users = get_user_model().objects.filter(email__endswith="@demo.example.com")
        self.assertEqual(users.count(), 4)                      # patient, new user, doctor, owner
        patient = users.get(email="patient@demo.example.com")
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=patient, consent_given_at__isnull=False).exists())

        doctor = Doctor.objects.get(user__email="doctor@demo.example.com")
        self.assertTrue(doctor.verified)
        self.assertIn("demo", doctor.display_name.lower())
        self.assertGreaterEqual(Slot.objects.filter(doctor=doctor).count(), 6)

        booking = Booking.objects.get(patient=patient)
        self.assertEqual(booking.doctor, doctor)
        self.assertTrue(booking.bkash_txid)                      # paid, waiting for the owner to confirm

        self.assertGreaterEqual(TrendItem.objects.filter(title__startswith="[DEMO]").count(), 3)
        self.assertTrue(Product.objects.filter(is_demo=True).exists())
        self.assertFalse(Product.objects.filter(name__startswith="[DEMO]", is_demo=False).exists())

        owner = users.get(email="owner@demo.example.com")
        self.assertTrue(owner.is_staff and owner.is_superuser)
        self.assertIn("patient@demo.example.com", output)        # the sign-ins are printed once
        self.assertTrue(get_user_model().objects.get(email="patient@demo.example.com").has_usable_password())

    def test_running_again_does_not_duplicate(self):
        seed()
        seed()
        self.assertEqual(get_user_model().objects.filter(email__endswith="@demo.example.com").count(), 4)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(Doctor.objects.count(), 1)

    def test_clear_removes_only_demo_rows(self):
        real = get_user_model().objects.create_user(username="real1", email="real@example.org", password="x-long-pass-99",
                                                    phone_number="01710000001", first_name="R", last_name="U")
        seed()
        call_command("seed_demo", "--clear", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(email__endswith="@demo.example.com").exists())
        self.assertFalse(TrendItem.objects.filter(title__startswith="[DEMO]").exists())
        self.assertFalse(Product.objects.filter(is_demo=True).exists())
        self.assertFalse(Booking.objects.exists())
        self.assertTrue(get_user_model().objects.filter(pk=real.pk).exists())


class SeedDemoGuardTest(TestCase):
    @override_settings(DEBUG=False, ENVIRONMENT="staging", ALLOW_DEMO=True)
    def test_refuses_with_debug_off(self):
        with self.assertRaisesMessage(CommandError, "--force-staging"):
            call_command("seed_demo", stdout=StringIO())
        self.assertFalse(get_user_model().objects.exists())

    @override_settings(DEBUG=False, ENVIRONMENT="staging", ALLOW_DEMO=True)
    def test_force_staging_runs(self):
        seed("--force-staging")
        self.assertTrue(Doctor.objects.exists())

    @override_settings(DEBUG=False, ENVIRONMENT="production", ALLOW_DEMO=True)
    def test_never_in_production(self):
        with self.assertRaisesMessage(CommandError, "production"):
            call_command("seed_demo", "--force-staging", stdout=StringIO())


class DemoProductsVisibilityTest(TestCase):
    def test_setting(self):
        from django.conf import settings
        self.assertIsInstance(settings.SHOW_DEMO_PRODUCTS, bool)

    @override_settings(SHOW_DEMO_PRODUCTS=False, DEBUG=True)
    def test_product_link_follows_the_setting_not_debug(self):
        product = Product.objects.create(ingredient_key="niacinamide", name="[DEMO] Test", buy_link="https://www.daraz.com.bd/x",
                                         is_demo=True)
        self.assertEqual(self.client.get(f"/go/{product.pk}/").status_code, 404)
