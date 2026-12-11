"""FC-4: the camera as an engine signal source, the confirm-screen disagreements and the saved bands."""

import ast
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from rest_framework.test import APIClient

from skin import camera
from skin.logic import CAMERA_BANDS, CAMERA_FIELDS, calculate_concerns, camera_disagreements, run_skin_engine
from skin.models import UserSkinProfile
from skin.tests.helpers import SeededTestCase, qd, with_consent
from skin.views import _regenerate_result

CAMERA_MODE = {"after_wash": "oily", "reaction": "fine", "age_group": "adult_20_27", "pregnancy": "no"}
DRY_ANSWERS = {"after_wash": "tight", "after_hours": "dry", "pores": "not_visible", "flaky": "no", "reaction": "fine",
               "age_group": "adult_20_27", "experience": "basic", "sun_exposure": "low_sun", "concerns": ["dryness"]}


class CameraSignalTests(SeededTestCase):
    def _scores(self, **fields):
        # Answers that no reading disagrees with (T-zone shine, a mild reaction).
        result = run_skin_engine(qd(**dict(DRY_ANSWERS, after_hours="oily_tzone", after_wash="normal", reaction="slight", **fields)))
        return result["scores"]

    def test_bands_match_the_server_module(self):
        self.assertEqual(tuple(CAMERA_BANDS), tuple(camera.BANDS))
        self.assertEqual(set(CAMERA_FIELDS.values()), {f"camera_{name}" for name in camera.THRESHOLDS})

    def test_only_redness_adds_weight(self):
        # CAM-1 (Sprint 3 decision 1): cautious-only. Redness (which makes a
        # routine gentler) adds its weight; shine, under-eye darkness and uneven
        # tone are display-only and add nothing.
        base = self._scores()
        mild = self._scores(camera_redness="mild")
        marked = self._scores(camera_redness="marked")
        self.assertEqual(mild["sensitivity"] - base["sensitivity"], 1)
        self.assertEqual(marked["sensitivity"] - base["sensitivity"], 2)
        for signal in ("oiliness", "dark_circles", "uneven_tone"):
            for band in ("mild", "marked"):
                self.assertEqual(self._scores(**{f"camera_{signal}": band}), base, (signal, band))

    def test_camera_weighs_less_than_the_users_own_choice(self):
        from skin.logic import CAMERA_WEIGHTS, SIGNAL_WEIGHTS
        self.assertLess(max(CAMERA_WEIGHTS.values()), SIGNAL_WEIGHTS["user_select"])

    def test_bad_bands_are_ignored(self):
        self.assertEqual(self._scores(camera_oiliness="huge", camera_redness="<script>"), self._scores())

    def test_disagreeing_reading_scores_nothing(self):
        data = dict(DRY_ANSWERS, camera_oiliness="marked")
        self.assertEqual([d["signal"] for d in camera_disagreements(data)], ["oiliness"])
        with_photo = run_skin_engine(qd(**data))
        without = run_skin_engine(qd(**DRY_ANSWERS))
        self.assertEqual(with_photo["scores"], without["scores"])
        self.assertEqual(with_photo["skin_type"], without["skin_type"])
        self.assertEqual(with_photo["confidence"]["score"], without["confidence"]["score"] - 15)

    def test_camera_mode_uses_shine_for_after_hours_once(self):
        result = run_skin_engine(qd(**dict(CAMERA_MODE, camera_oiliness="marked")))
        self.assertFalse(result["error"])
        self.assertTrue(result["camera"]["after_hours_from_camera"])
        answered = run_skin_engine(qd(**dict(CAMERA_MODE, after_hours="oily_tzone", pores="not_visible")))
        # Marked shine stands in only as T-zone oil (capped), and is not counted a second time.
        self.assertEqual(result["skin_type"], answered["skin_type"])
        self.assertEqual(result["scores"]["oiliness"], answered["scores"]["oiliness"])

    def test_logic_still_imports_no_models(self):
        tree = ast.parse((Path(settings.BASE_DIR) / "skin" / "logic.py").read_text(encoding="utf-8"))
        imported = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        self.assertFalse([m for m in imported if "models" in m])

    def test_calculate_concerns_without_camera_is_unchanged(self):
        data = {"after_wash": "oily", "after_hours": "very_oily", "concerns": ["acne"]}
        scores = calculate_concerns(data, "Oily", [], 5, 0, {}, "adult_20_27")
        self.assertEqual(scores["oiliness"], 2)


class ConfirmScreenTests(SeededTestCase):
    def test_camera_mode_post_works_end_to_end(self):
        response = Client().post(reverse("skin_form"), with_consent(dict(
            CAMERA_MODE, capture_mode="camera", camera_oiliness="mild", camera_redness="none",
            camera_dark_circles="mild", camera_uneven_tone="none")))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "skin_profile/confirm.html")
        self.assertContains(response, 'data-testid="camera-readings"')
        self.assertContains(response, "instead of asking how your skin looks after a few hours")
        self.assertNotContains(response, 'data-testid="camera-disagreements"')

    def test_disagreement_asks_keep_or_change(self):
        response = Client().post(reverse("skin_form"), with_consent(dict(DRY_ANSWERS, camera_oiliness="marked")))
        self.assertContains(response, "Your photo shows more shine than you described. Keep or change?")
        html = response.content.decode()
        block = html[html.index('data-testid="camera-disagreement"'):]
        form = block[:block.index("</form>")]
        self.assertIn('name="after_hours" value="oily_tzone"', form)
        self.assertNotIn('name="after_hours" value="dry"', form)
        self.assertEqual(len(re.findall(r'name="concerns"', form)), 1)
        self.assertIn('name="consent" value="yes"', form)

    def test_using_the_photo_reading_clears_the_disagreement(self):
        changed = with_consent(dict(DRY_ANSWERS, camera_oiliness="marked", after_hours="oily_tzone"))
        response = Client().post(reverse("skin_form"), changed)
        self.assertNotContains(response, 'data-testid="camera-disagreements"')

    def test_redness_disagreement_links_back_to_the_answers(self):
        answers = dict(DRY_ANSWERS, after_wash="normal", after_hours="normal", camera_redness="marked")
        response = Client().post(reverse("skin_form"), with_consent(answers))
        self.assertContains(response, "Your photo shows more redness than you described. Keep or change?")
        self.assertContains(response, "My skin does react a little")

    def test_posted_after_hours_source_is_ignored(self):
        honest = run_skin_engine(qd(**dict(DRY_ANSWERS, camera_oiliness="marked")))
        spoofed = run_skin_engine(qd(**dict(DRY_ANSWERS, camera_oiliness="marked", after_hours_source="camera")))
        self.assertEqual(spoofed["confidence"], honest["confidence"])
        self.assertFalse(spoofed["camera"]["after_hours_from_camera"])

    def test_less_shine_offers_no_swap(self):
        # CAM-1 healthcare review L6: less shine in one photo is not evidence of
        # normal skin, so nothing is suggested; the user is asked to check the answer.
        data = dict(DRY_ANSWERS, after_wash="oily", after_hours="very_oily", camera_oiliness="none")
        [d] = camera_disagreements(data)
        self.assertEqual((d["signal"], d["field"], d["suggested"]), ("oiliness", "", ""))
        self.assertIn("less shine", d["message"])
        self.assertIn("after-hours answer", d["message"])

    def test_two_disagreements_cost_thirty(self):
        base = run_skin_engine(qd(**DRY_ANSWERS))["confidence"]["score"]
        both = run_skin_engine(qd(**dict(DRY_ANSWERS, camera_oiliness="marked", camera_redness="marked")))
        self.assertEqual(len(both["camera"]["disagreements"]), 2)
        self.assertEqual(both["confidence"]["score"], max(0, base - 30))

    def test_using_the_photo_reading_end_to_end(self):
        first = Client().post(reverse("skin_form"), with_consent(dict(DRY_ANSWERS, camera_oiliness="marked")))
        html = first.content.decode()
        block = html[html.index('data-testid="camera-disagreement"'):]
        form = block[:block.index("</form>")]
        fields = {}
        for name, value in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', form):
            fields.setdefault(name, []).append(value)
        again = Client().post(reverse("skin_form"), fields)
        self.assertNotContains(again, 'data-testid="camera-disagreements"')
        self.assertGreater(again.context["confidence"]["score"], first.context["confidence"]["score"])

    def test_bands_are_saved_and_the_routine_regenerates(self):
        user = get_user_model().objects.create_user(
            first_name="C", last_name="M", email="cam@example.com", username="cam", phone_number="01700000009", password="x-Pass-12345")
        client = Client()
        client.force_login(user)
        client.post(reverse("confirm_result"), with_consent(dict(CAMERA_MODE, camera_oiliness="marked", camera_redness="mild")))
        profile = UserSkinProfile.objects.get(linked_user=user)
        self.assertEqual(profile.raw_input["camera_oiliness"], ["marked"])
        self.assertNotIn("after_hours", profile.raw_input)
        regenerated = _regenerate_result(profile)
        self.assertTrue(regenerated["camera"]["after_hours_from_camera"])
        self.assertEqual(regenerated["camera"]["bands"], {"oiliness": "marked", "redness": "mild"})


class ApiCameraModeTests(SeededTestCase):
    def test_camera_only_answers_through_the_api(self):
        body = APIClient().post("/api/v1/skin/analyze/", dict(CAMERA_MODE, camera_oiliness="marked", consent=True), format="json")
        self.assertEqual(body.status_code, 200, body.content)
        self.assertTrue(body.json()["result"]["camera"]["after_hours_from_camera"])

    def test_no_after_hours_and_no_camera_is_a_400(self):
        body = APIClient().post("/api/v1/skin/analyze/", dict(CAMERA_MODE, consent=True), format="json")
        self.assertEqual(body.status_code, 400)
        self.assertIn("after_hours", body.json())

    def test_bad_band_is_a_400(self):
        body = APIClient().post("/api/v1/skin/analyze/", dict(CAMERA_MODE, camera_oiliness="huge", consent=True), format="json")
        self.assertEqual(body.status_code, 400)
