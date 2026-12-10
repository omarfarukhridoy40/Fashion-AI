"""SG-1 (decision 5): skin goals move from the quiz to the result page ("Set your goals"); saved answers keep working."""

from django.urls import reverse

from doctor.tests.helpers import make_user
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

ANSWERS = {k: v for k, v in BASE.items() if k != "skin_goals"}


class GoalsOnResultTest(SeededTestCase):
    def setUp(self):
        self.user = make_user(601)

    def confirm(self, data):
        return self.client.post(reverse("confirm_result"), with_consent(dict(data, plain_text_input="")))

    def test_quiz_no_longer_asks_for_goals(self):
        page = self.client.get(reverse("skin_form"))
        self.assertNotContains(page, 'name="skin_goals"')
        self.assertContains(page, 'data-step="12"')          # pregnancy keeps its id (metrics, camera mode)

    def test_result_has_the_goals_card_with_the_answers_reposted(self):
        page = self.confirm(ANSWERS)
        self.assertContains(page, 'data-testid="set-goals"')
        form = page.context["goal_form"]
        self.assertIn(("concerns", "acne"), form["answers"])
        self.assertIn(("concerns", "pigmentation"), form["answers"])     # every value of a multi-value field
        self.assertNotIn("skin_goals", [k for k, _v in form["answers"]])
        self.assertEqual(form["selected"], [])

    def test_setting_goals_reruns_with_them_and_saves_for_a_signed_in_user(self):
        self.client.force_login(self.user)
        self.confirm(ANSWERS)
        page = self.confirm(dict(ANSWERS, skin_goals=["even_tone", "glass_skin"]))
        self.assertEqual(page.context["goal_form"]["selected"], ["even_tone", "glass_skin"])
        self.assertEqual(page.context["selected_goals"], ["even_tone", "glass_skin"])
        raw = UserSkinProfile.objects.get(linked_user=self.user).raw_input
        self.assertEqual(raw["skin_goals"], ["even_tone", "glass_skin"])
        self.assertEqual(raw["concerns"], ["acne", "pigmentation"])
        routine = self.client.get(reverse("my_routine"))
        self.assertContains(routine, 'value="even_tone" checked')

    def test_anonymous_user_can_set_goals_too(self):
        page = self.confirm(dict(ANSWERS, skin_goals=["glow"]))
        self.assertEqual(page.context["goal_form"]["selected"], ["glow"])

    def test_saved_answers_with_goals_from_the_old_quiz_keep_working(self):
        self.client.force_login(self.user)
        self.confirm(BASE)                                # the old quiz sent skin_goals
        routine = self.client.get(reverse("my_routine"))
        self.assertEqual(routine.status_code, 200)
        self.assertEqual(routine.context["selected_goals"], ["glow"])

    def test_red_flag_result_has_no_goals_card(self):
        page = self.client.post(reverse("confirm_result"), with_consent(dict(ANSWERS, plain_text_input="it is bleeding and spreading fast")))
        self.assertTrue(page.context["red_flag"])
        self.assertIsNone(page.context["goal_form"])
        self.assertNotContains(page, 'data-testid="set-goals"')

    def test_api_sets_goals(self):
        self.client.force_login(self.user)
        self.confirm(ANSWERS)
        url = reverse("api_me_profile_goals")
        ok = self.client.post(url, {"skin_goals": ["even_tone", "even_tone"]}, content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual(UserSkinProfile.objects.get(linked_user=self.user).raw_input["skin_goals"], ["even_tone"])
        self.assertEqual(ok.json()["routine"]["selected_goals"], ["even_tone"])
        for bad in ({"skin_goals": ["made_up"]}, {"skin_goals": "even_tone"}, {}):
            self.assertEqual(self.client.post(url, bad, content_type="application/json").status_code, 400)

    def test_api_without_a_profile_is_404_and_anonymous_is_refused(self):
        url = reverse("api_me_profile_goals")
        self.assertIn(self.client.post(url, {"skin_goals": []}, content_type="application/json").status_code, (401, 403))
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url, {"skin_goals": []}, content_type="application/json").status_code, 404)


class GoalsReviewFollowUpTest(GoalsOnResultTest):
    def test_goals_update_keeps_the_consent_record(self):
        from datetime import timedelta

        from django.utils import timezone

        self.client.force_login(self.user)
        self.confirm(ANSWERS)
        old = timezone.now() - timedelta(days=30)
        UserSkinProfile.objects.filter(linked_user=self.user).update(consent_version="2026-01-1", consent_given_at=old)
        self.client.post(reverse("confirm_result"), with_consent(dict(ANSWERS, plain_text_input="", skin_goals=["glow"], goals_update="1")))
        profile = UserSkinProfile.objects.get(linked_user=self.user)
        self.assertEqual((profile.consent_version, profile.consent_given_at, profile.raw_input["skin_goals"]), ("2026-01-1", old, ["glow"]))

    def test_api_refuses_goals_on_a_red_flag_profile(self):
        self.client.force_login(self.user)
        self.confirm(ANSWERS)
        UserSkinProfile.objects.filter(linked_user=self.user).update(red_flag=True)
        response = self.client.post(reverse("api_me_profile_goals"), {"skin_goals": ["glow"]}, content_type="application/json")
        self.assertEqual(response.status_code, 409)

    def test_result_is_not_cached_and_quotes_in_free_text_survive_the_repost(self):
        page = self.client.post(reverse("confirm_result"), with_consent(dict(ANSWERS, plain_text_input='my "oily" <skin>\nline two')))
        self.assertEqual(page["Cache-Control"], "no-store")
        self.assertIn(("plain_text_input", 'my "oily" <skin>\nline two'), page.context["goal_form"]["answers"])
        self.assertContains(page, "my &quot;oily&quot; &lt;skin&gt;")

    def test_goals_posted_from_my_routine_keep_the_camera_bands(self):
        self.client.force_login(self.user)
        self.confirm(dict(ANSWERS, camera_redness="mild"))
        form = self.client.get(reverse("my_routine")).context["goal_form"]
        self.assertIn(("camera_redness", "mild"), form["answers"])
