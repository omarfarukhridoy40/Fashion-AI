"""
Sprint 8 django-reviewer follow-up (11 December 2026): M1 the booking phone number, M2 erasure never fails
because of the anonymised copy, M3 prescription names however they are separated, M6 no demo emails in production.
"""

from unittest import mock

from django.test import SimpleTestCase, TestCase, override_settings

from skin.rx_only import ISOTRETINOIN_TERMS, PREGNANCY_UNSAFE_TERMS, rx_terms_in
from skin.tests.test_s8_7 import make_profile, make_user
from skin.tests.helpers import SeededTestCase
from skin.models import UserSkinProfile

from .forms import BookingAccountForm, UserRegistrationForm


def booking_data(**extra):
    data = {"name": "Rahima Akter", "email": "rahima@example.com", "phone_number": "01712345678",
            "password": "a-long-Passphrase-77"}
    data.update(extra)
    return data


class BookingPhoneTest(SimpleTestCase):
    def test_review_m1_a_bangladeshi_number_is_accepted(self):
        for phone in ("01712345678", "+8801712345678", "017-1234 5678"):
            self.assertTrue(BookingAccountForm(booking_data(phone_number=phone)).is_valid(), phone)

    def test_review_m1_text_is_not_a_phone_number(self):
        for phone in ("call me", "<b>hi</b>", "12"):
            form = BookingAccountForm(booking_data(phone_number=phone))
            self.assertFalse(form.is_valid(), phone)
            self.assertIn("phone_number", form.errors)


class DemoEmailTest(TestCase):
    @override_settings(DJANGO_ENVIRONMENT="production")
    def test_review_m6_demo_emails_are_refused_when_demo_is_off(self):
        with mock.patch("user.forms.demo_allowed", return_value=False):
            form = BookingAccountForm(booking_data(email="x@demo.example.com"))
            self.assertFalse(form.is_valid())
            self.assertIn("email", form.errors)
            reg = UserRegistrationForm({"first_name": "A", "last_name": "B", "username": "ab1", "email": "y@demo.example.com",
                                        "phone_number": "01712345679", "password": "a-long-Passphrase-77",
                                        "password_confirm": "a-long-Passphrase-77"})
            reg.is_valid()
            self.assertIn("email", reg.errors)

    def test_review_m6_demo_emails_work_where_demo_is_on(self):
        with mock.patch("user.forms.demo_allowed", return_value=True):
            self.assertTrue(BookingAccountForm(booking_data(email="x@demo.example.com")).is_valid())


class RxSeparatorTest(SimpleTestCase):
    def test_review_m3_any_separator_names_the_same_medicine(self):
        for text in ("Retino A at night", "retino-a", "Retin A", "retin-a", "Tri Luma cream", "tri-luma"):
            named = set(rx_terms_in(text))
            self.assertTrue(named, text)
            self.assertTrue(named & PREGNANCY_UNSAFE_TERMS, text)

    def test_review_m3_isotretinoin_still_found(self):
        self.assertTrue(set(rx_terms_in("Roaccutane 20 mg")) & ISOTRETINOIN_TERMS)


class ErasureNeverFailsTest(SeededTestCase):
    def test_review_m2_a_failing_copy_does_not_stop_the_deletion(self):
        profile = make_profile(user=make_user())
        with mock.patch("skin.anonymise.anonymised_fields", side_effect=RuntimeError("broken")), \
                self.assertLogs("skin.anonymise", level="ERROR"):
            profile.delete()
        self.assertFalse(UserSkinProfile.objects.filter(pk=profile.pk).exists())
