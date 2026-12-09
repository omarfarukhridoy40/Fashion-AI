"""
CAM-1 (Sprint 3 decisions 1 and 2).

- The camera is cautious-only: on its own it never adds an active ingredient
  (only redness scores, and a run-twice guard covers the shine stand-in).
- No shine in the photo asks the after-hours question instead of assuming normal.
- Every quiz question offers "Not sure", counted as skipped (confidence drops,
  the camera is suggested).
- Privacy-safe, aggregate-only step drop-off counts.
"""

import itertools
import json

from django.test import TestCase
from django.urls import reverse

from skin.logic import (
    CAMERA_CAUTIOUS_NOTE, CAMERA_GENTLE_KEYS, UNSURE_FIELDS, _immediate_keys, _run_skin_engine_core, run_skin_engine,
)
from skin.models import QuizStepCount

from .helpers import SeededTestCase, qd, with_consent

BANDS = ("none", "mild", "marked")


def _camera_free(fields):
    plain = {k: v for k, v in fields.items() if not k.startswith("camera_")}
    if not plain.get("after_hours"):
        plain["after_hours"] = "normal"
    return plain


class CameraNeverAddsAnActiveTest(SeededTestCase):
    """Exhaustive over the camera + 3 questions answers and every band combination."""

    def _assert_no_added_active(self, fields):
        result = run_skin_engine(qd(**fields))
        if result.get("error"):
            return 0
        baseline = run_skin_engine(qd(**_camera_free(fields)))
        added = _immediate_keys(result["recommendation"]) - _immediate_keys(baseline["recommendation"]) - CAMERA_GENTLE_KEYS
        self.assertFalse(added, (fields, added))
        return 1

    def test_camera_mode(self):
        runs = 0
        for after_wash, reaction, oil, red, dark, tone in itertools.product(
                ("tight", "normal", "oily"), ("fine", "slight", "redness", "burning"), BANDS, BANDS, BANDS, BANDS):
            fields = dict(after_wash=after_wash, reaction=reaction, age_group="adult_28_35", concerns=["acne"],
                          camera_oiliness=oil, camera_redness=red, camera_dark_circles=dark, camera_uneven_tone=tone)
            if oil == "none":
                fields["after_hours"] = "normal"
            runs += self._assert_no_added_active(fields)
        self.assertGreater(runs, 900)

    def test_both_mode(self):
        for after_hours, oil, red, tone in itertools.product(
                ("dry", "normal", "oily_tzone", "very_oily"), BANDS, BANDS, BANDS):
            self._assert_no_added_active(dict(
                after_wash="normal", after_hours=after_hours, pores="visible", flaky="no", reaction="fine",
                experience="advanced", age_group="adult_35_plus", concerns=["pigmentation"],
                camera_oiliness=oil, camera_redness=red, camera_uneven_tone=tone))

    def test_fallback_keeps_photo_readings_and_adds_note(self):
        # Force the guard: a stand-in run that differs from its neutral twin.
        found = None
        for after_wash, conc, exp in itertools.product(("normal", "oily", "tight"), (["acne"], ["comedones"], ["excess_oil"]),
                                                       ("advanced", "intermediate")):
            fields = dict(after_wash=after_wash, reaction="fine", age_group="adult_20_27", experience=exp,
                          concerns=conc, camera_oiliness="marked")
            core = _run_skin_engine_core(qd(**fields))
            neutral = _run_skin_engine_core(qd(**_camera_free(fields)))
            if _immediate_keys(core["recommendation"]) - _immediate_keys(neutral["recommendation"]) - CAMERA_GENTLE_KEYS:
                found = fields
                break
        if found is None:
            self.skipTest("no answer set where the stand-in alone adds an active (the guard is defensive)")
        result = run_skin_engine(qd(**found))
        self.assertTrue(result["camera"]["cautious_fallback"])
        self.assertEqual(result["camera"]["bands"]["oiliness"], "marked")
        self.assertIn(CAMERA_CAUTIOUS_NOTE, result["recommendation"]["notes"])


class NoShineAsksAfterHoursTest(SeededTestCase):
    CAMERA_ANSWERS = dict(after_wash="normal", reaction="fine", age_group="adult_20_27")

    def test_no_shine_needs_the_after_hours_answer(self):
        result = run_skin_engine(qd(**self.CAMERA_ANSWERS, camera_oiliness="none"))
        self.assertTrue(result["error"])
        self.assertEqual(result["missing_fields"], ["after_hours"])

    def test_no_shine_with_answer_works(self):
        result = run_skin_engine(qd(**self.CAMERA_ANSWERS, camera_oiliness="none", after_hours="dry"))
        self.assertFalse(result["error"])
        self.assertFalse(result["camera"]["after_hours_from_camera"])

    def test_shine_still_stands_in(self):
        result = run_skin_engine(qd(**self.CAMERA_ANSWERS, camera_oiliness="mild"))
        self.assertFalse(result["error"])
        self.assertTrue(result["camera"]["after_hours_from_camera"])

    def test_api_requires_after_hours_with_no_shine(self):
        url = reverse("api_skin_analyze")
        body = dict(self.CAMERA_ANSWERS, camera_oiliness="none", consent=True)
        response = self.client.post(url, json.dumps(body), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("after_hours", response.json())
        body["camera_oiliness"] = "marked"
        self.assertEqual(self.client.post(url, json.dumps(body), content_type="application/json").status_code, 200)

    def test_form_asks_after_hours_in_camera_mode_when_no_shine(self):
        html = self.client.get(reverse("skin_form")).content.decode()
        self.assertIn("n === '2' && cameraNoShine()", html)


class NotSureTest(SeededTestCase):
    BASE = dict(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no", reaction="fine",
                experience="basic", age_group="adult_20_27", concerns=["acne"])

    def test_recommended_not_sure_counts_as_skipped(self):
        sure = run_skin_engine(qd(**self.BASE))
        unsure = run_skin_engine(qd(**dict(self.BASE, pores="unsure")))
        self.assertEqual(sure["confidence"]["score"] - unsure["confidence"]["score"], 10)
        self.assertIn("You weren't sure about: pores.", unsure["confidence"]["reasons"])
        self.assertTrue(unsure["confidence"]["suggest_face_scan"])
        self.assertFalse(sure["confidence"]["suggest_face_scan"])

    def test_required_not_sure_is_accepted_and_neutral(self):
        result = run_skin_engine(qd(**dict(self.BASE, after_wash="unsure", after_hours="unsure")))
        self.assertFalse(result["error"])
        # Two "Not sure" answers cost 2 x 10 (other penalties may apply too).
        self.assertLessEqual(result["confidence"]["score"], 80)
        self.assertIn("You weren't sure about: after wash, after hours.", result["confidence"]["reasons"])
        self.assertTrue(result["confidence"]["suggest_face_scan"])

    def test_every_question_offers_not_sure(self):
        html = self.client.get(reverse("skin_form")).content.decode()
        for field in UNSURE_FIELDS:
            self.assertIn(f'name="{field}" id=', html)
            self.assertRegex(html, rf'name="{field}" id="[a-z]+_unsure" value="unsure"')

    def test_api_accepts_not_sure(self):
        body = dict(self.BASE, after_wash="unsure", reaction="unsure", consent=True)
        response = self.client.post(reverse("api_skin_analyze"), json.dumps(body), content_type="application/json")
        self.assertEqual(response.status_code, 200)

    def test_posted_unsure_fields_are_not_trusted(self):
        result = run_skin_engine(qd(**dict(self.BASE, unsure_fields="after_wash")))
        self.assertEqual(result["confidence"]["score"], run_skin_engine(qd(**self.BASE))["confidence"]["score"])


class QuizStepCountTest(TestCase):
    def setUp(self):
        self.url = reverse("api_quiz_step")

    def _post(self, step):
        return self.client.post(self.url, json.dumps({"step": step}), content_type="application/json")

    def test_counts_a_known_step(self):
        self.assertEqual(self._post("3").status_code, 204)
        self.assertEqual(self._post("3").status_code, 204)
        self.assertEqual(QuizStepCount.objects.get(step="3").count, 2)

    def test_unknown_or_server_only_steps_are_refused(self):
        for step in ("99", "<script>", "confirm", "result", ""):
            self.assertEqual(self._post(step).status_code, 400, step)
        self.assertEqual(self.client.post(self.url, "[1]", content_type="application/json").status_code, 400)
        self.assertFalse(QuizStepCount.objects.exists())

    def test_nothing_personal_is_stored(self):
        self._post("camera")
        fields = {f.name for f in QuizStepCount._meta.get_fields()}
        self.assertEqual(fields, {"id", "step", "day", "count"})

    def test_no_session_or_csrf_needed(self):
        from django.test import Client
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url, json.dumps({"step": "1"}), content_type="application/json")
        self.assertEqual(response.status_code, 204)
        self.assertNotIn("sessionid", response.cookies)


class ServerCountsConfirmAndResultTest(SeededTestCase):
    ANSWERS = dict(after_wash="normal", after_hours="normal", pores="visible", flaky="no", reaction="fine",
                   experience="basic", age_group="adult_20_27", concerns=["acne"])

    def test_confirm_and_result_are_counted(self):
        self.client.post(reverse("skin_form"), with_consent(qd(**self.ANSWERS)))
        self.client.post(reverse("confirm_result"), with_consent(qd(**self.ANSWERS)))
        self.assertEqual(QuizStepCount.objects.get(step="confirm").count, 1)
        self.assertEqual(QuizStepCount.objects.get(step="result").count, 1)
