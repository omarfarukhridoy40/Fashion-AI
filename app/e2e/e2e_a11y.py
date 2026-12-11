"""HD-2 accessibility checks that axe-core cannot make: phone navigation, keyboard use, focus, touch targets, language."""

from doctor.tests.helpers import make_user

from .base import DESKTOP, PHONE, E2ETestCase, expect


class PhoneNavigationTest(E2ETestCase):
    def test_signed_in_phone_user_can_reach_the_dashboard_and_log_out(self):
        page = self.page(PHONE, "en", make_user(850))
        page.goto("/doctors/")
        expect(page.locator('nav a[href="/users/dashboard/"]')).to_be_visible()
        expect(page.locator('nav form[action="/users/logout/"] button')).to_be_visible()     # HD-8: logout is a POST form

    def test_signed_out_phone_user_can_log_in(self):
        page = self.page(PHONE, "bn")
        page.goto("/doctors/")
        expect(page.locator('nav a[href="/users/login/"]')).to_be_visible()


class KeyboardTest(E2ETestCase):
    def test_skip_link_and_visible_focus(self):
        page = self.page(DESKTOP, "en")
        page.goto("/doctors/")
        page.keyboard.press("Tab")
        skip = page.locator("a.skip-link")
        expect(skip).to_be_focused()
        expect(skip).to_be_visible()
        page.keyboard.press("Enter")
        self.assertEqual(page.evaluate("document.activeElement.id"), "main")
        page.keyboard.press("Tab")
        outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
        self.assertNotEqual(outline, "none", "the focused control has no visible focus ring")

    def test_quiz_answered_with_the_keyboard_only(self):
        page = self.page(DESKTOP, "en")
        page.goto("/skin/")
        page.locator('[data-mode="quiz"]').focus()
        page.keyboard.press("Enter")
        first = page.locator('input[name="after_wash"]').first
        first.focus()
        page.keyboard.press("Space")
        self.assertTrue(first.is_checked())
        ring = page.evaluate("getComputedStyle(document.querySelector('label[for=\"' + document.activeElement.id + '\"]')).outlineStyle")
        self.assertNotEqual(ring, "none", "a focused quiz option shows no focus ring")
        page.locator("#nextBtn").focus()
        page.keyboard.press("Enter")
        expect(page.locator('#form .step.active[data-step="2"]')).to_be_visible()


class TouchTargetTest(E2ETestCase):
    def test_main_controls_are_44px_on_a_phone(self):
        page = self.page(PHONE, "en", make_user(851))
        for path in ("/doctors/", "/users/dashboard/", "/fashion/", "/challenge/", "/skin/"):
            with self.subTest(path=path):
                page.goto(path)
                self.assert_touch_targets(page, path, "nav a, a.btn, button.btn, .btn-primary, .mode-opt, .lang-switch button")


class PageSweepTest(E2ETestCase):
    """HD-2: the pages no flow passes through, scanned in English and Bangla on a phone."""

    PUBLIC = ["/", "/users/login/", "/users/register/", "/occasions/eid-look/", "/bn/occasions/wedding-guest/", "/doctors/"]
    SIGNED_IN = ["/users/dashboard/", "/skin/trends/", "/skin/trends/check/", "/fashion/", "/fashion/shoes/", "/bookings/", "/share/",
                 "/challenge/"]

    def test_pages(self):
        from doctor.tests.helpers import make_doctor
        doctor = make_doctor(860)
        staff = make_user(861, is_staff=True)
        for lang in ("en", "bn"):
            anon = self.page(PHONE, lang)
            for path in self.PUBLIC:
                with self.subTest(path=path, lang=lang):
                    self.assertEqual(anon.goto(path).status, 200)
                    self.check_page(anon, f"sweep{path}-{lang}")
            user = self.page(PHONE, lang, make_user(862 if lang == "en" else 863))
            for path in self.SIGNED_IN:
                with self.subTest(path=path, lang=lang):
                    self.assertEqual(user.goto(path).status, 200)
                    self.check_page(user, f"sweep{path}-{lang}")
        doc = self.page(DESKTOP, "en", doctor.user)
        self.assertEqual(doc.goto("/doctor/").status, 200)
        self.check_page(doc, "doctor-dashboard")
        admin = self.page(DESKTOP, "en", staff)
        self.assertEqual(admin.goto("/staff/metrics/").status, 200)
        self.check_page(admin, "staff-metrics")


class StandalonePageKeyboardTest(E2ETestCase):
    """HD-2 review: the quiz, confirm and result pages do not extend base.html; they need their own skip link and <main>."""

    def test_skip_link_moves_focus_to_main(self):
        for lang in ("en", "bn"):
            with self.subTest(lang=lang):
                page = self.page(DESKTOP, lang)
                page.goto("/skin/")
                page.keyboard.press("Tab")
                expect(page.locator("a.skip-link")).to_be_focused()
                page.keyboard.press("Enter")
                self.assertEqual(page.evaluate("document.activeElement.id"), "main")
                self.assertEqual(page.evaluate("document.querySelectorAll('main').length"), 1)
                page.keyboard.press("Tab")
                width = page.evaluate("parseFloat(getComputedStyle(document.activeElement).outlineWidth)")
                self.assertGreaterEqual(width, 2, "the next control has no visible focus ring")
