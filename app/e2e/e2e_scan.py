"""SC-2 (Sprint 13): the label scan page on a 360x800 phone, in English and Bangla, with axe before and after a check."""

from .base import PHONE, E2ETestCase, expect

TOUCH = "a.btn, button.btn, .btn-primary, .lang-switch button"
FIVE_KNOWN = "Aqua, Glycerin, Niacinamide, Zinc PCA, Panthenol"


class ScanPhoneFlowTest(E2ETestCase):
    def test_scan_page_in_english_and_bangla(self):
        for lang in ("en", "bn"):
            with self.subTest(lang=lang):
                page = self.page(PHONE, lang)
                page.goto("/skin/check/scan/")
                expect(page.get_by_test_id("scan-privacy")).to_be_visible()
                self.check_page(page, f"scan-{lang}")
                self.assert_touch_targets(page, f"scan-{lang}", TOUCH)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 360, "the page scrolls sideways")
                # The photo input has no name and sits outside the form: the posted form carries the text only.
                self.assertIsNone(page.get_by_test_id("scan-photo").get_attribute("name"))
                self.assertEqual(page.locator("#sc-form input[type=file]").count(), 0)

                page.get_by_test_id("scan-text").fill("Aqua, Glycerin, Blorb")
                page.get_by_test_id("scan-check").click()
                expect(page.get_by_test_id("scan-retake")).to_be_visible()
                self.check_page(page, f"scan-retake-{lang}")

                page.get_by_test_id("scan-text").fill(FIVE_KNOWN)
                page.get_by_test_id("scan-check").click()
                expect(page.get_by_test_id("answer-card")).to_be_visible()
                self.check_page(page, f"scan-answer-{lang}")
