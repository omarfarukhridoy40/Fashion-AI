"""GR-4: Sign in with Google (django-allauth), only when configured from the environment. Google itself is mocked."""

from unittest import mock
from urllib.parse import parse_qs, urlparse

from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

GOOGLE_ON = {
    "GOOGLE_LOGIN_ENABLED": True,
    "SOCIALACCOUNT_PROVIDERS": {"google": {"SCOPE": ["profile", "email"], "OAUTH_PKCE_ENABLED": True,
                                           "APPS": [{"client_id": "test-client", "secret": "test-secret", "key": ""}]}},
}
PROFILE = {"sub": "109876", "email": "gia@example.com", "email_verified": True, "given_name": "Gia", "family_name": "Rahman"}


def fake_complete_login(self, request, app, token, **kwargs):
    return self.get_provider().sociallogin_from_response(request, dict(PROFILE))


class GoogleOffTest(TestCase):
    def test_hidden_and_closed_when_not_configured(self):
        self.assertNotContains(self.client.get(reverse("login")), 'data-testid="google-login"')
        self.assertEqual(self.client.post(reverse("google_login"), {"process": "login"}).status_code, 404)

    def test_allauth_email_pages_hand_over_to_ours(self):
        self.assertRedirects(self.client.get("/accounts/login/"), reverse("login"), fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/accounts/signup/"), reverse("register"), fetch_redirect_response=False)

    def test_email_login_still_works(self):
        user = get_user_model().objects.create_user(first_name="E", last_name="L", email="e@example.com", username="e",
                                                    phone_number="01700004444", password="pw-test-12345")
        response = self.client.post(reverse("login"), {"email": "e@example.com", "password": "pw-test-12345"})
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_still_requires_a_phone_number(self):
        from user.forms import UserRegistrationForm
        form = UserRegistrationForm({"first_name": "A", "last_name": "B", "username": "ab", "email": "ab@example.com",
                                     "phone_number": "", "password": "pw-test-12345", "password_confirm": "pw-test-12345"})
        self.assertIn("phone_number", form.errors)


@override_settings(**GOOGLE_ON)
class GoogleOnTest(TestCase):
    def sign_in(self):
        start = self.client.post(reverse("google_login"), {"process": "login"})
        self.assertEqual(start.status_code, 302)
        location = urlparse(start["Location"])
        self.assertEqual(location.netloc, "accounts.google.com")
        state = parse_qs(location.query)["state"][0]
        with mock.patch.object(GoogleOAuth2Adapter, "complete_login", autospec=True, side_effect=fake_complete_login), \
                mock.patch("allauth.socialaccount.providers.oauth2.client.OAuth2Client.get_access_token",
                           return_value={"access_token": "t", "expires_in": 3600, "id_token": "x"}):
            return self.client.get(reverse("google_callback"), {"code": "abc", "state": state})

    def test_button_shown(self):
        self.assertContains(self.client.get(reverse("login")), 'data-testid="google-login"')

    def test_first_sign_in_creates_an_account_without_a_phone(self):
        response = self.sign_in()
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        user = get_user_model().objects.get(email="gia@example.com")
        self.assertEqual((user.first_name, user.last_name, user.phone_number), ("Gia", "Rahman", None))
        self.assertFalse(user.has_usable_password())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_two_google_accounts_and_a_second_sign_in(self):
        self.sign_in()
        self.client.logout()
        self.sign_in()
        self.assertEqual(get_user_model().objects.filter(email="gia@example.com").count(), 1)
        PROFILE.update(sub="2222", email="omi@example.com")
        try:
            self.client.logout()
            self.sign_in()
        finally:
            PROFILE.update(sub="109876", email="gia@example.com")
        self.assertEqual(get_user_model().objects.filter(phone_number__isnull=True).count(), 2)

    def test_get_does_not_start_the_flow(self):
        self.assertNotEqual(self.client.get(reverse("google_login")).status_code, 302)

    def test_an_existing_email_is_not_taken_over(self):
        owner = get_user_model().objects.create_user(first_name="G", last_name="R", email="Gia@example.com", username="gia",
                                                     phone_number="01700005555", password="pw-test-12345")
        response = self.sign_in()
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)     # review H1: back to our login, told why
        self.assertNotEqual(self.client.session.get("_auth_user_id"), str(owner.pk))
        self.assertEqual(get_user_model().objects.filter(email__iexact="gia@example.com").count(), 1)

    def test_an_anonymous_analysis_joins_the_google_account(self):
        from skin.models import UserSkinProfile
        self.client.get(reverse("home"))
        self.client.session.save()
        UserSkinProfile.objects.create(session_key=self.client.session.session_key, raw_input={"skin_type": ["oily"]})
        self.sign_in()
        user = get_user_model().objects.get(email="gia@example.com")
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())

    def test_start_is_rate_limited(self):
        with mock.patch("skin.throttles.rate_allowed", return_value=False):
            self.assertEqual(self.client.post(reverse("google_login"), {"process": "login"}).status_code, 429)


class LockedDownTest(TestCase):
    """GR-4 review H2/M3: no allauth email, password or connection pages; the callback is 404 when not configured."""

    def test_callback_and_signup_closed_when_not_configured(self):
        self.assertEqual(self.client.get(reverse("google_callback"), {"code": "x", "state": "y"}).status_code, 404)
        self.assertEqual(self.client.get("/accounts/3rdparty/signup/").status_code, 404)
        self.assertEqual(self.client.post("/accounts/google/login/token/").status_code, 404)

    def test_allauth_account_pages_lead_to_ours(self):
        for path, target in (("/accounts/email/", "dashboard"), ("/accounts/password/reset/", "login"),
                             ("/accounts/password/change/", "dashboard"), ("/accounts/3rdparty/", "dashboard")):
            self.assertRedirects(self.client.get(path), reverse(target), fetch_redirect_response=False)

    def test_sms_skipped_without_a_phone(self):
        from doctor import notify
        booking = mock.Mock(pk=1)
        booking.patient.phone_number = None
        with mock.patch.object(notify, "send_sms") as sms, mock.patch.object(notify, "_send") as email,                 mock.patch.object(notify, "booking_email_allowed", return_value=True),                 mock.patch("doctor.services.email_context", return_value={"doctor_url": "x"}),                 self.captureOnCommitCallbacks(execute=True):
            notify.booking_email("booked", booking)
        self.assertTrue(email.called)
        self.assertFalse(sms.called)
