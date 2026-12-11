"""S8-4 (owner decision 3): DJANGO_ALLOW_DEMO is required, in addition to a staging (or development) site, for demo
products, seed_demo and the demo users including the demo owner. Off by default; never in production."""

from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings

from core.demo import demo_allowed, show_demo_products

PASSWORD = "a-long-test-passphrase-81"


class SwitchTest(SimpleTestCase):
    def test_off_by_default(self):
        self.assertFalse(settings.ALLOW_DEMO)
        self.assertFalse(settings.SHOW_DEMO_PRODUCTS)

    def test_needs_the_flag_and_a_staging_or_development_site(self):
        cases = [
            ({"ALLOW_DEMO": False, "ENVIRONMENT": "staging"}, False),
            ({"ALLOW_DEMO": True, "ENVIRONMENT": "staging"}, True),
            ({"ALLOW_DEMO": True, "ENVIRONMENT": "development"}, True),
            ({"ALLOW_DEMO": True, "ENVIRONMENT": "production"}, False),
        ]
        for values, expected in cases:
            with self.subTest(**values), override_settings(**values):
                self.assertIs(demo_allowed(), expected)

    @override_settings(SHOW_DEMO_PRODUCTS=True, ALLOW_DEMO=False, ENVIRONMENT="staging")
    def test_demo_products_need_the_switch_even_when_shown(self):
        self.assertFalse(show_demo_products())


class SeedCommandsTest(TestCase):
    @override_settings(DEBUG=False, ENVIRONMENT="staging", ALLOW_DEMO=False)
    def test_seed_demo_refuses_on_staging_without_the_flag(self):
        with self.assertRaisesMessage(CommandError, "DJANGO_ALLOW_DEMO"):
            call_command("seed_demo", "--force-staging", stdout=StringIO())
        self.assertFalse(get_user_model().objects.exists())

    @override_settings(DEBUG=True, ENVIRONMENT="development", ALLOW_DEMO=False)
    def test_seed_demo_products_refuses_without_the_flag(self):
        with self.assertRaisesMessage(CommandError, "DJANGO_ALLOW_DEMO"):
            call_command("seed_demo_products", stdout=StringIO())

    @override_settings(DEBUG=True, ENVIRONMENT="development", ALLOW_DEMO=False)
    def test_clear_still_works_without_the_flag(self):
        call_command("seed_demo", "--clear", stdout=StringIO())


class DemoAccountsTest(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(first_name="Owner", last_name="Demo", email="demo_owner@demo.example.com",
                                                    username="demo_owner", phone_number="01900000004", password=PASSWORD)
        self.owner.is_staff = self.owner.is_superuser = True
        self.owner.save()

    @override_settings(ALLOW_DEMO=False, ENVIRONMENT="staging")
    def test_the_demo_owner_cannot_sign_in_with_the_switch_off(self):
        self.assertFalse(self.client.login(username=self.owner.email, password=PASSWORD))

    @override_settings(ALLOW_DEMO=True, ENVIRONMENT="staging")
    def test_the_demo_owner_signs_in_with_the_switch_on(self):
        self.assertTrue(self.client.login(username=self.owner.email, password=PASSWORD))

    def test_a_demo_session_ends_when_the_switch_goes_off(self):
        with override_settings(ALLOW_DEMO=True, ENVIRONMENT="staging"):
            self.client.login(username=self.owner.email, password=PASSWORD)
            self.assertEqual(self.client.get("/admin/").status_code, 200)
        with override_settings(ALLOW_DEMO=False, ENVIRONMENT="staging"):
            self.assertEqual(self.client.get("/admin/").status_code, 302)        # back to the login page

    @override_settings(ALLOW_DEMO=True, ENVIRONMENT="production")
    def test_never_in_production(self):
        self.assertFalse(self.client.login(username=self.owner.email, password=PASSWORD))

    @override_settings(ALLOW_DEMO=False, ENVIRONMENT="staging")
    def test_real_accounts_are_untouched(self):
        get_user_model().objects.create_user(first_name="R", last_name="U", email="real@example.test", username="real",
                                             phone_number="01900000099", password=PASSWORD)
        self.assertTrue(self.client.login(username="real@example.test", password=PASSWORD))
