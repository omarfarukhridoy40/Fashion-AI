"""FA-2: the style profile (rules, content, web and API)."""

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from fashion import db_access, logic
from fashion.migrations import _content_fa2
from fashion.models import FashionProfile, Palette, ShapeAdvice
from skin import camera
from skin.models import UserSkinProfile


class WomenShapeRulesTest(SimpleTestCase):
    """RS-4a §5.1, one example per row plus the boundaries the research names."""

    def test_each_rule(self):
        cases = [
            ((36, 38, 37, None), "w_diamond"),
            ((44, 42, 40, None), "w_oval"),
            ((36, 26, 36, None), "w_hourglass"),
            ((34, 26, 40, 30), "w_bottom_hourglass"),
            ((40, 29, 36, None), "w_top_hourglass"),
            ((34, 26, 40, 32), "w_spoon"),
            ((34, 30, 38, None), "w_triangle"),
            ((40, 33, 35, None), "w_inverted_triangle"),
            ((35, 30, 36, None), "w_rectangle"),
        ]
        for (bust, waist, hip, high_hip), expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(logic.women_shape(bust, waist, hip, high_hip), expected)

    def test_hip_minus_bust_of_exactly_3_6_is_not_rectangle(self):
        self.assertEqual(logic.women_shape(34.4, 30, 38), "w_triangle")
        self.assertEqual(logic.women_shape(34.5, 30, 38), "w_rectangle")

    def test_high_hip_ratio_splits_bottom_hourglass_and_spoon(self):
        # Inputs arrive rounded to tenths of an inch; 31.0 / 26 = 1.192, 31.1 / 26 = 1.196.
        self.assertEqual(logic.women_shape(34, 26, 40, 31.0), "w_bottom_hourglass")
        self.assertEqual(logic.women_shape(34, 26, 40, 31.1), "w_spoon")

    def test_missing_high_hip_defaults_to_bottom_hourglass(self):
        self.assertEqual(logic.women_shape(34, 26, 40), "w_bottom_hourglass")

    def test_no_rule_matches(self):
        self.assertEqual(logic.women_shape(34, 26, 46), "w_unclassified")


class MenShapeRulesTest(SimpleTestCase):
    def test_each_rule_and_drop_boundaries(self):
        cases = [
            ((40, 40, None), "m_oval"),
            ((38, 34, 40), "m_triangle"),
            ((38, 34, 39.9), "m_trapezoid"),
            ((42, 34, None), "m_inverted_triangle"),
            ((41.9, 34, None), "m_trapezoid"),
            ((38, 34, None), "m_trapezoid"),
            ((37.9, 34, None), "m_rectangle"),
        ]
        for (chest, waist, hip), expected in cases:
            with self.subTest(chest=chest, waist=waist, hip=hip):
                self.assertEqual(logic.men_shape(chest, waist, hip), expected)


class MeasurementCleaningTest(SimpleTestCase):
    def test_cm_converted_to_inches(self):
        inches, problems = logic.clean_measurements("women", {"bust": 91.4, "waist": 66, "hip": 91.4, "high_hip": None}, "cm")
        self.assertEqual(problems, {})
        self.assertEqual(inches, {"bust": 36.0, "waist": 26.0, "hip": 36.0})
        self.assertEqual(logic.body_shape("women", inches), "w_hourglass")

    def test_missing_and_out_of_range(self):
        _, problems = logic.clean_measurements("men", {"chest": 5, "waist": None, "hip": None, "shoulder": None}, "in")
        self.assertEqual(problems, {"chest": "range", "waist": "missing"})

    def test_bust_and_hip_far_apart_asks_about_the_unit(self):
        _, problems = logic.clean_measurements("women", {"bust": 34, "waist": 28, "hip": 60}, "in")
        self.assertEqual(problems, {"hip": "unit_check"})

    def test_implausible_high_hip_is_dropped(self):
        inches, problems = logic.clean_measurements("women", {"bust": 34, "waist": 26, "hip": 40, "high_hip": 45}, "in")
        self.assertEqual(problems, {})
        self.assertNotIn("high_hip", inches)

    def test_missing_required_gives_no_shape(self):
        self.assertIsNone(logic.body_shape("men", {"chest": 40}))


class UndertoneTest(SimpleTestCase):
    def test_rule(self):
        expected = {
            ("warm", "warm"): "warm", ("cool", "cool"): "cool", ("warm", "not_sure"): "warm", ("not_sure", "cool"): "cool",
            ("warm", "cool"): "neutral", ("not_sure", "not_sure"): "neutral", ("cool", "warm"): "neutral",
        }
        for (cloth, metal), tone in expected.items():
            with self.subTest(cloth=cloth, metal=metal):
                self.assertEqual(logic.undertone(cloth, metal), tone)


class CameraDepthBandTest(SimpleTestCase):
    def test_cutoffs(self):
        for value, depth in ((70, "light"), (65, "light"), (64.9, "wheatish"), (59, "wheatish"), (55, "medium"),
                             (50, "tan"), (47, "tan"), (46.9, "deep"), (20, "deep")):
            with self.subTest(value=value):
                self.assertEqual(camera.skin_depth_band(value), depth)

    def test_bands_match_the_fashion_depths(self):
        self.assertEqual(camera.SKIN_DEPTH_BANDS, logic.DEPTHS)


class FashionContentTest(TestCase):
    def test_every_palette_and_shape_is_seeded_with_bangla(self):
        self.assertEqual(Palette.objects.count(), len(logic.DEPTHS) * len(logic.UNDERTONES))
        palettes = db_access.get_palettes()
        for depth in logic.DEPTHS:
            for tone in logic.UNDERTONES:
                palette = palettes[f"{depth}:{tone}"]
                self.assertTrue(palette["best"] and palette["neutral"] and palette["care"] and palette["tip_bn"])
                for colour in palette["best"] + palette["neutral"] + palette["care"]:
                    self.assertRegex(colour["hex"], r"^#[0-9A-F]{6}$")
                    self.assertTrue(colour["name_bn"])
        advice = db_access.get_shape_advice()
        for shape in logic.SHAPES:
            self.assertTrue(advice.get(shape), shape)
            self.assertTrue(all(row["advice_bn"] for row in advice[shape]), shape)

    def test_migrated_content_matches_the_frozen_module(self):
        self.assertEqual(ShapeAdvice.objects.count(), len(_content_fa2.SHAPE_ADVICE))

    def test_content_edit_reaches_the_cache(self):
        db_access.get_shape_advice()
        row = ShapeAdvice.objects.get(shape="m_oval", garment="jacket")
        row.advice = "Edited."
        row.save()
        self.assertIn("Edited.", [tip["advice"] for tip in db_access.get_shape_advice()["m_oval"]])


def _user(email="fa2@example.com", phone="01700000902"):
    return get_user_model().objects.create_user(first_name="F", last_name="B", email=email, username=email.split("@")[0],
                                                phone_number=phone, password="pw-test-12345")


MEASURED = {
    "gender": "women", "persona": "office_women", "occasions": ["office", "eid"], "budget": "mid", "modesty": "modest",
    "city": "dhaka", "shape_method": "measure", "measure_unit": "in", "bust": "36", "waist": "26", "hip": "36",
    "skin_depth": "medium", "cloth_test": "warm", "metal_test": "not_sure", "consent": "on",
}


class FashionProfileWebTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_sign_in_required(self):
        self.client.logout()
        response = self.client.get(reverse("fashion_profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_measured_profile_saves_and_shows_the_result(self):
        response = self.client.post(reverse("fashion_profile"), MEASURED)
        self.assertRedirects(response, reverse("fashion_profile_result"))
        profile = FashionProfile.objects.get(user=self.user)
        self.assertEqual((profile.body_shape, profile.shape_source, profile.undertone), ("w_hourglass", "measured", "warm"))
        self.assertEqual(profile.occasions, ["office", "eid"])  # multi-value field kept whole (getlist)
        self.assertEqual(profile.measurements, {"bust": 36.0, "waist": 26.0, "hip": 36.0})
        page = self.client.get(reverse("fashion_profile_result"))
        self.assertContains(page, "Hourglass")
        self.assertContains(page, 'data-testid="fashion-palette"')
        self.assertContains(page, "saffron")
        self.assertContains(page, 'fill="#F4C430"')

    def test_picked_silhouette_keeps_no_measurements(self):
        data = dict(MEASURED, shape_method="pick", picked_shape="w_triangle")
        self.client.post(reverse("fashion_profile"), data)
        profile = FashionProfile.objects.get(user=self.user)
        self.assertEqual((profile.body_shape, profile.shape_source, profile.measurements), ("w_triangle", "picked", {}))

    def test_a_silhouette_from_the_other_set_is_refused(self):
        response = self.client.post(reverse("fashion_profile"), dict(MEASURED, shape_method="pick", picked_shape="m_oval"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(FashionProfile.objects.exists())

    def test_persona_must_fit_the_clothing_set(self):
        response = self.client.post(reverse("fashion_profile"), dict(MEASURED, persona="office_men"))
        self.assertContains(response, "for the other clothing set")
        self.assertFalse(FashionProfile.objects.exists())

    def test_consent_required(self):
        data = dict(MEASURED)
        del data["consent"]
        self.client.post(reverse("fashion_profile"), data)
        self.assertFalse(FashionProfile.objects.exists())

    def test_skin_camera_reading_prefills_the_depth(self):
        UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", raw_input={"camera_skin_depth": ["tan"]},
                                       consent_version="v1", consent_given_at=timezone.now())
        response = self.client.get(reverse("fashion_profile"))
        self.assertContains(response, 'data-testid="camera-prefill"')
        self.assertContains(response, 'value="tan" checked')
        self.client.post(reverse("fashion_profile"), dict(MEASURED, skin_depth="tan", depth_prefill="tan"))
        self.assertEqual(FashionProfile.objects.get(user=self.user).depth_source, "skin_result")

    def test_no_prefill_without_skin_consent(self):
        UserSkinProfile.objects.create(linked_user=self.user, skin_type="Oily", raw_input={"camera_skin_depth": ["tan"]})
        self.assertNotContains(self.client.get(reverse("fashion_profile")), 'data-testid="camera-prefill"')

    def test_result_in_bangla(self):
        self.client.post(reverse("fashion_profile"), MEASURED)
        self.client.cookies["django_language"] = "bn"
        page = self.client.get(reverse("fashion_profile_result"))
        self.assertNotContains(page, "Colours that suit you")
        self.assertContains(page, "জাফরানি")

    def test_editing_shows_the_saved_answers(self):
        self.client.post(reverse("fashion_profile"), dict(MEASURED, measure_unit="cm", bust="91.4", waist="66", hip="91.4"))
        page = self.client.get(reverse("fashion_profile"))
        self.assertContains(page, 'value="91.4"')


class FashionProfileApiTest(TestCase):
    def setUp(self):
        self.user = _user("fa2api@example.com", "01700000903")
        self.client.force_login(self.user)
        self.url = reverse("api_fashion_profile")

    def test_needs_sign_in(self):
        self.client.logout()
        self.assertIn(self.client.get(self.url).status_code, (401, 403))

    def test_no_profile_yet(self):
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_put_saves_and_returns_the_result(self):
        body = dict(MEASURED, gender="men", persona="office_men", chest=42, waist=34, hip=None, bust=None, consent=True)
        response = self.client.put(self.url, body, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        data = response.json()
        self.assertEqual(data["profile"]["body_shape"], "m_inverted_triangle")
        self.assertEqual(data["profile"]["occasions"], ["office", "eid"])
        self.assertTrue(data["result"]["palette"]["best"])
        self.assertTrue(data["result"]["body_shape"]["advice"])
        self.assertEqual(self.client.get(self.url).json()["profile"]["body_shape"], "m_inverted_triangle")

    def test_invalid_answers_are_400(self):
        response = self.client.put(self.url, dict(MEASURED, gender="other", consent=True), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("gender", response.json()["errors"])

    def test_one_users_profile_is_not_anothers(self):
        self.client.put(self.url, dict(MEASURED, consent=True), content_type="application/json")
        self.client.force_login(_user("other@example.com", "01700000904"))
        self.assertEqual(self.client.get(self.url).status_code, 404)


class ReviewFollowUpTest(TestCase):
    """FA-2 review follow-up: each test failed before its fix."""

    def setUp(self):
        self.user = _user("fa2fix@example.com", "01700000905")
        self.client.force_login(self.user)

    def test_pick_path_saves_without_a_unit(self):
        # JS review H1: choosing "pick" unchecks the unit radios, so no measure_unit is posted.
        data = dict(MEASURED, shape_method="pick", picked_shape="w_rectangle")
        del data["measure_unit"]
        response = self.client.post(reverse("fashion_profile"), data)
        self.assertRedirects(response, reverse("fashion_profile_result"))

    def test_depth_source_is_not_client_controlled(self):
        # Django review M1: a posted depth_prefill must not mark the depth as from the Skin result.
        self.client.post(reverse("fashion_profile"), dict(MEASURED, skin_depth="tan", depth_prefill="tan"))
        self.assertEqual(FashionProfile.objects.get(user=self.user).depth_source, "picked")

    def test_non_object_json_body_is_400(self):
        # Django review M3.
        response = self.client.put(reverse("api_fashion_profile"), [], content_type="application/json")
        self.assertEqual(response.status_code, 400)


class ThresholdRoundingTest(SimpleTestCase):
    """Django review M4: differences of one-decimal inputs must hit the thresholds exactly."""

    def test_women_hip_minus_bust_of_3_6_from_misrounding_floats(self):
        # 33.8 - 30.2 is 3.5999... in binary floats.
        self.assertEqual(logic.women_shape(30.2, 28, 33.8), "w_triangle")

    def test_men_drop_of_8_from_misrounding_floats(self):
        hits = [(w / 10, (w + 80) / 10) for w in range(280, 450) if (w + 80) / 10 - w / 10 < 8]
        waist, chest = hits[0]
        self.assertEqual(logic.men_shape(chest, waist), "m_inverted_triangle")
