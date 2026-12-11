"""S8-3 (owner decision 2): the admin on a secret path from DJANGO_ADMIN_URL, and no registration enumeration."""

import importlib
import os
import subprocess
import sys
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.checks import run_checks
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import clear_url_caches, reverse

from doctor.tests.helpers import make_user

User = get_user_model()
PASSWORD = "a-long-test-passphrase-81"


def settings_with(value):
    """Import a fresh core.settings with DJANGO_ADMIN_URL set (in a child process, so this process keeps its settings)."""
    code = "from core import settings as s; print(s.ADMIN_URL)"
    env = {**os.environ, "DJANGO_ADMIN_URL": value, "DJANGO_DEBUG": "1"}
    return subprocess.run([sys.executable, "-c", code], cwd=settings.BASE_DIR, env=env, capture_output=True, text=True)


class AdminUrlSettingTest(SimpleTestCase):
    def test_default_and_custom_paths(self):
        self.assertEqual(settings_with("").stdout.strip(), "admin/")
        self.assertEqual(settings_with("/office-7f3k2q/").stdout.strip(), "office-7f3k2q/")

    def test_a_bad_path_refuses_to_start(self):
        for bad in ("a b", "../x", "x" * 80, "ad"):
            with self.subTest(bad=bad):
                result = settings_with(bad)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("DJANGO_ADMIN_URL", result.stderr)


class SecretAdminPathTest(TestCase):
    def setUp(self):
        self.override = override_settings(ADMIN_URL="office-7f3k2q/")
        self.override.enable()
        self.addCleanup(self._restore)
        self._reload_urls()

    @staticmethod
    def _reload_urls():
        clear_url_caches()
        import core.urls
        importlib.reload(core.urls)

    def _restore(self):
        self.override.disable()
        self._reload_urls()

    def test_admin_moves_and_the_old_path_is_gone(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        response = self.client.get("/office-7f3k2q/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/office-7f3k2q/login/", response["Location"])

    def test_the_secret_path_is_exempt_from_the_csp_and_not_in_robots(self):
        from core.csp import exempt_prefixes

        self.assertIn("/office-7f3k2q/", exempt_prefixes())
        self.assertNotIn("office-7f3k2q", self.client.get("/robots.txt").content.decode())


class AdminUrlDeployCheckTest(SimpleTestCase):
    def ids(self):
        return {m.id for m in run_checks(include_deployment_checks=True)}

    @override_settings(ADMIN_URL="admin/")
    def test_the_default_path_warns(self):
        self.assertIn("doctor.W005", self.ids())

    @override_settings(ADMIN_URL="office-7f3k2q/")
    def test_a_secret_path_does_not_warn(self):
        self.assertNotIn("doctor.W005", self.ids())


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "s8-3"}},
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class NoRegistrationEnumerationTest(TestCase):
    def setUp(self):
        cache.clear()

    def register(self, email, phone, username):
        return self.client.post(reverse("register"), {
            "first_name": "R", "last_name": "N", "username": username, "email": email, "phone_number": phone,
            "password": PASSWORD, "password_confirm": PASSWORD}, follow=True)

    def visible(self, response):
        return [str(m) for m in response.context["messages"]], response.redirect_chain

    def test_a_taken_email_answers_exactly_like_a_new_one(self):
        existing = make_user(901)
        new = self.visible(self.register("brand-new-s83@example.test", "01911111111", "s83new"))
        taken = self.visible(self.register(existing.email, "01911111112", "s83taken"))
        self.assertEqual(new, taken)
        self.assertEqual(User.objects.filter(email=existing.email).count(), 1)
        self.assertFalse(User.objects.filter(username="s83taken").exists())

    def test_the_email_owner_is_told_instead(self):
        existing = make_user(902)
        self.register(existing.email, "01911111113", "s83owner")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [existing.email])
        self.assertIn("already have an account", mail.outbox[0].body)

    def test_a_case_variant_of_a_taken_email_makes_no_second_account(self):
        existing = make_user(903)
        self.register(existing.email.upper(), "01911111114", "s83case")
        self.assertEqual(User.objects.filter(email__iexact=existing.email).count(), 1)

    def test_a_new_email_is_stored_in_lower_case(self):
        self.register("Mixed.Case-S83@Example.TEST", "01911111116", "s83lower")
        self.assertEqual(User.objects.get(username="s83lower").email, "mixed.case-s83@example.test")

    def test_a_taken_phone_is_left_off_not_reported(self):
        existing = make_user(904)
        response = self.register("phone-clash-s83@example.test", existing.phone_number, "s83phone")
        self.assertNotIn("Phone", " ".join(self.visible(response)[0]))
        user = User.objects.get(username="s83phone")
        self.assertIsNone(user.phone_number)

    def test_a_mail_failure_never_changes_the_answer(self):
        existing = make_user(905)
        with mock.patch("django.core.mail.send_mail", side_effect=OSError("smtp down")):
            response = self.register(existing.email, "01911111115", "s83mail")
        self.assertEqual(response.redirect_chain[-1][0], reverse("login"))
