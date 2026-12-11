"""FC-2: skin/camera.py (server-side checks of on-device measurements) and its parity with measure.js."""

import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from skin import camera

JS = (Path(settings.BASE_DIR) / "static" / "skin" / "camera" / "measure.js").read_text(encoding="utf-8")


def payload(**measurements):
    base = {
        "tzone_shine_fraction": 0.0, "tzone_l_mean": 60.0, "tzone_a_mean": 12.0,
        "cheek_l_mean": 62.0, "cheek_a_mean": 12.0, "cheek_l_std": 1.0, "under_eye_l_mean": 62.0,
    }
    base.update(measurements)
    return {
        "version": camera.MEASUREMENT_VERSION,
        "measurements": base,
        "quality": {"brightness": 140, "sharpness": 300, "yaw": 0, "pitch": 0, "roll": 0, "face_width_ratio": 0.5},
    }


class BandTests(SimpleTestCase):
    def test_band_edges(self):
        self.assertEqual(camera.band(0.019, (0.02, 0.06)), "none")
        self.assertEqual(camera.band(0.02, (0.02, 0.06)), "mild")
        self.assertEqual(camera.band(0.06, (0.02, 0.06)), "marked")

    def test_clear_skin_is_none_everywhere(self):
        result = camera.analyse_camera_payload(payload())
        self.assertTrue(result["quality_ok"])
        # FA-2: camera_skin_depth is a depth band for the Fashion palette, not a signal band.
        self.assertEqual({value for key, value in result["form_fields"].items() if key != "camera_skin_depth"}, {"none"})

    def test_each_signal(self):
        result = camera.analyse_camera_payload(payload(
            tzone_shine_fraction=0.03,            # mild shine
            cheek_a_mean=19.0,                    # cheeks 7 a* redder than the T-zone: marked
            under_eye_l_mean=54.0,                # 8 L* darker than the cheeks: mild
            cheek_l_std=8.0,                      # marked uneven tone
        ))
        self.assertEqual(result["form_fields"], {
            "camera_oiliness": "mild", "camera_redness": "marked",
            "camera_dark_circles": "mild", "camera_uneven_tone": "marked",
            "camera_skin_depth": "wheatish",  # FA-2: cheek L* 62
        })
        self.assertAlmostEqual(result["signals"]["redness"]["value"], 7.0)

    def test_paler_cheeks_are_not_redness(self):
        result = camera.analyse_camera_payload(payload(cheek_a_mean=2.0))
        self.assertEqual(result["form_fields"]["camera_redness"], "none")


class ValidationTests(SimpleTestCase):
    def test_bools_strings_nan_and_inf_are_not_numbers(self):
        for bad in (True, "1", float("nan"), float("inf"), None, [1]):
            with self.assertRaises(camera.CameraDataError) as ctx:
                camera.validate_numbers({"x": bad}, {"x": (0, 1)})
            self.assertIn("x", ctx.exception.errors)

    def test_range_edges(self):
        self.assertEqual(camera.validate_numbers({"x": 0}, {"x": (0, 1)}), {"x": 0.0})
        self.assertEqual(camera.validate_numbers({"x": 1}, {"x": (0, 1)}), {"x": 1.0})
        with self.assertRaises(camera.CameraDataError):
            camera.validate_numbers({"x": 1.0001}, {"x": (0, 1)})

    def test_bad_quality_gives_no_signals(self):
        data = payload()
        data["quality"]["sharpness"] = 5
        result = camera.analyse_camera_payload(data)
        self.assertEqual(result["problems"], ["blurry"])
        self.assertEqual(result["form_fields"], {})
        self.assertEqual(result["messages"], [camera.QUALITY_MESSAGES["blurry"]])


class JsParityTests(SimpleTestCase):
    """measure.js applies the same gate on the phone; the two must not drift."""

    def _js_block(self, name):
        match = re.search(name + r"\s*=\s*\{(.*?)\};", JS, re.S)
        self.assertIsNotNone(match, name)
        return match.group(1)

    def test_version(self):
        self.assertIn(f'MEASUREMENT_VERSION = "{camera.MEASUREMENT_VERSION}"', JS)

    def test_quality_limits(self):
        js = {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", self._js_block("QUALITY_LIMITS"))}
        self.assertEqual(js, camera.QUALITY_LIMITS)

    def test_quality_messages(self):
        js = dict(re.findall(r'(\w+):\s*"([^"]+)"', self._js_block("QUALITY_MESSAGES")))
        self.assertEqual(js, camera.QUALITY_MESSAGES)

    def test_measurement_keys(self):
        match = re.search(r"MEASUREMENT_KEYS\s*=\s*\[(.*?)\];", JS, re.S)
        self.assertEqual(sorted(re.findall(r'"(\w+)"', match.group(1))), sorted(camera.MEASUREMENT_RANGES))
