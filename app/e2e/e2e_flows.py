"""
HD-1 end-to-end flows on a phone (360×800, touch) and desktop, in English and Bangla. HD-2: each page a flow
reaches is scanned with axe-core (WCAG 2.1 AA) and must have no serious or critical violation (HD-2 turned this on).
"""

from datetime import timedelta

from django.utils import timezone

from doctor import rules
from doctor.models import Booking, Slot
from doctor.tests.helpers import make_doctor, make_slot, make_user
from growth.models import GlowChallenge
from skin.camera import MEASUREMENT_VERSION
from skin.models import CameraScan, UserSkinProfile

from .base import DESKTOP, PHONE, E2ETestCase, expect
from .helpers import NORMAL, RED_FLAG_TEXT, UNSURE, answer_quiz, choose, fill_empty, to_result

TXID = "8K7J6H5G4F"
CAMERA_PAYLOAD = {
    "version": MEASUREMENT_VERSION,
    "measurements": {"tzone_shine_fraction": 0.08, "tzone_l_mean": 60.0, "tzone_a_mean": 12.0, "cheek_l_mean": 62.0,
                     "cheek_a_mean": 13.0, "cheek_l_std": 3.0, "under_eye_l_mean": 58.0},
    "quality": {"brightness": 140.0, "sharpness": 300.0, "yaw": 2.0, "pitch": -3.0, "roll": 1.0, "face_width_ratio": 0.5},
}


# SP-1: the skin flows are three classes so `--parallel` can run them at the same time (a worker takes a whole class).
class SkinFlowTest(E2ETestCase):
    def test_quiz_to_result_to_save(self):
        for n, (device, lang) in enumerate([(PHONE, "en"), (PHONE, "bn"), (DESKTOP, "en"), (DESKTOP, "bn")]):
            with self.subTest(device=device["viewport"]["width"], lang=lang):
                user = make_user(800 + n)
                page = self.page(device, lang, user)
                page.goto("/skin/")
                self.check_page(page, f"quiz-start-{lang}")
                if device is PHONE:
                    self.assert_touch_targets(page, f"quiz-start-{lang}", ".mode-opt")
                answer_quiz(page, NORMAL)
                self.assertEqual(page.evaluate("document.documentElement.lang"), lang)
                self.check_page(page, f"confirm-{lang}")
                to_result(page)
                self.check_page(page, f"result-{lang}")
                self.assertTrue(UserSkinProfile.objects.filter(linked_user=user).exists())
                page.goto("/users/dashboard/")
                self.check_page(page, f"dashboard-{lang}")

    def test_not_sure_answers(self):
        page = self.page(PHONE, "en", make_user(810))
        answer_quiz(page, UNSURE)
        expect(page.locator('[data-testid="confidence-score"]')).to_be_visible()
        to_result(page)
        self.check_page(page, "result-unsure")

    def test_pregnancy(self):
        page = self.page(PHONE, "bn", make_user(811))
        answer_quiz(page, dict(NORMAL, pregnancy="yes"))
        to_result(page)
        expect(page.locator('[data-testid="pregnancy-awareness"]')).to_be_visible()
        self.check_page(page, "result-pregnant-bn")


class SkinAnswersFlowTest(E2ETestCase):
    def test_red_flag(self):
        user = make_user(812)
        page = self.page(PHONE, "en", user)
        answer_quiz(page, NORMAL, text=RED_FLAG_TEXT)
        to_result(page)
        expect(page.locator('[data-testid="red-flag-banner"]')).to_be_visible()
        self.check_page(page, "result-red-flag")
        page.goto("/users/dashboard/")
        expect(page.locator('[data-testid="red-flag-badge"]')).to_be_visible()


class SkinCameraFlowTest(E2ETestCase):
    def test_camera_mode_with_a_fake_camera(self):
        page = self.page(PHONE, "en")
        page.goto("/skin/")
        page.click('[data-mode="camera"]')
        page.wait_for_function("() => { const v = document.querySelector('#cameraStep video'); return v && v.readyState >= 2; }")
        self.check_page(page, "camera")
        page.click("#camSkip")                     # the fallback: questions instead
        expect(page.locator('#form .step.active[data-step="1"]')).to_be_visible()

    def test_camera_scan_is_saved_once_without_the_photo(self):
        """DF-1: a camera check, the questions and the consent box keep exactly one scan: its numbers, no image."""
        user = make_user(814)
        page = self.page(PHONE, "en", user)
        page.goto("/skin/")
        page.click('[data-mode="both"]')
        page.wait_for_function("() => { const v = document.querySelector('#cameraStep video'); return v && v.readyState >= 2; }")
        # The fake camera shows no face, so the check is fed fixed numbers through the same send() a photo uses.
        page.evaluate("p => FaceCapture.send(p)", CAMERA_PAYLOAD)
        expect(page.locator('[data-testid="camera-result"]')).to_be_visible()
        self.assertFalse(CameraScan.objects.exists())                # nothing is kept before the consent box
        # A stray image in the form (as a tampered page might add) is never kept.
        page.evaluate("""() => { const i = document.createElement('input'); i.type = 'hidden'; i.name = 'photo';
                                 i.value = 'data:image/jpeg;base64,/9j/4AAQSkZJRg'; document.getElementById('form').appendChild(i); }""")
        page.click("#nextBtn")
        answer_quiz(page, NORMAL, start=False)
        to_result(page)
        scan = CameraScan.objects.get()
        self.assertEqual(scan.user, user)
        self.assertEqual(scan.numbers, CAMERA_PAYLOAD["measurements"])
        self.assertEqual(scan.bands["oiliness"], "marked")
        stored = " ".join(str(getattr(scan, f.attname)) for f in scan._meta.concrete_fields)
        self.assertNotIn("base64", stored)
        self.assertNotIn("base64", str(UserSkinProfile.objects.get(linked_user=user).raw_input))

    def test_delete_my_data(self):
        user = make_user(813)
        page = self.page(PHONE, "en", user)
        answer_quiz(page, NORMAL)
        to_result(page)
        page.goto("/users/dashboard/")
        with page.expect_navigation():
            page.locator('[data-testid="delete-my-data"] button[type="submit"]').click()
        self.assertFalse(UserSkinProfile.objects.filter(linked_user=user).exists())
        self.check_page(page, "after-delete")


class FashionFlowTest(E2ETestCase):
    def test_profile_to_planner_and_suit_sheet(self):
        user = make_user(820)
        page = self.page(PHONE, "en", user)
        page.goto("/fashion/profile/")
        self.check_page(page, "fashion-profile")
        for name, value in (("gender", "men"), ("persona", "office_men"), ("budget", "mid"), ("modesty", "regular"),
                            ("shape_method", "pick"), ("skin_depth", "medium"), ("cloth_test", "warm"), ("metal_test", "warm")):
            choose(page, name, value)
        page.locator('input[name="occasions"]').first.evaluate("el => el.labels[0].click()")
        page.locator('label:has(input[name="picked_shape"])').locator("visible=true").first.click()
        page.locator('label:has(input[name="consent"])').first.click()
        page.locator('#fashionProfileForm button[type="submit"]').click()
        page.locator('[data-testid="fashion-palette"]').wait_for()
        self.check_page(page, "fashion-result")
        page.goto("/fashion/planner/")
        expect(page.locator('[data-testid="next-items"], [data-testid="nothing-to-buy"]').first).to_be_visible()
        self.check_page(page, "planner")
        page.goto("/fashion/suit/")
        for field, value in (("m_chest", "40"), ("m_height", "68"), ("m_weight", "72"), ("m_waistcoat_length", "25")):
            fill_empty(page, f'#suitForm [name="{field}"]', value)
        page.locator('#suitForm button[type="submit"]').click()
        page.locator('[data-testid="sheet-choices"]').wait_for()
        self.check_page(page, "tailor-sheet")
        page.emulate_media(media="print")
        self.assertTrue(page.pdf(format="A4").startswith(b"%PDF"))      # the printed tailor sheet


class DoctorFlowTest(E2ETestCase):
    def test_booking_to_routine_change(self):
        doctor = make_doctor(830, name="Dr. E2E Dermatologist")
        doctor.default_video_link = "https://meet.google.com/abc-defg-hij"       # S8-5: Google Meet only, no generated room
        doctor.save()
        slot = make_slot(doctor, hours=48, minutes=30)
        patient = make_user(831)
        owner = make_user(832, is_staff=True, is_superuser=True)

        # A patient with a red-flag result books from the result page's entry point and pays by TxID.
        page = self.page(PHONE, "en", patient)
        answer_quiz(page, NORMAL, text=RED_FLAG_TEXT)
        to_result(page)
        page.goto("/book-a-dermatologist/")
        self.check_page(page, "doctor-list")
        page.locator(".dash-card", has_text="Dr. E2E Dermatologist").get_by_role("link").first.click()
        self.check_page(page, "doctor-detail")
        page.locator('[data-testid="doctor-slots"] a.btn').first.click()
        page.locator('label:has([name="share_result"])').click()
        page.locator('label:has([name="consent"])').click()
        self.check_page(page, "book")
        page.locator('[data-testid="booking-form"] button[type="submit"]').click()
        page.locator('[data-testid="payment-form"]').wait_for()
        self.check_page(page, "booking-pay")
        page.fill('[data-testid="payment-form"] [name="txid"]', TXID)
        page.locator('[data-testid="payment-form"] button[type="submit"]').click()
        page.locator('[data-testid="payment-checking"]').wait_for()
        booking = Booking.objects.get(patient=patient)

        # The owner confirms the payment in the admin, through the TxID check page.
        admin = self.page(DESKTOP, "en", owner)
        admin.goto("/admin/doctor/booking/")
        admin.locator(f'input[name="_selected_action"][value="{booking.pk}"]').check()
        admin.select_option('select[name="action"]', "confirm_payments")
        admin.locator('button[name="index"], input[name="index"]').first.click()
        with admin.expect_navigation():
            admin.locator('input[type="submit"][value^="Yes"]').click()
        booking.refresh_from_db()
        self.assertEqual(booking.status, rules.CONFIRMED)

        # Nobody else can open it: another patient gets a 404, not the booking.
        stranger = self.page(PHONE, "en", make_user(833))
        self.assertEqual(stranger.goto(f"/bookings/{booking.pk}/").status, 404)

        # Both sides see the call link.
        page.goto(f"/bookings/{booking.pk}/")
        expect(page.locator(f'a[href="{booking.video_link}"]').first).to_be_visible()
        self.check_page(page, "booking-confirmed")

        # The consultation happens (time moves on), then the doctor changes the routine and writes notes.
        Slot.objects.filter(pk=slot.pk).update(starts_at=timezone.now() - timedelta(minutes=45))
        doc = self.page(DESKTOP, "en", doctor.user)
        doc.goto(f"/doctor/bookings/{booking.pk}/")
        self.check_page(doc, "doctor-booking")
        form = doc.locator('[data-testid="routine-form"]')
        form.locator('[name="part"]').select_option("night")
        form.locator('[name="action"]').select_option("add")
        form.locator('[name="step_type"]').fill("Treatment")
        form.locator('[name="instruction"]').fill("Azelaic acid 15% gel, thin layer")
        with doc.expect_navigation():
            form.locator('button[type="submit"]').click()
        expect(doc.get_by_text("Azelaic acid 15% gel, thin layer").first).to_be_visible()
        notes = doc.locator('[data-testid="doctor-notes"] form')
        notes.locator('[name="notes"]').fill("Nodular acne on the jaw.")
        notes.locator('[name="recommendations"]').fill("Use the gel at night; see me in 4 weeks.")
        with doc.expect_navigation():
            notes.locator('button[type="submit"]').click()
        booking.refresh_from_db()
        self.assertEqual(booking.status, rules.COMPLETED)

        # The patient reads the notes and sees the doctor's change in My routine.
        page.goto(f"/bookings/{booking.pk}/")
        expect(page.get_by_text("see me in 4 weeks")).to_be_visible()
        page.goto("/skin/my-routine/")
        expect(page.get_by_text("Azelaic acid 15% gel, thin layer")).to_be_visible()
        expect(page.get_by_text("Dr. E2E Dermatologist").first).to_be_visible()
        self.check_page(page, "my-routine")

    def test_anonymous_quiz_then_booking_makes_the_account(self):
        # S8-2 (owner decision 2): no account for the quiz or the result; the account is made inside the booking form.
        from django.contrib.auth import get_user_model

        doctor = make_doctor(835, name="Dr. E2E Signup")
        make_slot(doctor, hours=48, minutes=30)
        make_slot(doctor, hours=72, minutes=30)               # one free time per run (the first one is taken by then)
        for n, lang in enumerate(["en", "bn"]):
            with self.subTest(lang=lang):
                email = f"e2e-booking-{lang}@example.test"
                page = self.page(PHONE, lang)                      # nobody signed in
                answer_quiz(page, NORMAL)
                to_result(page)
                self.assertTrue(UserSkinProfile.objects.filter(linked_user__isnull=True).exists())
                page.goto(f"/doctors/{doctor.pk}/")
                page.locator('[data-testid="doctor-slots"] a.btn').first.click()
                page.locator('[data-testid="booking-account"]').wait_for()
                self.check_page(page, f"book-signup-{lang}")
                page.fill('[name="account-name"]', "E2E Patient")
                page.fill('[name="account-email"]', email)
                page.fill('[name="account-phone_number"]', f"0171999000{n}")
                page.fill('[name="account-password"]', "a-long-e2e-passphrase-42")
                page.locator('label:has([name="share_result"])').click()
                page.locator('label:has([name="consent"])').click()
                page.locator('[data-testid="booking-form"] button[type="submit"]').click()
                page.locator('[data-testid="payment-form"]').wait_for()
                patient = get_user_model().objects.get(email=email)
                booking = Booking.objects.get(patient=patient)
                self.assertTrue(booking.share_result)
                self.assertTrue(UserSkinProfile.objects.filter(linked_user=patient).exists())


class GrowthFlowTest(E2ETestCase):
    def test_share_card(self):
        page = self.page(PHONE, "bn", make_user(840))
        answer_quiz(page, NORMAL)
        to_result(page)
        page.goto("/share/")
        self.check_page(page, "share")
        page.locator('[data-testid="share-form"] button[type="submit"], [data-testid="share-form"] input[type="submit"]').first.click()
        image = page.locator('[data-testid="share-preview"] img')
        image.wait_for()
        page.wait_for_function("() => { const i = document.querySelector('[data-testid=share-preview] img'); "
                               "return i && i.complete && i.naturalWidth > 0; }")
        self.check_page(page, "share-preview")

    def test_challenge_check_in(self):
        user = make_user(841)
        page = self.page(PHONE, "en", user)
        answer_quiz(page, NORMAL)
        to_result(page)
        page.goto("/challenge/")
        self.check_page(page, "challenge-start")
        page.locator('[data-testid="challenge-start"] button[type="submit"]').click()
        page.locator('[data-testid="challenge-progress"] button[type="submit"]').click()
        page.locator('[data-testid="done-today"]').wait_for()
        GlowChallenge.objects.filter(user=user).update(started_on=timezone.localdate() - timedelta(days=7))   # a week later
        page.goto("/challenge/")
        checkin = page.locator('[data-testid="challenge-checkin"]')
        checkin.wait_for()
        self.check_page(page, "challenge-checkin")
        choose(page, "change", "better")
        with page.expect_navigation():
            checkin.locator('button[type="submit"]').click()
        self.assertTrue(GlowChallenge.objects.get(user=user).checkins.exists())


class CheckerFlowTest(E2ETestCase):
    """IC-7: search, product page and paste on a phone, English and Bangla (fictional products on example.com)."""

    def test_search_product_and_paste(self):
        from skin.models import Product

        product = Product.objects.create(
            brand="Testbrand", name="Testbrand Calming Gel", variant="50ml", note="", ingredient_key="", is_recommendable=False,
            category_id="moisturiser", inci_raw="Aqua, Glycerin, Niacinamide, Phenoxyethanol", source_url="https://example.com/gel",
            source_kind="retailer", sold_at=["Shopone"], price_min_bdt=500, price_max_bdt=650)
        for n, lang in enumerate(["en", "bn"]):
            with self.subTest(lang=lang):
                user = make_user(850 + n)
                page = self.page(PHONE, lang, user)
                answer_quiz(page, NORMAL)
                to_result(page)
                page.goto("/skin/check/")
                self.check_page(page, f"checker-search-{lang}")
                page.locator('[data-testid="ic-q"]').fill("testbrand calming")
                page.locator('[data-testid="ic-search"]').click()
                page.locator('[data-testid="ic-results"] a').first.click()
                expect(page.locator('[data-testid="ic-product-name"]')).to_have_text(product.name)
                expect(page.locator('[data-testid="ic-label-note"]')).to_be_visible()
                expect(page.locator('[data-testid="ic-verdict"]')).to_be_visible()
                self.check_page(page, f"checker-product-{lang}")
                page.goto("/skin/check/paste/")
                page.locator('[data-testid="ic-inci"]').fill("Aqua, Mercury, Glycerin")
                page.locator('[data-testid="ic-check"]').click()
                expect(page.locator('[data-testid="ic-safety"]')).to_have_attribute("data-level", "banned")
                self.check_page(page, f"checker-paste-{lang}")


class SteroidCheckFlowTest(E2ETestCase):
    """IC-9: search a steroid cream by its exact brand, open it, answer the red-flag check yes, see the booking link (phone)."""

    def test_steroid_brand_red_flag_to_booking(self):
        import datetime

        from skin.models import MedicineProduct

        MedicineProduct.objects.get_or_create(          # load_initial_data seeds it; created here only if it didn't run
            brand="Elocon", form="Cream", strength="1%+0.1%", company="Amico Laboratories Ltd.",
            defaults={"generics": ["econazole nitrate", "triamcinolone acetonide"], "checked_on": datetime.date(2026, 12, 12),
                      "source_url": "https://medex.com.bd/generics/403/econazole-nitrate-triamcinolone-acetonide/brand-names"})
        for lang in ("en", "bn"):
            with self.subTest(lang=lang):
                page = self.page(PHONE, lang)                      # nobody signed in
                page.goto("/skin/check/")
                page.locator('[data-testid="ic-q"]').fill("Elocon")
                page.locator('[data-testid="ic-search"]').click()
                page.locator('[data-testid="ic-medicines"] a').first.click()
                expect(page.locator('[data-testid="ic-medicine-name"]')).to_have_text("Elocon")
                expect(page.locator('[data-testid="ic-safety"]')).to_have_attribute("data-level", "restricted")
                self.check_page(page, f"steroid-medicine-{lang}")
                page.locator('[data-testid="rf-ring-yes"]').check()
                page.locator('[data-testid="rf-spreading-no"]').check()
                page.locator('[data-testid="rf-came_back-no"]').check()
                page.locator('[data-testid="rf-face_or_child-no"]').check()        # IC-9 healthcare review H1: the fourth question
                page.locator('[data-testid="rf-submit"]').click()
                expect(page.locator('[data-testid="rf-result"]')).to_have_attribute("data-outcome", "see_doctor")
                expect(page.locator('[data-testid="rf-book"]')).to_be_visible()
                self.check_page(page, f"steroid-red-flag-{lang}")
                page.locator('[data-testid="rf-book"]').click()
                page.wait_for_url("**/doctors/")


class SunscreenCoachFlowTest(E2ETestCase):
    """IC-10: the sunscreen list (cheapest per day first), then a sunscreen's page with the coach and its cost (phone, axe)."""

    def test_sunscreen_list_to_product_coach(self):
        from skin.models import Product

        common = dict(brand="Testbrand", note="", ingredient_key="", is_recommendable=False, category_id="sunscreen",
                      inci_raw="Aqua, Glycerin, Phenoxyethanol", source_url="https://example.com/sun", source_kind="retailer",
                      sold_at=["Shopone"])
        cheap = Product.objects.create(name="Testbrand Sun Milk SPF 50", variant="100 ml", price_min_bdt=500, price_max_bdt=600, **common)
        Product.objects.create(name="Testbrand Sun Gel SPF 50", variant="50 ml", price_min_bdt=550, price_max_bdt=700, **common)
        for lang in ("en", "bn"):
            with self.subTest(lang=lang):
                page = self.page(PHONE, lang)                      # nobody signed in
                page.goto("/skin/check/")
                page.locator('[data-testid="ss-search-link"] a').click()
                expect(page.locator('[data-testid="ss-list"] li').first).to_contain_text(cheap.name)
                self.check_page(page, f"sunscreen-list-{lang}")
                page.locator('[data-testid="ss-list"] li a').first.click()
                expect(page.locator('[data-testid="ic-product-name"]')).to_have_text(cheap.name)
                expect(page.locator('[data-testid="ss-cost"]')).to_be_visible()
                expect(page.locator('[data-testid="ss-tips"]')).to_be_visible()
                self.check_page(page, f"sunscreen-product-{lang}")


class ProgressFlowTest(E2ETestCase):
    """DF-2: "My skin progress" with two scans of the same measurement version (phone, EN and BN, axe, keyboard)."""

    def test_progress_page_with_two_scans(self):
        from skin.views import CONSENT_VERSION

        user = make_user(815)
        bands = [{"oiliness": "marked", "redness": "mild", "dark_circles": "none", "uneven_tone": "mild"},
                 {"oiliness": "mild", "redness": "mild", "dark_circles": "none", "uneven_tone": "mild"}]
        for days_ago, band in zip((30, 2), bands):
            scan = CameraScan.objects.create(user=user, measurement_version=MEASUREMENT_VERSION, numbers=CAMERA_PAYLOAD["measurements"],
                                             bands=band, quality=CAMERA_PAYLOAD["quality"], consent_version=CONSENT_VERSION)
            CameraScan.objects.filter(pk=scan.pk).update(created_at=timezone.now() - timedelta(days=days_ago))
        for lang in ("en", "bn"):
            with self.subTest(lang=lang):
                page = self.page(PHONE, lang, user)
                page.goto("/skin/progress/")
                expect(page.locator('[data-testid="progress-trend"]')).to_be_visible()
                expect(page.locator('[data-testid="progress-chart"]')).to_have_count(4)
                if lang == "en":
                    expect(page.locator('[data-testid="progress-lines"]')).to_contain_text("T-zone shine: marked → mild since")
                expect(page.locator('[data-testid="progress-light"]')).to_be_visible()
                region = page.locator(".progress-table")
                region.focus()                                 # the table scrolls sideways: reachable by keyboard
                expect(region).to_be_focused()
                self.check_page(page, f"progress-{lang}")
