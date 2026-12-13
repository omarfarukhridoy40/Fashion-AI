"""API-1: one test class per endpoint under /api/v1/."""

import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from django.urls import Resolver404, resolve
from drf_spectacular.generators import SchemaGenerator
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from api.serializers import CONCERN_CHOICES, QUIZ_CHOICES, jsonable
from skin.camera import MEASUREMENT_VERSION
from skin.goals import get_goal_choices
from skin.models import Product, UserSkinProfile
from skin.tests.helpers import SeededTestCase, qd
from skin.views import CONSENT_VERSION, _run_full_analysis

ANALYZE = "/api/v1/skin/analyze/"
# SEC-1: a signed-in save must name the consent text version the client showed (api.tests.test_sec1); the tests
# below that save signed in send the current one (they sent no version before SEC-1).
CAMERA = "/api/v1/skin/camera/"
PROFILE = "/api/v1/me/profile/"
TOKEN = "/api/v1/auth/token/"

ANSWERS = {
    "after_wash": "oily",
    "after_hours": "very_oily",
    "pores": "very_visible",
    "reaction": "fine",
    "concerns": ["acne", "pigmentation"],
    "consent": True,
}


def make_user(email="api@example.com", password="Str0ng-pass-123", username="apiuser", phone="01700000001"):
    return get_user_model().objects.create_user(
        first_name="Api", last_name="User", email=email, username=username, phone_number=phone, password=password,
    )


def camera_payload(**overrides):
    payload = {
        "version": MEASUREMENT_VERSION,
        "measurements": {
            "tzone_shine_fraction": 0.08, "tzone_l_mean": 60.0, "tzone_a_mean": 12.0,
            "cheek_l_mean": 62.0, "cheek_a_mean": 13.0, "cheek_l_std": 3.0, "under_eye_l_mean": 58.0,
        },
        "quality": {"brightness": 140.0, "sharpness": 300.0, "yaw": 2.0, "pitch": -3.0, "roll": 1.0, "face_width_ratio": 0.5},
    }
    for key, value in overrides.items():
        section, _, field = key.partition("__")
        payload[section][field] = value
    return payload


class ApiTestCase(SeededTestCase):
    def setUp(self):
        cache.clear()  # throttle counters live in the cache
        self.client = APIClient()


class TokenEndpointTests(ApiTestCase):
    def test_right_password_returns_a_token_that_authenticates(self):
        user = make_user()
        response = self.client.post(TOKEN, {"email": "api@example.com", "password": "Str0ng-pass-123"}, format="json")
        self.assertEqual(response.status_code, 200)
        key = response.json()["token"]
        self.assertEqual(Token.objects.get(user=user).key, key)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {key}")
        self.assertEqual(self.client.get(PROFILE).status_code, 404)  # authenticated, no profile yet

    def test_wrong_password_and_unknown_email_get_the_same_answer(self):
        make_user()
        wrong = self.client.post(TOKEN, {"email": "api@example.com", "password": "nope"}, format="json")
        unknown = self.client.post(TOKEN, {"email": "nobody@example.com", "password": "nope"}, format="json")
        self.assertEqual(wrong.status_code, 400)
        self.assertEqual(wrong.json(), unknown.json())
        self.assertFalse(Token.objects.exists())

    def test_inactive_user_gets_no_token(self):
        user = make_user()
        user.is_active = False
        user.save()
        response = self.client.post(TOKEN, {"email": "api@example.com", "password": "Str0ng-pass-123"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_delete_revokes_the_token(self):
        user = make_user()
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(self.client.delete(TOKEN).status_code, 204)
        self.assertFalse(Token.objects.filter(user=user).exists())
        self.assertEqual(self.client.get(PROFILE).status_code, 401)

    def test_delete_needs_authentication(self):
        self.assertEqual(self.client.delete(TOKEN).status_code, 401)

    def test_bad_token_is_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION="Token not-a-real-token")
        self.assertEqual(self.client.get(PROFILE).status_code, 401)

    def test_token_endpoint_is_throttled(self):
        make_user()
        limit = int(settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["auth"].split("/")[0])
        codes = [  # a new email each time, so only the per-address limit applies
            self.client.post(TOKEN, {"email": f"guess{i}@example.com", "password": "nope"}, format="json").status_code
            for i in range(limit + 1)
        ]
        self.assertEqual(codes[-1], 429)
        self.assertNotIn(429, codes[:limit])


class AnalyzeEndpointTests(ApiTestCase):
    def test_answers_in_full_result_out(self):
        response = self.client.post(ANALYZE, ANSWERS, format="json")
        self.assertEqual(response.status_code, 200, response.content)
        body = response.json()
        self.assertFalse(body["saved"])
        result = body["result"]
        for key in ("skin_type", "skin_states", "top_concerns", "recommendation", "confidence", "product_matches",
                    "three_phase_plan", "masks", "goal_roadmap", "pregnancy_filter"):
            self.assertIn(key, result)
        self.assertEqual(result["skin_type"], "Oily")

    def test_same_result_as_the_web_form(self):
        web = jsonable(_run_full_analysis(qd(after_wash="oily", after_hours="very_oily", pores="very_visible",
                                             reaction="fine", concerns=["acne", "pigmentation"], consent="yes")))
        api = self.client.post(ANALYZE, ANSWERS, format="json").json()["result"]
        self.assertEqual(api, web)

    def test_every_selected_concern_reaches_the_engine(self):
        one = self.client.post(ANALYZE, dict(ANSWERS, concerns=["dryness"]), format="json").json()["result"]
        three = self.client.post(ANALYZE, dict(ANSWERS, concerns=["dryness", "sensitivity", "pigmentation"]), format="json").json()["result"]
        web = jsonable(_run_full_analysis(qd(after_wash="oily", after_hours="very_oily", pores="very_visible", reaction="fine",
                                             concerns=["dryness", "sensitivity", "pigmentation"], consent="yes")))
        self.assertEqual(three, web)
        self.assertNotEqual(one, three)

    def test_multiple_goals_are_kept(self):
        goals = [g["key"] for g in get_goal_choices()][:2]
        self.assertEqual(len(goals), 2)
        response = self.client.post(ANALYZE, dict(ANSWERS, skin_goals=goals), format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["selected_goals"], goals)

    def test_consent_is_required(self):
        for consent in (False, None):
            data = dict(ANSWERS)
            if consent is None:
                data.pop("consent")
            else:
                data["consent"] = consent
            response = self.client.post(ANALYZE, data, format="json")
            self.assertEqual(response.status_code, 400)
            self.assertIn("consent", response.json())

    def test_unknown_option_is_rejected(self):
        response = self.client.post(ANALYZE, dict(ANSWERS, after_wash="greasy"), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("after_wash", response.json())

    def test_required_answers(self):
        data = dict(ANSWERS)
        data.pop("after_hours")
        self.assertEqual(self.client.post(ANALYZE, data, format="json").status_code, 400)

    def test_unknown_goal_long_text_and_long_lists_are_rejected(self):
        self.assertEqual(self.client.post(ANALYZE, dict(ANSWERS, skin_goals=["fly"]), format="json").status_code, 400)
        self.assertEqual(self.client.post(ANALYZE, dict(ANSWERS, plain_text_input="x" * 1001), format="json").status_code, 400)
        self.assertEqual(self.client.post(ANALYZE, dict(ANSWERS, concerns=["acne"] * 13), format="json").status_code, 400)

    def test_form_data_is_refused(self):
        response = self.client.post(ANALYZE, {"after_wash": "oily", "after_hours": "dry", "consent": "true"})
        self.assertEqual(response.status_code, 415)

    def test_pregnancy_text_switches_the_filter_on(self):
        response = self.client.post(ANALYZE, dict(ANSWERS, plain_text_input="I am pregnant"), format="json")
        self.assertTrue(response.json()["result"]["pregnancy_filter"])

    def test_products_are_plain_json(self):
        Product.objects.create(ingredient_key="niacinamide", name="Test Niacinamide 10%", note="Cheap", budget_tier="low")
        result = self.client.post(ANALYZE, ANSWERS, format="json").json()["result"]
        products = [p for m in result["product_matches"] for p in m["products"]]
        product = next(p for p in products if p["name"] == "Test Niacinamide 10%")
        # L-4 + P-1 (Sprint 6) adds the catalogue fields; clients open go_url (logged redirect), not buy_link.
        self.assertEqual(set(product), {"id", "name", "note", "buy_link", "go_url", "shop", "price_bdt", "budget_tier",
                                        "sensitivity_safe", "pregnancy_safe", "is_demo"})

    def test_anonymous_save_stores_nothing(self):
        response = self.client.post(ANALYZE, dict(ANSWERS, save=True), format="json")
        self.assertFalse(response.json()["saved"])
        self.assertFalse(UserSkinProfile.objects.exists())

    def test_signed_in_save_stores_profile_with_consent(self):
        user = make_user()
        self.client.force_authenticate(user)
        response = self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=CONSENT_VERSION), format="json")
        self.assertTrue(response.json()["saved"])
        profile = UserSkinProfile.objects.get(linked_user=user)
        self.assertEqual(profile.raw_input["concerns"], ["acne", "pigmentation"])
        self.assertEqual(profile.raw_input["after_wash"], ["oily"])
        self.assertNotIn("save", profile.raw_input)
        self.assertTrue(profile.consent_version)
        self.assertIsNotNone(profile.consent_given_at)

    def test_signed_in_without_save_stores_nothing(self):
        self.client.force_authenticate(make_user())
        self.client.post(ANALYZE, ANSWERS, format="json")
        self.assertFalse(UserSkinProfile.objects.exists())

    def test_choices_match_the_web_form(self):
        html = (Path(settings.BASE_DIR) / "templates" / "skin_profile" / "skin_form.html").read_text(encoding="utf-8")
        form = {}
        for name, value in re.findall(r'name="([a-z_]+)"[^>]*value="([a-z_0-9]+)"', html):
            form.setdefault(name, set()).add(value)
        for field, choices in QUIZ_CHOICES.items():
            self.assertEqual(set(choices), form[field], field)
        self.assertEqual(set(CONCERN_CHOICES), form["concerns"])


class ProfileEndpointTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user()
        self.client.force_authenticate(self.user)

    def test_needs_authentication(self):
        anonymous = APIClient()
        self.assertEqual(anonymous.get(PROFILE).status_code, 401)
        self.assertEqual(anonymous.delete(PROFILE).status_code, 401)

    def test_no_profile_is_404(self):
        self.assertEqual(self.client.get(PROFILE).status_code, 404)

    def test_profile_and_regenerated_routine(self):
        self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=CONSENT_VERSION), format="json")
        fresh = self.client.post(ANALYZE, ANSWERS, format="json").json()["result"]
        body = self.client.get(PROFILE).json()
        self.assertEqual(body["profile"]["skin_type"], "Oily")
        self.assertEqual(body["profile"]["top_concerns"], fresh["top_concerns"])
        self.assertEqual(body["routine"]["recommendation"], fresh["recommendation"])

    def test_unusable_raw_input_gives_null_routine(self):
        UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", raw_input={"junk": ["1"]})
        self.assertIsNone(self.client.get(PROFILE).json()["routine"])

    def test_only_my_profile(self):
        other = make_user(email="other@example.com", username="other", phone="01700000002")
        UserSkinProfile.objects.create(linked_user=other, skin_type="Dry", raw_input={})
        self.assertEqual(self.client.get(PROFILE).status_code, 404)
        self.assertEqual(self.client.delete(PROFILE).json(), {"deleted": 0, "fashion_deleted": 0, "doctor_deleted": 0, "growth_deleted": 0,
                                                              "camera_scans_deleted": 0, "shelf_deleted": 0})
        # Sprint 4 H1 added fashion_deleted, DR-2 doctor_deleted, GR-2 growth_deleted (the Glow Challenge and its photos),
        # DF-1 camera_scans_deleted (the camera scan numbers), F1 shelf_deleted (My Shelf)
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=other).exists())

    def test_delete_my_data(self):
        self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=CONSENT_VERSION), format="json")
        self.assertEqual(self.client.delete(PROFILE).json(), {"deleted": 1, "fashion_deleted": 0, "doctor_deleted": 0, "growth_deleted": 0,
                                                              "camera_scans_deleted": 0, "shelf_deleted": 0})   # DF-1, F1 added
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=self.user).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())

    def test_token_auth_works_for_profile(self):
        token = Token.objects.create(user=self.user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(client.get(PROFILE).status_code, 404)


class CameraEndpointTests(ApiTestCase):
    def test_numbers_in_bands_out(self):
        response = self.client.post(CAMERA, camera_payload(), format="json")
        self.assertEqual(response.status_code, 200, response.content)
        body = response.json()
        self.assertTrue(body["quality_ok"])
        self.assertEqual(body["form_fields"]["camera_oiliness"], "marked")
        # FA-2: camera_skin_depth prefills the Fashion palette.
        expected = {"camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone", "camera_skin_depth"}
        self.assertEqual(set(body["form_fields"]), expected)

    def test_out_of_range_is_rejected(self):
        response = self.client.post(CAMERA, camera_payload(measurements__tzone_shine_fraction=1.5), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("measurements.tzone_shine_fraction", response.json())

    def test_missing_unknown_and_non_numbers_are_rejected(self):
        payload = camera_payload(measurements__cheek_l_std="3", quality__extra=1.0)
        del payload["measurements"]["under_eye_l_mean"]
        errors = self.client.post(CAMERA, payload, format="json").json()
        self.assertIn("measurements.cheek_l_std", errors)
        self.assertIn("measurements.under_eye_l_mean", errors)
        self.assertIn("quality.extra", errors)

    def test_photo_wrong_version_or_non_object_is_rejected(self):
        payload = camera_payload()
        payload["photo"] = "data:image/jpeg;base64,AAAA"
        self.assertEqual(self.client.post(CAMERA, payload, format="json").status_code, 400)
        self.assertEqual(self.client.post(CAMERA, dict(camera_payload(), version="old"), format="json").status_code, 400)
        self.assertEqual(self.client.post(CAMERA, [1, 2], format="json").status_code, 400)

    def test_quality_gate(self):
        body = self.client.post(CAMERA, camera_payload(quality__brightness=30.0, quality__yaw=30.0), format="json").json()
        self.assertFalse(body["quality_ok"])
        self.assertEqual(body["problems"], ["too_dark", "angled"])
        self.assertEqual(body["signals"], {})
        self.assertEqual(len(body["messages"]), 2)

    def test_nothing_is_stored(self):
        self.client.post(CAMERA, camera_payload(), format="json")
        self.assertFalse(UserSkinProfile.objects.exists())


class SchemaTests(ApiTestCase):
    def test_openapi_schema_lists_every_endpoint(self):
        paths = SchemaGenerator().get_schema(request=None, public=True)["paths"]
        for path in (ANALYZE, CAMERA, PROFILE, TOKEN):
            self.assertIn(path, paths)

    def test_docs_are_served_only_when_enabled(self):
        try:
            resolve("/api/v1/schema/")
            served = True
        except Resolver404:
            served = False
        self.assertEqual(served, settings.API_DOCS_ENABLED)


def _rest_framework(**changes):
    return dict(settings.REST_FRAMEWORK, **changes)


class SecurityReviewTests(ApiTestCase):
    """Findings from the API-1 security and Django reviews."""

    def test_spoofed_forwarded_for_does_not_reset_the_throttle_behind_one_proxy(self):
        make_user()
        limit = int(settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["auth"].split("/")[0])
        with override_settings(REST_FRAMEWORK=_rest_framework(NUM_PROXIES=1)):
            codes = [
                self.client.post(TOKEN, {"email": f"x{i}@example.com", "password": "nope"}, format="json",
                                 HTTP_X_FORWARDED_FOR=f"10.9.{i}.1, 203.0.113.7").status_code
                for i in range(limit + 1)
            ]
        self.assertEqual(codes[-1], 429)

    def test_one_email_is_limited_whatever_the_address(self):
        make_user()
        codes = [
            self.client.post(TOKEN, {"email": "API@example.com", "password": "nope"}, format="json",
                             HTTP_X_FORWARDED_FOR=f"10.8.{i}.1").status_code
            for i in range(6)
        ]
        self.assertEqual(codes[:5], [400] * 5)
        self.assertEqual(codes[5], 429)

    def test_password_change_revokes_the_token(self):
        user = make_user()
        token = Token.objects.create(user=user)
        user.set_password("An0ther-pass-456")
        user.save()
        self.assertFalse(Token.objects.filter(key=token.key).exists())
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(self.client.get(PROFILE).status_code, 401)

    def test_other_saves_keep_the_token(self):
        user = make_user()
        token = Token.objects.create(user=user)
        user.first_name = "Changed"
        user.save()
        self.assertTrue(Token.objects.filter(key=token.key).exists())

    def test_huge_body_is_refused(self):
        body = '{"after_wash": "oily", "plain_text_input": "' + "x" * 70000 + '"}'
        response = self.client.generic("POST", ANALYZE, body, content_type="application/json")
        self.assertEqual(response.status_code, 413)

    def test_deeply_nested_json_is_a_400(self):
        body = "[" * 100000 + "]" * 100000
        response = self.client.generic("POST", CAMERA, body[:60000], content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_huge_integer_in_camera_payload_is_a_400(self):
        response = self.client.generic("POST", CAMERA, '{"version": "x", "measurements": {"tzone_l_mean": 1' + "0" * 400
                                       + '}, "quality": {}}', content_type="application/json")
        self.assertEqual(response.status_code, 400)
        payload = camera_payload(measurements__tzone_l_mean=10 ** 400)
        from skin.camera import CameraDataError, analyse_camera_payload
        with self.assertRaises(CameraDataError):
            analyse_camera_payload(payload)

    def test_unknown_field_errors_are_capped(self):
        payload = camera_payload()
        for i in range(100):
            payload["quality"][f"k{i}"] = 1.0
        errors = self.client.post(CAMERA, payload, format="json").json()
        self.assertLessEqual(len(errors), 20)

    def test_repeated_concerns_count_once(self):
        once = self.client.post(ANALYZE, dict(ANSWERS, concerns=["acne"]), format="json").json()["result"]
        many = self.client.post(ANALYZE, dict(ANSWERS, concerns=["acne"] * 12), format="json").json()["result"]
        self.assertEqual(once, many)

    def test_save_through_token_auth(self):
        user = make_user()
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertTrue(self.client.post(ANALYZE, dict(ANSWERS, save=True, consent_version=CONSENT_VERSION), format="json").json()["saved"])
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())

    def test_session_delete_needs_csrf(self):
        user = make_user()
        UserSkinProfile.objects.create(linked_user=user, skin_type="Oily", raw_input={})
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(user)
        self.assertEqual(client.delete(PROFILE).status_code, 403)
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())
