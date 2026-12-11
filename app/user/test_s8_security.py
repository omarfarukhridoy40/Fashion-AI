"""
Sprint 8 security-reviewer follow-up (11 December 2026): M1 a Render production deploy refuses to start without a
secret admin path; M2 one 'someone tried to sign up' email per address a day; L3 a failed anonymised copy logs no data.
"""

import os
import subprocess
import sys
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase

from skin.tests.helpers import SeededTestCase
from skin.tests.test_s8_7 import make_profile, make_user

from .views import _tell_owner_of_signup_attempt


def import_settings(**env):
    base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_ADMIN_URL")}
    base.update({"DJANGO_DEBUG": "0", "DJANGO_ENVIRONMENT": "production", "RENDER": "true",
                 "DJANGO_SECRET_KEY": "x" * 50 + "-strong-test-key", "DJANGO_ALLOWED_HOSTS": "example.com"})
    base.update(env)
    return subprocess.run([sys.executable, "-c", "import core.settings"], env=base, capture_output=True, text=True, cwd=".")


class AdminUrlRequiredTest(SimpleTestCase):
    def test_m1_render_production_without_an_admin_path_does_not_start(self):
        for value in (None, "admin", "adm"):
            env = {} if value is None else {"DJANGO_ADMIN_URL": value}
            run = import_settings(**env)
            self.assertNotEqual(run.returncode, 0, value)
            self.assertIn("DJANGO_ADMIN_URL", run.stderr, value)

    def test_m1_a_long_secret_path_starts(self):
        run = import_settings(DJANGO_ADMIN_URL="office-7f3k2q9x")
        self.assertEqual(run.returncode, 0, run.stderr[-500:])


class SignupNoticeCooldownTest(TestCase):
    def setUp(self):
        cache.clear()

    def test_m2_one_notice_per_address_a_day(self):
        for _attempt in range(3):
            _tell_owner_of_signup_attempt("victim@example.com")
        _tell_owner_of_signup_attempt("other@example.com")
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ["other@example.com", "victim@example.com"])


class AnonymisedCopyLogTest(SeededTestCase):
    def test_l3_the_log_has_no_row_data(self):
        profile = make_profile(user=make_user())
        with mock.patch("skin.anonymise.anonymised_fields", side_effect=RuntimeError("Failing row contains (oily, acne)")), \
                self.assertLogs("skin.anonymise", level="ERROR") as logs:
            profile.delete()
        joined = "\n".join(logs.output)
        self.assertNotIn("Failing row", joined)
        self.assertIn("RuntimeError", joined)
