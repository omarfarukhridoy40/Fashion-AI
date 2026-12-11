"""
HD-5 (Sprint 7): error, empty and offline states, in English and Bangla.

Before: a missing page, a crash or a refused CSRF check showed Django's plain built-in page (English only, no way back);
an unknown /api/ address or an API crash answered with HTML; there was no offline page.
"""

from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import path

from core import urls as core_urls


def _boom(request):
    raise RuntimeError("boom")


def _denied(request):
    from django.core.exceptions import PermissionDenied
    raise PermissionDenied


urlpatterns = core_urls.urlpatterns + [path("hd5-boom/", _boom), path("hd5-denied/", _denied), path("api/v1/hd5-boom/", _boom)]
handler404 = core_urls.handler404
handler500 = core_urls.handler500
handler403 = core_urls.handler403


def make_user(n=1, **extra):
    return get_user_model().objects.create_user(username=f"hd5u{n}", email=f"hd5-{n}@example.test", password="x-long-pass-99",
                                                phone_number=f"0161{n:07d}", first_name="H", last_name="F", **extra)


@override_settings(ROOT_URLCONF="core.test_hd5")
class FriendlyErrorPagesTest(TestCase):
    def get(self, url, lang="en"):
        self.client.cookies["django_language"] = lang
        return self.client.get(url)

    def test_404_is_friendly_in_both_languages(self):
        for lang, words in (("en", "find that page"), ("bn", "পাতাটি খুঁজে পাওয়া যায়নি")):
            with self.subTest(lang=lang):
                response = self.get("/no-such-page/", lang)
                self.assertContains(response, words, status_code=404)
                self.assertContains(response, f'lang="{lang}"', status_code=404)
                self.assertContains(response, 'href="/"', status_code=404)

    def test_403_is_friendly(self):
        self.assertContains(self.get("/hd5-denied/"), "have access to this page", status_code=403)

    def test_500_is_friendly_and_needs_no_database(self):
        self.client.raise_request_exception = False
        response = self.get("/hd5-boom/", "bn")
        self.assertContains(response, "কিছু একটা ভুল হয়েছে", status_code=500)

    def test_csrf_failure_is_friendly(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        response = client.post("/users/login/", {"email": "a@b.test", "password": "x"})
        self.assertContains(response, "This form has expired", status_code=403)


class TooManyRequestsPageTest(TestCase):
    def setUp(self):
        cache.clear()

    def test_locked_login_is_a_friendly_429(self):
        for _ in range(5):
            self.client.post("/users/login/", {"email": "nobody@example.test", "password": "wrong"})
        response = self.client.post("/users/login/", {"email": "nobody@example.test", "password": "wrong"})
        self.assertContains(response, "Too many attempts", status_code=429)
        self.assertContains(response, "Try again in a few minutes", status_code=429)


@override_settings(ROOT_URLCONF="core.test_hd5")
class ApiErrorsAreJsonTest(TestCase):
    def test_unknown_api_address_is_json_404(self):
        response = self.client.get("/api/v1/no-such-thing/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"detail": "Not found.", "code": "not_found"})

    def test_api_crash_is_json_500(self):
        self.client.raise_request_exception = False
        response = self.client.get("/api/v1/hd5-boom/")
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Something went wrong on our side. Please try again.", "code": "server_error"})

    def test_drf_errors_carry_a_code(self):
        response = self.client.get("/api/v1/me/profile/")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "not_authenticated")
        self.assertIn("detail", response.json())

    def test_throttled_api_answer_is_json_429_with_a_code(self):
        from rest_framework.throttling import ScopedRateThrottle

        with mock.patch.object(ScopedRateThrottle, "allow_request", return_value=False), \
                mock.patch.object(ScopedRateThrottle, "wait", return_value=30):
            response = self.client.post("/api/v1/skin/analyze/", {}, content_type="application/json")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json()["code"], "throttled")


class OfflinePageTest(TestCase):
    def test_offline_page_is_bilingual_and_holds_no_user_data(self):
        self.client.force_login(make_user())
        response = self.client.get("/offline/")
        self.assertContains(response, "You're offline")
        self.assertContains(response, "আপনি অফলাইনে আছেন")
        self.assertNotContains(response, "hd5-1@example.test")
        self.assertNotContains(response, "Logout")

    def test_service_worker_falls_back_to_the_offline_page_for_pages_only(self):
        source = self.client.get("/sw.js").content.decode()
        self.assertIn('var OFFLINE_URL = "/offline/";', source)
        self.assertIn('request.mode === "navigate"', source)
        self.assertIn("caches.match(OFFLINE_URL)", source)


class EmptyStatesTest(TestCase):
    PAGES = ["/", "/skin/", "/users/dashboard/", "/share/", "/challenge/", "/fashion/", "/fashion/profile/", "/fashion/suit/",
             "/fashion/shoes/", "/doctors/", "/bookings/"]

    def test_every_page_answers_for_a_new_user_in_both_languages(self):
        self.client.force_login(make_user())
        for lang in ("en", "bn"):
            self.client.cookies["django_language"] = lang
            for url in self.PAGES:
                with self.subTest(lang=lang, url=url):
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertContains(response, f'lang="{lang}"')

    def test_staff_metrics_with_nothing_counted(self):
        staff = make_user(2)
        staff.is_staff = True
        staff.save()
        self.client.force_login(staff)
        self.assertContains(self.client.get("/staff/metrics/"), "Nothing has been counted in this period yet")


class SlowNetworkMarkupTest(TestCase):
    def test_camera_step_has_a_retry_button(self):
        page = self.client.get("/skin/?mode=camera").content.decode()
        self.assertIn('id="camRetry"', page)
        self.assertIn('id="camRetry" hidden', page)

    def test_booking_and_payment_forms_show_progress(self):
        from doctor.tests.helpers import make_doctor, make_slot

        doctor = make_doctor(90)
        slot = make_slot(doctor)
        self.client.force_login(make_user(3))
        page = self.client.get(f"/doctors/{doctor.pk}/book/{slot.pk}/").content.decode()
        self.assertIn('data-busy="', page)
        self.assertIn('data-offline-msg', page)


class HD5ReviewFollowUpTest(TestCase):
    """HD-5 review: the 500 page must survive its own template failing; 429s say when to retry; every API error has a code."""

    @override_settings(ROOT_URLCONF="core.test_hd5")
    def test_500_page_falls_back_when_its_template_fails(self):
        self.client.raise_request_exception = False
        with mock.patch("core.errors.loader.get_template", side_effect=ValueError("Missing staticfiles manifest entry")):
            response = self.client.get("/hd5-boom/")
        self.assertContains(response, "Something went wrong", status_code=500)

    def test_429_says_when_to_retry(self):
        cache.clear()
        for _ in range(6):
            response = self.client.post("/users/login/", {"email": "nobody@example.test", "password": "wrong"})
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response["Retry-After"], "900")

    def test_hand_written_api_errors_carry_a_code(self):
        response = self.client.post("/api/v1/auth/token/", {"email": "nobody@example.test", "password": "wrong-pass"},
                                    content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "invalid")
        self.assertIn("detail", response.json())

    def test_a_field_named_detail_keeps_drf_shape(self):
        from rest_framework.exceptions import ValidationError

        from api.exceptions import api_exception_handler

        response = api_exception_handler(ValidationError({"detail": ["This field is required."]}), {})
        self.assertNotIn("code", response.data)
