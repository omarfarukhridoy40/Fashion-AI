"""
SEC-1 LOW-1 (closed in F1): the web consent forms send the version of the text they showed, and nothing is stored under a text
the user did not see (a tab left open across a deploy that changed the wording). Written first.
"""

from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE
from skin.views import CONSENT_VERSION, DASHBOARD_CONSENT_VERSION

OLD = "2026-12-4"
ANSWERS = dict(BASE, plain_text_input="")


def without_version(data):
    data = dict(data)
    data.pop("consent_version", None)
    return data


class QuestionnaireTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user(9301)
        self.client.force_login(self.user)

    def test_the_form_carries_the_version_it_shows(self):
        self.assertContains(self.client.get(reverse("skin_form")), f'name="consent_version" value="{CONSENT_VERSION}"')

    def test_with_consent_sends_the_current_version(self):
        self.assertEqual(with_consent({})["consent_version"], CONSENT_VERSION)

    def test_the_analysis_needs_the_current_version(self):
        missing = self.client.post(reverse("skin_form"), without_version(with_consent(ANSWERS)))
        self.assertTemplateUsed(missing, "skin_profile/skin_form.html")
        old = self.client.post(reverse("skin_form"), dict(with_consent(ANSWERS), consent_version=OLD))
        self.assertTemplateUsed(old, "skin_profile/skin_form.html")
        self.assertContains(old, "has changed since this page was opened")
        current = self.client.post(reverse("skin_form"), with_consent(ANSWERS))
        self.assertTemplateUsed(current, "skin_profile/confirm.html")
        self.assertContains(current, f'name="consent_version" value="{CONSENT_VERSION}"')     # re-posted to the save

    def test_nothing_is_saved_under_an_old_text(self):
        for data in (without_version(with_consent(ANSWERS)), dict(with_consent(ANSWERS), consent_version=OLD)):
            self.client.post(reverse("confirm_result"), data)
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=self.user).exists())
        self.client.post(reverse("confirm_result"), with_consent(ANSWERS))
        self.assertEqual(UserSkinProfile.objects.get(linked_user=self.user).consent_version, CONSENT_VERSION)

    def test_the_goals_form_re_posts_the_version(self):
        page = self.client.post(reverse("confirm_result"), with_consent(ANSWERS))
        goals = page.content.decode().split('data-testid="set-goals"', 1)[1].split("</form>", 1)[0]
        self.assertIn(f'name="consent_version" value="{CONSENT_VERSION}"', goals)


class DashboardBoxTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.user = make_user(9302)
        self.client.force_login(self.user)
        self.profile = UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", raw_input={}, consent_version="")

    def test_the_box_carries_its_version(self):
        self.assertContains(self.client.get(reverse("dashboard")), f'name="consent_version" value="{DASHBOARD_CONSENT_VERSION}"')

    def test_no_stamp_without_the_dashboard_version(self):
        for body in ({"consent": "yes"}, {"consent": "yes", "consent_version": CONSENT_VERSION},
                     {"consent": "yes", "consent_version": "2026-12-4d"}):
            self.client.post(reverse("skin_consent"), body)
            self.profile.refresh_from_db()
            self.assertEqual(self.profile.consent_version, "", body)
        self.client.post(reverse("skin_consent"), {"consent": "yes", "consent_version": DASHBOARD_CONSENT_VERSION})
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.consent_version, DASHBOARD_CONSENT_VERSION)
