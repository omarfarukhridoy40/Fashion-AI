"""
HD-5 (Sprint 7) end to end: a slow or dropped connection on the camera and the booking flow, and the offline page.
"""

from doctor.models import Booking
from doctor.tests.helpers import make_doctor, make_slot, make_user

from .base import PHONE, E2ETestCase, expect


class SlowNetworkTest(E2ETestCase):
    def test_camera_check_that_fails_to_load_can_be_retried(self):
        page = self.page(PHONE, "en", service_workers="block")
        page.route("**/face_landmarker.task", lambda route: route.abort("internetdisconnected"))
        page.goto("/skin/?mode=camera")
        page.wait_for_function("() => window.FaceCapture")
        page.evaluate("window.FaceCapture.start()")
        expect(page.locator("#camRetry")).to_be_visible()
        expect(page.locator("#camHint")).to_contain_text("couldn't load")

        page.unroute("**/face_landmarker.task")
        page.click("#camRetry")
        expect(page.locator("#camRetry")).to_be_hidden()
        page.wait_for_function("() => { const t = document.querySelector('#camHint').textContent;"
                               " return t && !t.includes('Loading') && !t.includes(\"couldn't load\"); }", timeout=60000)
        self.check_page(page, "camera-retried")

    def test_booking_form_offline_sends_nothing_then_books_when_back_online(self):
        doctor = make_doctor(850, name="Dr. Offline Test")
        slot = make_slot(doctor, hours=48)
        page = self.page(PHONE, "bn", make_user(851))
        page.goto(f"/doctors/{doctor.pk}/book/{slot.pk}/")
        page.locator('label:has([name="consent"])').click()

        page.context.set_offline(True)
        page.locator('[data-testid="booking-form"] button[type="submit"]').click()
        expect(page.locator("[data-offline-msg]")).to_be_visible()
        self.assertFalse(Booking.objects.exists())
        self.check_page(page, "book-offline")

        page.context.set_offline(False)
        with page.expect_navigation():
            page.locator('[data-testid="booking-form"] button[type="submit"]').click()
        page.locator('[data-testid="payment-form"]').wait_for()
        self.assertEqual(Booking.objects.count(), 1)


class OfflinePageTest(E2ETestCase):
    def test_a_page_that_cannot_load_shows_the_offline_page(self):
        page = self.page(PHONE, "en")
        page.goto("/")
        page.wait_for_function("async () => { const r = await navigator.serviceWorker.ready; return !!r.active && r.active.state === 'activated' &&"
                               " !!(await caches.match('/offline/')); }", timeout=30000)
        page.context.set_offline(True)
        page.goto("/fashion/")
        try:
            expect(page.get_by_role("heading", name="You're offline")).to_be_visible()
        except AssertionError as error:
            state = page.evaluate("async () => ({controller: !!navigator.serviceWorker.controller, online: navigator.onLine,"
                                  " h1: (document.querySelector('h1') || {}).textContent || null})")
            raise AssertionError(f"{error}\nurl={page.url} title={page.title()!r} state={state}") from None
        expect(page.locator("section[lang=bn] h2")).to_have_text("আপনি অফলাইনে আছেন")
        page.context.set_offline(False)
        page.get_by_test_id("offline-retry").click()
        expect(page.locator("h1").first).not_to_have_text("You're offline")
