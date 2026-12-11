"""FC-1: the start screen and camera check on the questionnaire page."""

import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import Client
from django.urls import reverse

from skin.tests.helpers import SeededTestCase, skin_form_source, with_consent


class CapturePageTests(SeededTestCase):
    def setUp(self):
        self.html = skin_form_source()

    def test_retake_back_to_start_and_keyboard_upload(self):
        self.assertIn('id="camRetake"', self.html)
        self.assertIn("getElementById('changeStart').addEventListener('click', backToStart)", self.html)
        self.assertIn("Object.prototype.hasOwnProperty.call(MODE_STEPS, mode)", self.html)
        self.assertNotIn(".cam-upload input{display:none}", self.html)
        js = (Path(settings.BASE_DIR) / "static" / "skin" / "camera" / "capture.js").read_text(encoding="utf-8")
        # stop() bumps the generation, so a start still waiting for the camera gives up and stops the tracks.
        self.assertIn("generation++", js)
        self.assertIn('addEventListener("pagehide", stop)', js)

    def test_three_modes_with_both_recommended(self):
        self.assertIn('data-testid="mode-screen"', self.html)
        modes = re.findall(r'class="mode-opt([^"]*)" data-mode="(\w+)"', self.html)
        self.assertEqual([m for _, m in modes], ["both", "camera", "quiz"])
        self.assertIn("recommended", dict((m, c) for c, m in modes)["both"])

    def test_camera_mode_asks_the_three_questions_and_pregnancy(self):
        self.assertIn("camera: n => ['camera', '1', '6', '7', '12'].includes(n)", self.html)
        for step, name in (("1", "after_wash"), ("6", "reaction"), ("7", "age_group")):
            self.assertRegex(self.html, rf'data-step="{step}"[^>]*data-name="{name}"')
        self.assertIn('name="pregnancy"', self.html)

    def test_camera_step_posts_numbers_to_the_api(self):
        self.assertIn(f'data-endpoint="{reverse("api_skin_camera")}"', self.html)
        for name in ("camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone"):
            self.assertIn(f'<input type="hidden" name="{name}" value="">', self.html)

    def test_photo_upload_can_never_be_submitted(self):
        upload = re.search(r"<input[^>]*id=\"camUpload\"[^>]*>", self.html).group(0)
        self.assertNotIn("name=", upload)
        self.assertNotIn('enctype="multipart/form-data"', self.html)
        self.assertIn('data-testid="camera-privacy"', self.html)

    def test_guidance_overlay_mentions_makeup_light_and_pose(self):
        step = self.html[self.html.index('id="cameraStep"'):self.html.index('id="camSkip"')]
        for words in ("No makeup", "light", "look straight"):
            self.assertIn(words.lower(), step.lower())

    def test_scripts_exist(self):
        for path in ("skin/camera/measure.js", "skin/camera/capture.js"):
            self.assertIn(path, self.html)
            self.assertIsNotNone(finders.find(path), path)

    def test_capture_never_uploads_the_picture(self):
        with open(finders.find("skin/camera/capture.js"), encoding="utf-8") as fh:
            capture = fh.read()
        # Two network calls: the JSON POST of the numbers, and (HD-3, Sprint 7) a GET of the face model, which now
        # downloads in parallel with the wasm instead of inside MediaPipe. The model GET sends nothing.
        self.assertEqual(capture.count("fetch("), 2)
        self.assertEqual(capture.count("fetch(urls.model)"), 1)
        self.assertIn("JSON.stringify(payload)", capture)
        self.assertNotIn("FormData", capture)
        self.assertNotIn("toDataURL", capture)
        self.assertNotIn("toBlob", capture)

    def test_empty_camera_fields_change_nothing(self):
        answers = {"after_wash": "oily", "after_hours": "very_oily", "pores": "visible", "reaction": "fine", "concerns": ["acne"]}
        plain = Client().post(reverse("skin_form"), with_consent(answers))
        with_camera = Client().post(reverse("skin_form"), with_consent(dict(
            answers, capture_mode="quiz", camera_oiliness="", camera_redness="", camera_dark_circles="", camera_uneven_tone="",
        )))
        self.assertEqual(plain.status_code, 200)
        self.assertEqual(plain.context["skin_type"], with_camera.context["skin_type"])
        self.assertEqual(plain.context["top_concerns"], with_camera.context["top_concerns"])
