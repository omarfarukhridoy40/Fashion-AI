"""
S-5 + S-10 (D-6, decision 3): consent checkbox stored with version and timestamp,
"suggestions, not medical advice" text, delete-my-data for logged-in users,
CASCADE on account delete, and the 90-day purge of anonymous profiles.
"""

from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from skin.models import UserSkinProfile
from skin.views import CONSENT_VERSION

from .helpers import SeededTestCase, with_consent

ANSWERS = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
               experience="basic", age_group="adult_20_27", concerns=["acne"])


def make_user(email="u@example.com"):
    return get_user_model().objects.create_user(first_name="T", last_name="U", email=email, username=email.split("@")[0],
                                                phone_number=email[:5] + "0170", password="x-Pass-123456")


class ConsentTest(SeededTestCase):
    def test_form_without_consent_is_refused(self):
        response = Client().post(reverse("skin_form"), ANSWERS)
        self.assertContains(response, "Please tick the box")
        self.assertTemplateUsed(response, "skin_profile/skin_form.html")

    def test_confirm_without_consent_saves_nothing(self):
        response = Client().post(reverse("confirm_result"), dict(ANSWERS, confirmed="true"))
        self.assertTemplateUsed(response, "skin_profile/skin_form.html")
        self.assertFalse(UserSkinProfile.objects.exists())

    def test_only_yes_counts_as_consent(self):
        for value in ("no", "on", "true", ""):
            with self.subTest(value=value):
                response = Client().post(reverse("confirm_result"), dict(ANSWERS, consent=value))
                self.assertTemplateUsed(response, "skin_profile/skin_form.html")
        self.assertFalse(UserSkinProfile.objects.exists())

    def test_logged_in_post_without_consent_keeps_the_saved_profile(self):
        client = Client()
        client.force_login(make_user())
        client.post(reverse("confirm_result"), with_consent(ANSWERS))
        saved = UserSkinProfile.objects.get()
        client.post(reverse("confirm_result"), dict(ANSWERS, after_hours="very_oily"))
        self.assertEqual(UserSkinProfile.objects.get().updated_at, saved.updated_at)

    def test_consent_is_stored_with_version_and_time(self):
        before = timezone.now()
        Client().post(reverse("confirm_result"), with_consent(dict(ANSWERS, confirmed="true")))
        profile = UserSkinProfile.objects.get()
        self.assertEqual(profile.consent_version, CONSENT_VERSION)
        self.assertGreaterEqual(profile.consent_given_at, before)
        self.assertNotIn("consent", profile.raw_input)

    def test_confirm_page_carries_consent_forward(self):
        response = Client().post(reverse("skin_form"), with_consent(ANSWERS))
        self.assertContains(response, 'name="consent" value="yes"')

    def test_pages_say_not_medical_advice(self):
        client = Client()
        for response in (client.get(reverse("skin_form")),
                         client.post(reverse("skin_form"), with_consent(ANSWERS)),
                         client.post(reverse("confirm_result"), with_consent(ANSWERS))):
            self.assertContains(response, "suggestions, not medical advice")


class DeleteMyDataTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user()
        self.client = Client()
        self.client.force_login(self.user)
        self.client.post(reverse("confirm_result"), with_consent(ANSWERS))
        self.assertEqual(UserSkinProfile.objects.filter(linked_user=self.user).count(), 1)

    def test_post_deletes_only_my_profile(self):
        other = UserSkinProfile.objects.create(skin_type="Oily", session_key="anon")
        response = self.client.post(reverse("delete_my_data"))
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=self.user).exists())
        self.assertTrue(UserSkinProfile.objects.filter(pk=other.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(reverse("delete_my_data")).status_code, 405)
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=self.user).exists())

    def test_anonymous_is_sent_to_login(self):
        response = Client().post(reverse("delete_my_data"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=self.user).exists())

    def test_dashboard_offers_the_button(self):
        self.assertContains(self.client.get(reverse("dashboard")), 'data-testid="delete-my-data"')

    def test_login_claims_a_logged_out_analysis_so_delete_reaches_it(self):
        user = make_user("second@example.com")
        client = Client()
        client.post(reverse("confirm_result"), with_consent(ANSWERS))
        self.assertTrue(UserSkinProfile.objects.filter(linked_user__isnull=True).exists())
        client.post(reverse("login"), {"email": "second@example.com", "password": "x-Pass-123456"})
        self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())
        client.post(reverse("delete_my_data"))
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=user).exists())
        self.assertEqual(UserSkinProfile.objects.filter(linked_user__isnull=True).count(), 0)

    def test_deleting_the_account_deletes_the_profile(self):
        self.user.delete()
        self.assertFalse(UserSkinProfile.objects.exists())


class PurgeAnonymousProfilesTest(SeededTestCase):
    def _profile(self, days_old, user=None):
        profile = UserSkinProfile.objects.create(skin_type="Oily", session_key=f"s{days_old}", linked_user=user)
        UserSkinProfile.objects.filter(pk=profile.pk).update(updated_at=timezone.now() - timedelta(days=days_old))
        return profile

    def test_deletes_only_old_anonymous_rows(self):
        old_anon = self._profile(91)
        new_anon = self._profile(89)
        old_user = self._profile(400, user=make_user())
        out = StringIO()
        call_command("purge_anonymous_profiles", stdout=out)
        self.assertFalse(UserSkinProfile.objects.filter(pk=old_anon.pk).exists())
        self.assertTrue(UserSkinProfile.objects.filter(pk=new_anon.pk).exists())
        self.assertTrue(UserSkinProfile.objects.filter(pk=old_user.pk).exists())
        self.assertIn("Deleted 1", out.getvalue())

    def test_dry_run_deletes_nothing(self):
        self._profile(120)
        out = StringIO()
        call_command("purge_anonymous_profiles", "--dry-run", stdout=out)
        self.assertEqual(UserSkinProfile.objects.count(), 1)
        self.assertIn("Would delete 1", out.getvalue())

    def test_days_option(self):
        self._profile(10)
        call_command("purge_anonymous_profiles", "--days", "7", stdout=StringIO())
        self.assertFalse(UserSkinProfile.objects.exists())
