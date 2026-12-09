"""
S-11 (Sprint 3 decision 5): profiles saved before consent existed ask for
consent on the next visit and aren't used until then.
S-12 (decision 8): anonymous web results are rate-limited per IP; the privacy
text says anonymous results are kept for 90 days.
"""

import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from django.utils.html import escape
from rest_framework.authtoken.models import Token

from skin.models import UserSkinProfile
from skin.throttles import AnonymousSaveThrottle
from skin.views import ANON_NOT_SAVED_NOTE, CONSENT_VERSION

from .helpers import SeededTestCase, qd, with_consent

ANSWERS = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
               experience="basic", age_group="adult_20_27", concerns=["acne"])
RAW = {k: (v if isinstance(v, list) else [v]) for k, v in ANSWERS.items()}


def _user(email="old@example.com"):
    return get_user_model().objects.create_user(first_name="Test", last_name="User", email=email, username=email.split("@")[0],
                                                phone_number="0170000%04d" % len(email), password="a-Strong-pass-123")


class LegacyProfileConsentTest(SeededTestCase):
    def setUp(self):
        self.user = _user()
        self.profile = UserSkinProfile.objects.create(
            linked_user=self.user, skin_type="Combination", top_concerns="acne", raw_input=RAW)
        self.client.force_login(self.user)

    def test_legacy_profile_has_no_consent(self):
        self.assertFalse(self.profile.has_consent)

    def test_dashboard_asks_for_consent_and_hides_the_snapshot(self):
        html = self.client.get(reverse("dashboard")).content.decode()
        self.assertIn('data-testid="consent-needed"', html)
        self.assertNotIn("Your Skin Snapshot", html)

    def test_my_routine_does_not_use_old_answers(self):
        response = self.client.get(reverse("my_routine"))
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_agreeing_stamps_consent_and_shows_routine(self):
        response = self.client.post(reverse("skin_consent"), {"consent": "yes"})
        self.assertRedirects(response, reverse("my_routine"), fetch_redirect_response=False)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.has_consent)
        self.assertEqual(self.profile.consent_version, CONSENT_VERSION)
        self.assertEqual(self.client.get(reverse("my_routine")).status_code, 200)

    def test_without_the_box_nothing_changes(self):
        self.client.post(reverse("skin_consent"), {})
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.has_consent)

    def test_consent_is_post_only(self):
        self.assertEqual(self.client.get(reverse("skin_consent")).status_code, 405)

    def test_api_profile_reports_consent_required(self):
        token = Token.objects.create(user=self.user)
        auth = {"HTTP_AUTHORIZATION": f"Token {token.key}"}
        self.client.logout()
        body = self.client.get(reverse("api_me_profile"), **auth).json()
        self.assertTrue(body["consent_required"])
        self.assertIsNone(body["profile"])
        self.assertIsNone(body["routine"])
        bad = self.client.post(reverse("api_me_profile_consent"), json.dumps({"consent": "yes"}),
                               content_type="application/json", **auth)
        self.assertEqual(bad.status_code, 400)
        ok = self.client.post(reverse("api_me_profile_consent"), json.dumps({"consent": True}),
                              content_type="application/json", **auth)
        self.assertEqual(ok.json(), {"updated": 1})
        body = self.client.get(reverse("api_me_profile"), **auth).json()
        self.assertFalse(body["consent_required"])
        self.assertIsNotNone(body["routine"])


@mock.patch.object(AnonymousSaveThrottle, "rate", "2/hour", create=True)
class AnonymousSaveLimitTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def _confirm(self, client=None):
        return (client or self.client).post(reverse("confirm_result"), with_consent(qd(**ANSWERS)))

    def test_over_the_limit_the_result_is_shown_but_not_saved(self):
        from django.test import Client
        for _ in range(2):
            self.assertEqual(self._confirm(Client()).status_code, 200)
        self.assertEqual(UserSkinProfile.objects.count(), 2)
        response = self._confirm(Client())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, escape(ANON_NOT_SAVED_NOTE))
        self.assertEqual(UserSkinProfile.objects.count(), 2)

    def test_signed_in_users_are_not_limited(self):
        user = _user("signed@example.com")
        self.client.force_login(user)
        for _ in range(4):
            self._confirm()
        self.assertEqual(UserSkinProfile.objects.filter(linked_user=user).count(), 1)
        self.assertNotContains(self._confirm(), escape(ANON_NOT_SAVED_NOTE))


class PrivacyTextTest(SeededTestCase):
    def test_says_anonymous_results_are_kept_for_90_days(self):
        self.assertContains(self.client.get(reverse("skin_form")), "kept for 90 days")
