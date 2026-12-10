"""DR-5 entry points: 'Book a dermatologist' on red-flag results, 'Talk to a dermatologist' on low-confidence and
on every result, the dashboard badge for users whose saved result has a red flag, and the same in the API."""

from unittest import mock

from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

LOW = {"score": 20, "level": "low", "reasons": ["Several answers were skipped."], "suggest_face_scan": True}


class EntryPointsTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user(91)
        self.client.force_login(self.user)

    def post(self, text, **extra):
        return self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input=text, **extra)))

    def test_route_lands_on_the_doctor_list(self):
        response = self.client.get(reverse("book_dermatologist"))
        self.assertRedirects(response, reverse("doctor_list"))

    def test_red_flag_result_has_the_book_button(self):
        page = self.post("I have painful cystic acne on my jaw")
        self.assertContains(page, 'data-testid="red-flag-banner"')
        self.assertContains(page, f'href="{reverse("book_dermatologist")}"')
        self.assertContains(page, "Book a dermatologist")

    def test_every_result_has_talk_to_a_dermatologist(self):
        page = self.post("my skin is oily")
        self.assertContains(page, 'data-testid="talk-to-dermatologist"')
        self.assertNotContains(page, 'data-testid="low-confidence-dermatologist"')

    def test_low_confidence_result_suggests_a_dermatologist(self):
        with mock.patch("skin.logic.compute_confidence", return_value=LOW):
            page = self.post("my skin is oily")
        self.assertContains(page, 'data-testid="low-confidence-dermatologist"')

    def test_dashboard_badge_for_a_red_flag_result_only(self):
        self.post("my skin is oily")
        self.assertFalse(UserSkinProfile.objects.get(linked_user=self.user).red_flag)
        self.assertNotContains(self.client.get(reverse("dashboard")), 'data-testid="red-flag-badge"')
        self.post("there is pus and oozing")
        self.assertTrue(UserSkinProfile.objects.get(linked_user=self.user).red_flag)
        dashboard = self.client.get(reverse("dashboard"))
        self.assertContains(dashboard, 'data-testid="red-flag-badge"')
        self.assertContains(dashboard, reverse("book_dermatologist"))

    def test_api_profile_carries_the_entry_points(self):
        self.post("there is pus and oozing")
        data = self.client.get(reverse("api_me_profile")).json()
        self.assertTrue(data["profile"]["red_flag"])
        self.assertEqual(data["routine"]["book_dermatologist_url"], reverse("book_dermatologist"))
        self.assertEqual(data["routine"]["dermatologist_reason"], "red_flag")


class ReviewFollowUpTest(SeededTestCase):
    """DR-5 django-reviewer: M1/M2 backfill for rows saved before DR-5, L3 no duplicate card, test gaps."""

    def setUp(self):
        super().setUp()
        self.user = make_user(92)
        self.client.force_login(self.user)

    def post(self, text):
        return self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input=text)))

    def test_m1_backfill_command_sets_the_flag_on_older_rows(self):
        import io

        from django.core.management import call_command
        self.post("there is pus and oozing")
        UserSkinProfile.objects.update(red_flag=False)          # as saved before DR-5
        out = io.StringIO()
        call_command("backfill_red_flag", stdout=out)
        self.assertTrue(UserSkinProfile.objects.get(linked_user=self.user).red_flag)
        self.assertIn("updated: 1", out.getvalue())

    def test_reanalysis_clears_the_flag(self):
        self.post("there is pus and oozing")
        self.post("my skin is oily")
        self.assertFalse(UserSkinProfile.objects.get(linked_user=self.user).red_flag)

    def test_no_badge_without_consent(self):
        self.post("there is pus and oozing")
        UserSkinProfile.objects.update(consent_version="", consent_given_at=None)
        self.assertNotContains(self.client.get(reverse("dashboard")), 'data-testid="red-flag-badge"')

    def test_l3_red_flag_result_has_one_call_to_action(self):
        page = self.post("there is pus and oozing")
        self.assertNotContains(page, 'data-testid="talk-to-dermatologist"')
