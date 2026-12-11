"""HD-3 (Sprint 7): the quiz page with ?mode= draws its first screen on the server, so nothing shifts when quiz.js starts."""

import re

from django.test import TestCase


def tag(html, element_id):
    return re.search(rf'<[^>]*\bid="{element_id}"[^>]*>', html).group(0)


class PresetModeFirstScreenTest(TestCase):
    def test_no_mode_shows_the_start_screen(self):
        html = self.client.get("/skin/").content.decode()
        self.assertNotIn("display:none", tag(html, "modeScreen"))
        self.assertIn("display:none", tag(html, "form"))
        self.assertIn("display:none", tag(html, "progWrap"))

    def test_quiz_mode_shows_the_first_question(self):
        html = self.client.get("/skin/?mode=quiz").content.decode()
        self.assertIn("display:none", tag(html, "modeScreen"))
        self.assertNotIn("display:none", tag(html, "form"))
        self.assertNotIn("display:none", tag(html, "progWrap"))
        self.assertRegex(html, r'class="step active" data-step="1"')
        self.assertNotRegex(html, r'class="step active" data-step="camera"')

    def test_camera_modes_show_the_camera_step(self):
        for mode in ("camera", "both"):
            with self.subTest(mode=mode):
                html = self.client.get(f"/skin/?mode={mode}").content.decode()
                self.assertRegex(html, r'class="step active" data-step="camera"')
                self.assertNotRegex(html, r'class="step active" data-step="1"')

    def test_an_unknown_mode_is_ignored(self):
        html = self.client.get("/skin/?mode=<script>").content.decode()
        self.assertNotIn("display:none", tag(html, "modeScreen"))
        self.assertRegex(html, r'class="step active" data-step="1"')

    def test_quiz_scripts_do_not_block_the_first_paint(self):
        html = self.client.get("/skin/").content.decode()
        for script in re.findall(r"<script [^>]*src=[^>]*>", html):
            self.assertIn("defer", script)
