"""
Follow-up 4 (security review MEDIUM): bound user input.
- plain_text_input is analysed only up to 1,000 characters.
- Each stored raw_input value is capped, as are values per field and fields.
- DATA_UPLOAD_MAX_MEMORY_SIZE is set; the textarea has maxlength.
"""

from django.conf import settings
from django.test import Client, override_settings
from django.urls import reverse

from skin.logic import PLAIN_TEXT_MAX_CHARS, run_skin_engine
from skin.models import UserSkinProfile
from skin.views import RAW_INPUT_MAX_FIELDS, RAW_INPUT_MAX_VALUE_CHARS, RAW_INPUT_MAX_VALUES

from .helpers import SeededTestCase, qd, with_consent

BASE = dict(after_wash="oily", after_hours="very_oily", pores="visible", flaky="no", reaction="fine",
            age_group="adult_20_27", experience="basic", sun_exposure="medium_sun", concerns=["acne"])


class PlainTextCapTest(SeededTestCase):
    def test_text_past_the_cap_is_ignored(self):
        self.assertEqual(PLAIN_TEXT_MAX_CHARS, 1000)
        late = "x " * 600 + "cystic acne"
        early = "cystic acne " + "x " * 600
        self.assertIsNone(run_skin_engine(qd(**dict(BASE, plain_text_input=late)))["red_flag"])
        self.assertIsNotNone(run_skin_engine(qd(**dict(BASE, plain_text_input=early)))["red_flag"])


class RawInputCapTest(SeededTestCase):
    def test_stored_values_fields_and_lengths_are_capped(self):
        data = dict(BASE, confirmed="true", plain_text_input="a" * 5000)
        data["concerns"] = ["acne"] * 50
        data.update({f"junk_{i}": "y" for i in range(100)})
        response = Client().post(reverse("confirm_result"), with_consent(data))
        self.assertEqual(response.status_code, 200)
        raw = UserSkinProfile.objects.latest("id").raw_input
        self.assertLessEqual(len(raw), RAW_INPUT_MAX_FIELDS)
        for key in ("after_wash", "after_hours", "plain_text_input", "concerns"):
            self.assertIn(key, raw)
        for values in raw.values():
            self.assertLessEqual(len(values), RAW_INPUT_MAX_VALUES)
            self.assertTrue(all(len(v) <= RAW_INPUT_MAX_VALUE_CHARS for v in values))
        self.assertEqual(len(raw["plain_text_input"][0]), RAW_INPUT_MAX_VALUE_CHARS)


class UploadLimitTest(SeededTestCase):
    def test_upload_limit_is_set(self):
        self.assertLessEqual(settings.DATA_UPLOAD_MAX_MEMORY_SIZE, 262144)

    @override_settings(DATA_UPLOAD_MAX_MEMORY_SIZE=1024)
    def test_oversized_post_is_rejected(self):
        response = Client().post(reverse("confirm_result"), with_consent(dict(BASE, confirmed="true", plain_text_input="a" * 5000)))
        self.assertEqual(response.status_code, 400)

    def test_textarea_has_maxlength(self):
        html = Client().get(reverse("skin_form")).content.decode()
        self.assertIn('maxlength="1000"', html)
