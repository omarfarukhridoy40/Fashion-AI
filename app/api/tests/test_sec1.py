"""
SEC-1 (Sprint 12; OD-1 security review, LOW): the consent API stamps consent only for the text version the client showed.

The client sends `consent_version`, the version of the consent text it showed. The server stamps consent only when that
is the current version; otherwise it answers 400 with the current version (`current_consent_version`) and stores
nothing. skin/analyze/ needs it when it saves (save=true); a version sent without save must still be the current one.
me/profile/consent/ always needs it, and me/profile/ names the version to show while consent is missing.
"""

from django.utils import translation
from drf_spectacular.generators import SchemaGenerator

from api.tests.test_api import ANALYZE, ANSWERS, PROFILE, ApiTestCase, make_user
from skin.models import CameraScan, UserSkinProfile
from skin.tests.test_df1 import payload as camera_scan
from skin.views import CONSENT_VERSION, DASHBOARD_CONSENT_VERSION

CONSENT = "/api/v1/me/profile/consent/"
OLD = "2026-12-4"


class AnalyzeConsentVersionTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user()
        self.client.force_authenticate(self.user)

    def assert_refused(self, response):
        self.assertEqual(response.status_code, 400, response.content)
        body = response.json()
        self.assertEqual(body["current_consent_version"], CONSENT_VERSION)
        self.assertIn("consent_version", body)
        self.assertFalse(UserSkinProfile.objects.exists())
        self.assertFalse(CameraScan.objects.exists())

    def test_a_save_with_the_current_version_is_stamped_with_it(self):
        response = self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=CONSENT_VERSION), format="json")
        self.assertTrue(response.json()["saved"])
        profile = UserSkinProfile.objects.get(linked_user=self.user)
        self.assertEqual(profile.consent_version, CONSENT_VERSION)
        self.assertIsNotNone(profile.consent_given_at)

    def test_a_save_without_a_version_is_refused(self):
        self.assert_refused(self.client.post(ANALYZE, dict(ANSWERS, save=True), format="json"))

    def test_a_save_with_an_old_or_other_version_is_refused(self):
        for version in (OLD, DASHBOARD_CONSENT_VERSION, "", "x" * 300):
            with self.subTest(version=version[:20]):
                self.assert_refused(self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=version), format="json"))

    def test_a_camera_scan_is_not_kept_under_an_old_version(self):
        body = dict(ANSWERS, save=True, consent_version=OLD, camera_oiliness="marked", camera_scan=camera_scan())
        self.assert_refused(self.client.post(ANALYZE, body, format="json"))

    def test_without_save_no_version_is_needed_but_a_wrong_one_is_refused(self):
        response = self.client.post(ANALYZE, ANSWERS, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["saved"])
        self.assert_refused(self.client.post(ANALYZE, dict(ANSWERS, consent_version=OLD), format="json"))

    def test_consent_false_is_still_refused_whatever_the_version(self):
        response = self.client.post(ANALYZE, dict(ANSWERS, consent=False, save=True, consent_version=CONSENT_VERSION), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("consent", response.json())
        self.assertFalse(UserSkinProfile.objects.exists())

    def test_the_refusal_is_in_the_readers_language(self):
        english = self.client.post(ANALYZE, dict(ANSWERS, save=True), format="json").json()["consent_version"]
        bangla = self.client.post(ANALYZE, dict(ANSWERS, save=True), format="json", HTTP_ACCEPT_LANGUAGE="bn").json()["consent_version"]
        translation.deactivate()
        self.assertNotEqual(english, bangla)


class ProfileConsentVersionTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user()
        self.client.force_authenticate(self.user)
        self.profile = UserSkinProfile.objects.create(linked_user=self.user, raw_input={"after_wash": ["oily"]})

    def stamped(self):
        self.profile.refresh_from_db()
        return self.profile.consent_version, self.profile.consent_given_at is not None

    def test_the_profile_names_the_version_to_show(self):
        body = self.client.get(PROFILE).json()
        self.assertTrue(body["consent_required"])
        self.assertEqual(body["consent_version"], DASHBOARD_CONSENT_VERSION)

    def test_the_current_version_is_stamped(self):
        response = self.client.post(CONSENT, {"consent": True, "consent_version": DASHBOARD_CONSENT_VERSION}, format="json")
        self.assertEqual(response.json(), {"updated": 1})
        self.assertEqual(self.stamped(), (DASHBOARD_CONSENT_VERSION, True))

    def test_a_missing_old_or_other_version_is_refused(self):
        for body in ({"consent": True}, {"consent": True, "consent_version": OLD},
                     {"consent": True, "consent_version": CONSENT_VERSION}, {"consent": True, "consent_version": None}):
            with self.subTest(body=body):
                response = self.client.post(CONSENT, body, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["current_consent_version"], DASHBOARD_CONSENT_VERSION)
                self.assertEqual(self.stamped(), ("", False))

    def test_consent_must_still_be_true(self):
        response = self.client.post(CONSENT, {"consent": False, "consent_version": DASHBOARD_CONSENT_VERSION}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.stamped(), ("", False))


class SchemaTest(ApiTestCase):
    def test_both_request_bodies_document_consent_version(self):
        schema = SchemaGenerator().get_schema(request=None, public=True)
        bodies = schema["components"]["schemas"]
        for name in ("AnalyzeRequest", "ProfileConsent"):
            with self.subTest(name=name):
                self.assertIn("consent_version", bodies[name]["properties"])
