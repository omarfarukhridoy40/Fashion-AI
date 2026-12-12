"""DF-4 (decision N-7): a separate, unticked marketing opt-in. Consent record only: nothing is sent."""

import csv
import io
import re
from unittest import mock
from urllib.parse import parse_qs, urlparse

from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core import signing
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from doctor.models import Booking
from doctor.tests.helpers import make_doctor, make_slot, make_user
from user import marketing
from user.test_gr4 import GOOGLE_ON, fake_complete_login

User = get_user_model()
PASSWORD = "a-long-test-passphrase-81"
LOCMEM = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "df-4"}}
LABEL = "Send me skin tips and offers"


def page(response, token):
    """The page without the per-response CSRF token and the token itself (echoed in the language switch's path)."""
    html = re.sub(r'value="[A-Za-z0-9]{32,}"', 'value="CSRF"', response.content.decode())
    return html.replace(token, "TOKEN")


def checkbox(html, name):
    """The <input> tag for one checkbox, or None."""
    match = re.search(r'<input[^>]*name="%s"[^>]*>' % re.escape(name), html)
    return match.group(0) if match else None


@override_settings(CACHES=LOCMEM)
class CheckboxShownUntickedTest(TestCase):
    def setUp(self):
        cache.clear()

    def assert_unticked(self, response, name):
        html = response.content.decode()
        tag = checkbox(html, name)
        self.assertIsNotNone(tag, f"{name} missing")
        self.assertIn('type="checkbox"', tag)
        self.assertNotIn("checked", tag)
        self.assertNotIn("required", tag)
        self.assertIn(LABEL, html)

    def test_sign_up(self):
        self.assert_unticked(self.client.get(reverse("register")), "marketing_opt_in")

    def test_booking_sign_up(self):
        doctor = make_doctor(1401)
        slot = make_slot(doctor)
        self.assert_unticked(self.client.get(reverse("doctor_book", args=[doctor.pk, slot.pk])), "marketing-opt_in")

    def test_booking_signed_in(self):
        doctor = make_doctor(1402)
        slot = make_slot(doctor)
        self.client.force_login(make_user(1403))
        self.assert_unticked(self.client.get(reverse("doctor_book", args=[doctor.pk, slot.pk])), "marketing-opt_in")

    def test_booking_signed_in_already_opted_in_shows_no_box(self):
        doctor = make_doctor(1404)
        slot = make_slot(doctor)
        user = make_user(1405)
        marketing.opt_in(user)
        self.client.force_login(user)
        self.assertIsNone(checkbox(self.client.get(reverse("doctor_book", args=[doctor.pk, slot.pk])).content.decode(), "marketing-opt_in"))

    def test_account_settings(self):
        self.client.force_login(make_user(1406))
        response = self.client.get(reverse("account_settings"))
        self.assertEqual(response.status_code, 200)
        self.assert_unticked(response, "marketing-opt_in")
        self.assertEqual(response["Cache-Control"], "private, no-store")

    def test_dashboard_links_to_settings(self):
        self.client.force_login(make_user(1407))
        self.assertContains(self.client.get(reverse("dashboard")), reverse("account_settings"))

    def test_settings_needs_login(self):
        response = self.client.get(reverse("account_settings"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_the_label_is_its_own_not_bundled_with_the_booking_consent(self):
        from doctor.forms import BookingForm
        from user.forms import MarketingOptInForm, UserRegistrationForm

        self.assertNotIn("offers", str(BookingForm().fields["consent"].label))
        self.assertFalse(MarketingOptInForm().fields["opt_in"].required)
        self.assertFalse(UserRegistrationForm().fields["marketing_opt_in"].required)


@override_settings(CACHES=LOCMEM, EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class OptInStoredTest(TestCase):
    def setUp(self):
        cache.clear()

    def register(self, email, username, phone, tick):
        data = {"first_name": "R", "last_name": "N", "username": username, "email": email, "phone_number": phone,
                "password": PASSWORD, "password_confirm": PASSWORD}
        if tick:
            data["marketing_opt_in"] = "on"
        return self.client.post(reverse("register"), data)

    def test_sign_up_ticked_stores_time_and_version(self):
        before = timezone.now()
        self.register("tick-df4@example.test", "df4tick", "01912340001", tick=True)
        user = User.objects.get(username="df4tick")
        self.assertTrue(user.marketing_opt_in)
        self.assertGreaterEqual(user.marketing_opt_in_at, before)
        self.assertEqual(user.marketing_text_version, marketing.MARKETING_TEXT_VERSION)

    def test_sign_up_unticked_stores_nothing(self):
        self.register("notick-df4@example.test", "df4notick", "01912340002", tick=False)
        user = User.objects.get(username="df4notick")
        self.assertEqual((user.marketing_opt_in, user.marketing_opt_in_at, user.marketing_text_version), (False, None, ""))

    def test_sign_up_with_a_taken_email_never_opts_the_existing_account_in(self):
        existing = make_user(1410)
        self.register(existing.email, "df4taken", "01912340003", tick=True)
        existing.refresh_from_db()
        self.assertFalse(existing.marketing_opt_in)

    def book(self, user_extra=None, tick=True, anonymous=True):
        doctor = make_doctor(1411)
        slot = make_slot(doctor)
        data = {"reason": "", "consent": "on"}
        if anonymous:
            data.update({"account-name": "Rina Akter", "account-email": "book-df4@example.test",
                         "account-phone_number": "01710001401", "account-password": PASSWORD})
        data.update(user_extra or {})
        if tick:
            data["marketing-opt_in"] = "on"
        return self.client.post(reverse("doctor_book", args=[doctor.pk, slot.pk]), data)

    def test_booking_sign_up_ticked(self):
        self.book()
        self.assertEqual(Booking.objects.count(), 1)
        user = User.objects.get(email="book-df4@example.test")
        self.assertTrue(user.marketing_opt_in)
        self.assertEqual(user.marketing_text_version, marketing.MARKETING_TEXT_VERSION)

    def test_booking_sign_up_unticked(self):
        self.book(tick=False)
        self.assertFalse(User.objects.get(email="book-df4@example.test").marketing_opt_in)

    def test_booking_with_a_wrong_password_never_opts_the_account_in(self):
        existing = make_user(1412)
        self.book({"account-email": existing.email, "account-password": "not-the-password-77"})
        existing.refresh_from_db()
        self.assertFalse(existing.marketing_opt_in)

    def test_booking_signed_in_ticked(self):
        user = make_user(1413)
        self.client.force_login(user)
        self.book(anonymous=False)
        user.refresh_from_db()
        self.assertTrue(user.marketing_opt_in)

    def test_booking_signed_in_unticked_keeps_an_earlier_opt_in(self):
        user = make_user(1414)
        marketing.opt_in(user)
        self.client.force_login(user)
        self.book(anonymous=False, tick=False)
        user.refresh_from_db()
        self.assertTrue(user.marketing_opt_in)

    def test_settings_turn_on_then_one_click_off(self):
        user = make_user(1415)
        self.client.force_login(user)
        self.client.post(reverse("account_settings"), {"action": "on", "marketing-opt_in": "on"})
        user.refresh_from_db()
        self.assertTrue(user.marketing_opt_in)
        page = self.client.get(reverse("account_settings")).content.decode()
        self.assertIn('data-testid="marketing-off"', page)
        response = self.client.post(reverse("account_settings"), {"action": "off"})
        self.assertRedirects(response, reverse("account_settings"), fetch_redirect_response=False)
        user.refresh_from_db()
        self.assertEqual((user.marketing_opt_in, user.marketing_opt_in_at, user.marketing_text_version), (False, None, ""))

    def test_settings_save_without_the_tick_does_not_opt_in(self):
        user = make_user(1416)
        self.client.force_login(user)
        self.client.post(reverse("account_settings"), {"action": "on"})
        user.refresh_from_db()
        self.assertFalse(user.marketing_opt_in)

    def test_opting_in_twice_keeps_the_first_time(self):
        user = make_user(1417)
        marketing.opt_in(user)
        first = User.objects.get(pk=user.pk).marketing_opt_in_at
        marketing.opt_in(user)
        self.assertEqual(User.objects.get(pk=user.pk).marketing_opt_in_at, first)


@override_settings(**GOOGLE_ON)
class GoogleSignInDoesNotOptInTest(TestCase):
    def test_first_google_sign_in_leaves_marketing_off(self):
        start = self.client.post(reverse("google_login"), {"process": "login"})
        state = parse_qs(urlparse(start["Location"]).query)["state"][0]
        with mock.patch.object(GoogleOAuth2Adapter, "complete_login", autospec=True, side_effect=fake_complete_login), \
                mock.patch("allauth.socialaccount.providers.oauth2.client.OAuth2Client.get_access_token",
                           return_value={"access_token": "t", "expires_in": 3600, "id_token": "x"}):
            self.client.get(reverse("google_callback"), {"code": "abc", "state": state})
        user = User.objects.get(email="gia@example.com")
        self.assertEqual((user.marketing_opt_in, user.marketing_opt_in_at, user.marketing_text_version), (False, None, ""))


class SignedUnsubscribeLinkTest(TestCase):
    def setUp(self):
        self.user = make_user(1420)
        marketing.opt_in(self.user)
        self.token = marketing.unsubscribe_token(self.user)
        self.url = reverse("marketing_unsubscribe", args=[self.token])

    def test_the_helper_builds_an_absolute_link(self):
        link = marketing.unsubscribe_url(self.user)
        self.assertTrue(link.startswith("http"))
        self.assertTrue(link.endswith(self.url))
        self.assertNotIn(self.user.email, link)

    def test_get_shows_one_button_and_changes_nothing(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-testid="unsubscribe-confirm"')
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertEqual(response["Referrer-Policy"], "no-referrer")
        self.assertNotContains(response, self.user.email)
        self.user.refresh_from_db()
        self.assertTrue(self.user.marketing_opt_in)

    def test_post_opts_out_without_login_and_is_idempotent(self):
        first = self.client.post(self.url)
        self.assertEqual(first.status_code, 200)
        self.assertContains(first, 'data-testid="unsubscribe-done"')
        self.user.refresh_from_db()
        self.assertFalse(self.user.marketing_opt_in)
        second = self.client.post(self.url)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(page(first, self.token), page(second, self.token))

    def test_a_tampered_or_foreign_token_changes_nothing_and_answers_the_same(self):
        good_token = marketing.unsubscribe_token(make_user(1421))
        good = page(self.client.post(reverse("marketing_unsubscribe", args=[good_token])), good_token)
        other_salt = signing.dumps(self.user.pk, salt="something-else")
        for bad in (self.token[:-2] + ("AA" if not self.token.endswith("AA") else "BB"), "not-a-token", other_salt):
            with self.subTest(bad=bad):
                response = self.client.post(reverse("marketing_unsubscribe", args=[bad]))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(page(response, bad), good)
                self.assertEqual(self.client.get(reverse("marketing_unsubscribe", args=[bad])).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.marketing_opt_in)

    def test_a_deleted_account_answers_the_same(self):
        gone = make_user(1422)
        token = marketing.unsubscribe_token(gone)
        alive = page(self.client.post(self.url), self.token)
        gone.delete()
        self.assertEqual(page(self.client.post(reverse("marketing_unsubscribe", args=[token])), token), alive)

    def test_post_needs_csrf(self):
        from django.test import Client

        response = Client(enforce_csrf_checks=True).post(self.url)
        self.assertEqual(response.status_code, 403)
        self.user.refresh_from_db()
        self.assertTrue(self.user.marketing_opt_in)


class StaffCsvTest(TestCase):
    url = "/staff/marketing-opt-ins.csv"

    def setUp(self):
        self.staff = make_user(1430, is_staff=True)
        # Security review S5 (12 Dec 2026): is_staff alone is refused now; this staff member holds the CSV permission.
        self.staff.user_permissions.add(Permission.objects.get(codename="export_marketing", content_type__app_label="user"))
        self.someone = make_user(1431)
        marketing.opt_in(self.someone)
        self.not_opted = make_user(1432)
        self.evil = make_user(1433)
        User.objects.filter(pk=self.evil.pk).update(email="=HYPERLINK(1)@example.test")
        marketing.opt_in(User.objects.get(pk=self.evil.pk))

    def test_the_route_name(self):
        self.assertEqual(reverse("staff_marketing_csv"), self.url)

    def test_anonymous_and_normal_users_are_refused(self):
        response = self.client.get(self.url)
        self.assertIn(response.status_code, (302, 403))
        self.client.force_login(self.not_opted)
        response = self.client.get(self.url)
        self.assertIn(response.status_code, (302, 403))
        self.assertNotIn(b"example.test", response.content)
        self.assertFalse(LogEntry.objects.exists())

    def rows(self):
        self.client.force_login(self.staff)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertTrue(response["Content-Type"].startswith("text/csv"))
        self.assertIn("attachment", response["Content-Disposition"])
        return list(csv.reader(io.StringIO(b"".join(response.streaming_content).decode())))      # S5: streamed

    def test_only_opted_in_emails_and_formula_cells_are_escaped(self):
        rows = self.rows()
        emails = [row[0] for row in rows[1:]]
        self.assertIn(self.someone.email, emails)
        self.assertNotIn(self.not_opted.email, emails)
        self.assertNotIn(self.staff.email, emails)
        self.assertIn("'=HYPERLINK(1)@example.test", emails)
        self.assertNotIn("=HYPERLINK(1)@example.test", emails)

    def test_every_download_is_logged(self):
        with self.assertLogs("user.marketing", level="INFO") as logs:
            self.rows()
            self.rows()
        entries = LogEntry.objects.filter(user=self.staff)
        self.assertEqual(entries.count(), 2)
        self.assertIn("2 rows", entries.first().change_message)
        self.assertEqual(len(logs.records), 2)
        self.assertNotIn(self.someone.email, " ".join(logs.output))

    def test_the_escaping_helper(self):
        for raw, safe in (("=1+1", "'=1+1"), ("+1", "'+1"), ("-1", "'-1"), ("@x", "'@x"), ("\tx", "'\tx"), ("a=b", "a=b"), ("", "")):
            self.assertEqual(marketing.csv_cell(raw), safe)


@override_settings(CACHES=LOCMEM)
class DeletionTest(TestCase):
    def test_delete_my_data_turns_marketing_off(self):
        user = make_user(1440)
        marketing.opt_in(user)
        self.client.force_login(user)
        self.client.post(reverse("delete_my_data"))
        user.refresh_from_db()
        self.assertEqual((user.marketing_opt_in, user.marketing_opt_in_at, user.marketing_text_version), (False, None, ""))

    def test_api_delete_turns_marketing_off(self):
        user = make_user(1441)
        marketing.opt_in(user)
        self.client.force_login(user)
        self.assertEqual(self.client.delete("/api/v1/me/profile/").status_code, 200)
        user.refresh_from_db()
        self.assertFalse(user.marketing_opt_in)

    def test_account_deletion_takes_the_record_and_the_email_with_it(self):
        from skin.models import AnonymisedCameraScan, AnonymisedSkinResult

        user = make_user(1442)
        marketing.opt_in(user)
        email = user.email
        user.delete()
        self.assertFalse(User.objects.filter(email=email).exists())
        self.assertNotIn(email, [row[0] for row in marketing.opted_in_rows()])
        for model in (AnonymisedSkinResult, AnonymisedCameraScan):
            names = {f.name for f in model._meta.get_fields()}
            self.assertFalse({n for n in names if "email" in n or "marketing" in n or "name" == n}, model.__name__)
