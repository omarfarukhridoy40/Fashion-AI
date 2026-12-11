"""S8-2 (owner decision 2): no forced accounts. The quiz and results stay anonymous; the account is made at booking."""

from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from doctor.models import Booking
from skin.models import UserSkinProfile

from .helpers import make_doctor, make_slot, make_user
from .test_dr2 import FAKE_RESULT

User = get_user_model()
GOOD_PASSWORD = "a-long-test-passphrase-81"


def account(email="new-patient@example.test", password=GOOD_PASSWORD, phone="01710000001", name="Rina Akter"):
    return {"account-name": name, "account-email": email, "account-phone_number": phone, "account-password": password}


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "s8-2"}})
class BookingMakesTheAccountTest(TestCase):
    def setUp(self):
        cache.clear()
        self.doctor = make_doctor(801)
        self.slot = make_slot(self.doctor)
        self.url = reverse("doctor_book", args=[self.doctor.pk, self.slot.pk])

    def post(self, **extra):
        data = {"reason": "", "consent": "on", **account(), **extra}
        return self.client.post(self.url, data)

    def test_the_skin_check_and_results_need_no_account(self):
        self.assertEqual(self.client.get(reverse("skin_form")).status_code, 200)
        self.assertEqual(self.client.get(reverse("doctor_list")).status_code, 200)

    def test_the_booking_page_opens_without_an_account_and_asks_for_details(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-testid="booking-account"')
        self.assertContains(response, 'name="account-password"')

    def test_a_signed_in_patient_sees_no_sign_up(self):
        self.client.force_login(make_user(802))
        self.assertNotContains(self.client.get(self.url), 'data-testid="booking-account"')

    def test_booking_creates_the_account_signs_in_and_books(self):
        response = self.post()
        booking = Booking.objects.get()
        self.assertRedirects(response, reverse("booking_detail", args=[booking.pk]), fetch_redirect_response=False)
        user = User.objects.get(email="new-patient@example.test")
        self.assertEqual((user.first_name, user.last_name, user.phone_number), ("Rina", "Akter", "01710000001"))
        self.assertEqual(booking.patient, user)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_the_anonymous_result_joins_the_new_account_and_can_be_shared(self):
        self.client.get(reverse("skin_form"))
        session = self.client.session
        session.save()
        profile = UserSkinProfile.objects.create(session_key=session.session_key, skin_type="oily", raw_input={"after_wash": ["oily"]}, consent_version="1",
                                                 consent_given_at="2026-12-11T10:00:00Z")
        self.assertContains(self.client.get(self.url), 'name="share_result"')
        with mock.patch("skin.views._regenerate_result", return_value=FAKE_RESULT):
            self.post(share_result="on")
        profile.refresh_from_db()
        user = User.objects.get(email="new-patient@example.test")
        self.assertEqual(profile.linked_user, user)
        self.assertTrue(Booking.objects.get().share_result)

    def test_an_existing_account_books_with_its_password(self):
        existing = make_user(803)
        self.post(**{"account-email": existing.email, "account-password": "pw-test-12345", "account-name": "Someone Else"})
        self.assertEqual(Booking.objects.get().patient, existing)
        self.assertEqual(User.objects.filter(email=existing.email).count(), 1)

    def test_a_wrong_password_for_an_existing_email_books_nothing(self):
        existing = make_user(804)
        response = self.post(**{"account-email": existing.email, "account-password": "not-the-password-77"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "couldn")
        self.assertFalse(Booking.objects.exists())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_wrong_passwords_share_the_login_lockout(self):
        existing = make_user(805)
        for _ in range(5):
            self.post(**{"account-email": existing.email, "account-password": "not-the-password-77"})
        response = self.post(**{"account-email": existing.email, "account-password": "pw-test-12345"})
        self.assertEqual(response.status_code, 429)
        self.assertFalse(Booking.objects.exists())

    def test_a_weak_password_is_refused_for_any_email(self):
        existing = make_user(806)
        for email in ("brand-new@example.test", existing.email):      # the same answer: no hint of which exists
            response = self.post(**{"account-email": email, "account-password": "123"})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "This password is too short")
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(User.objects.filter(email="brand-new@example.test").exists())

    def test_a_phone_number_already_used_is_not_saved_and_not_revealed(self):
        other = make_user(807)
        self.post(**{"account-phone_number": other.phone_number})
        user = User.objects.get(email="new-patient@example.test")
        self.assertIsNone(user.phone_number)
        self.assertEqual(Booking.objects.get().patient, user)

    def test_login_returns_to_the_booking_but_never_to_another_site(self):
        user = make_user(808)
        login = reverse("login")
        response = self.client.post(f"{login}?next={self.url}", {"email": user.email, "password": "pw-test-12345", "next": self.url})
        self.assertRedirects(response, self.url, fetch_redirect_response=False)
        self.client.logout()
        response = self.client.post(login, {"email": user.email, "password": "pw-test-12345", "next": "https://evil.example/"})
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
