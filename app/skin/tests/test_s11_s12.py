"""
S-11 (Sprint 3 decision 5): profiles saved before consent existed ask for
consent on the next visit and aren't used until then.
S-12 (decision 8): anonymous web results are rate-limited per IP; the privacy
text says anonymous results are kept for 90 days.
"""

import itertools
import json
from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.conf import settings
from django.test import Client, override_settings
from django.urls import reverse
from django.utils.html import escape
from django.utils import timezone
from rest_framework.authtoken.models import Token

from skin.models import UserSkinProfile
from skin.throttles import AnonymousSaveThrottle
from skin.views import ANON_NOT_SAVED_NOTE, DASHBOARD_CONSENT_VERSION, stamp_consent

from .helpers import SeededTestCase, qd, with_consent

ANSWERS = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
               experience="basic", age_group="adult_20_27", concerns=["acne"])
RAW = {k: (v if isinstance(v, list) else [v]) for k, v in ANSWERS.items()}


_PHONES = itertools.count(1)


def _user(email="old@example.com"):
    return get_user_model().objects.create_user(first_name="Test", last_name="User", email=email, username=email.split("@")[0],
                                                phone_number="0170000%04d" % next(_PHONES), password="a-Strong-pass-123")


# SEC-1 LOW-1 (F1): the dashboard box now sends the version of the text it shows, and the server stamps nothing without it.
# These tests posted {"consent": "yes"}: without the version, the "agree" test would fail and the "another user" test would
# pass without checking anything (no stamp at all). Same meaning, the body the page now sends.
DASHBOARD_BOX = {"consent": "yes", "consent_version": DASHBOARD_CONSENT_VERSION}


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
        response = self.client.post(reverse("skin_consent"), DASHBOARD_BOX)
        self.assertRedirects(response, reverse("my_routine"), fetch_redirect_response=False)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.has_consent)
        # S8-7 healthcare review L8: the dashboard box has its own wording, so its own version.
        self.assertEqual(self.profile.consent_version, DASHBOARD_CONSENT_VERSION)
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
        # SEC-1: the client names the consent text version it showed (sent {"consent": true} alone before SEC-1).
        ok = self.client.post(reverse("api_me_profile_consent"), json.dumps({"consent": True, "consent_version": DASHBOARD_CONSENT_VERSION}),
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


class ConsentScopeTest(SeededTestCase):
    """django review M3/M4/L1: only this user's rows that lack consent change; the views need a login and CSRF."""

    def setUp(self):
        self.user = _user()
        self.mine = UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", raw_input=RAW)
        self.other = UserSkinProfile.objects.create(linked_user=_user("other@example.com"), skin_type="Dry", raw_input=RAW)

    def test_another_users_legacy_profile_is_untouched(self):
        self.client.force_login(self.user)
        self.client.post(reverse("skin_consent"), DASHBOARD_BOX)
        self.other.refresh_from_db()
        self.assertFalse(self.other.has_consent)

    def test_an_existing_consent_is_kept(self):
        earlier = timezone.now() - timedelta(days=30)
        UserSkinProfile.objects.filter(pk=self.mine.pk).update(consent_version="2026-12", consent_given_at=earlier)
        self.assertEqual(stamp_consent(self.user), 0)
        self.mine.refresh_from_db()
        self.assertEqual((self.mine.consent_version, self.mine.consent_given_at), ("2026-12", earlier))

    def test_a_version_without_a_date_is_stamped(self):
        UserSkinProfile.objects.filter(pk=self.mine.pk).update(consent_version="old")
        self.assertEqual(stamp_consent(self.user), 1)
        self.mine.refresh_from_db()
        self.assertTrue(self.mine.has_consent)

    def test_second_api_post_updates_nothing(self):
        auth = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=self.user).key}"}
        url = reverse("api_me_profile_consent")
        body = json.dumps({"consent": True, "consent_version": DASHBOARD_CONSENT_VERSION})     # SEC-1: was {"consent": True}
        self.assertEqual(self.client.post(url, body, content_type="application/json", **auth).json(), {"updated": 1})
        self.assertEqual(self.client.post(url, body, content_type="application/json", **auth).json(), {"updated": 0})

    def test_anonymous_cannot_give_consent(self):
        web = self.client.post(reverse("skin_consent"), DASHBOARD_BOX)
        self.assertEqual(web.status_code, 302)
        self.assertIn(reverse("login"), web["Location"])
        api = self.client.post(reverse("api_me_profile_consent"), json.dumps({"consent": True}), content_type="application/json")
        self.assertEqual(api.status_code, 401)

    def test_web_consent_needs_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("skin_consent"), DASHBOARD_BOX).status_code, 403)

    def test_routine_is_not_started_without_consent(self):
        self.client.force_login(self.user)
        self.client.post(reverse("start_routine"))
        self.mine.refresh_from_db()
        self.assertIsNone(self.mine.routine_start_date)

    def test_delete_is_allowed_without_consent(self):
        auth = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=self.user).key}"}
        self.assertEqual(self.client.delete(reverse("api_me_profile"), **auth).status_code, 200)
        self.assertFalse(UserSkinProfile.objects.filter(pk=self.mine.pk).exists())


@mock.patch.object(AnonymousSaveThrottle, "rate", "1/hour", create=True)
@override_settings(REST_FRAMEWORK=dict(settings.REST_FRAMEWORK, NUM_PROXIES=1))
class AnonymousLimitBehindProxyTest(SeededTestCase):
    """django review M2: behind one proxy the limit keys on the client address in X-Forwarded-For."""

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def _confirm(self, client_ip):
        return Client().post(reverse("confirm_result"), with_consent(qd(**ANSWERS)), HTTP_X_FORWARDED_FOR=client_ip)  # Render appends the client address last

    def test_each_client_address_has_its_own_limit(self):
        self._confirm("203.0.113.5")
        self._confirm("203.0.113.6")
        self.assertEqual(UserSkinProfile.objects.count(), 2)
        self._confirm("203.0.113.5")
        self.assertEqual(UserSkinProfile.objects.count(), 2)


class PrivacyTextTest(SeededTestCase):
    def test_says_anonymous_results_are_kept_for_90_days(self):
        # S8-7 (owner decision 8) rewrote the consent: logged-out answers now lose their link after 90 days
        # (anonymised, not deleted). The 90-day promise stays; only its wording changed.
        self.assertContains(self.client.get(reverse("skin_form")), "lose any link to me after 90 days")
