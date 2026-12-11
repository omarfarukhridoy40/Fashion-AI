"""
HD-4 (Sprint 7) security pass, site-wide:
- M4: server-error emails to ADMINS printed the POST body and cookies, so a crash on the quiz would mail the answers
  (pregnancy, free text) and the session cookie in plain text.
- L7: signed-in pages were cacheable, so after logging out on a shared phone the back button could show health data.
"""

import sys

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase, override_settings
from django.views.debug import ExceptionReporter


@override_settings(DEBUG=False)
class ErrorReportTest(TestCase):
    def report(self):
        request = RequestFactory().post("/skin/", {"pregnancy": "yes", "plain_text_input": "cystic acne on my jaw"})
        request.COOKIES["sessionid"] = "secret-session-value"
        pregnancy_answer = "yes-local"        # noqa: F841  (a local variable the traceback would print)
        try:
            raise RuntimeError("boom")
        except RuntimeError:
            return ExceptionReporter(request, *sys.exc_info()).get_traceback_text()

    def test_no_answers_cookies_or_locals_in_the_report(self):
        text = self.report()
        self.assertIn("RuntimeError", text)
        for secret in ("cystic acne", "secret-session-value", "yes-local"):
            self.assertNotIn(secret, text)


class SignedInPagesNotCachedTest(TestCase):
    def test_signed_in_html_is_no_store(self):
        user = get_user_model().objects.create_user(username="hd4c", email="hd4c@example.test", password="x-long-pass-99",
                                                    phone_number="01810000099", first_name="H", last_name="C")
        self.client.force_login(user)
        response = self.client.get("/users/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response["Cache-Control"])

    def test_public_pages_keep_their_caching(self):
        response = self.client.get("/")
        self.assertNotIn("no-store", response.get("Cache-Control", ""))
