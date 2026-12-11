"""DR-4: video link, the doctor's notes and recommendations (saved for the patient), follow-up email."""

import io
from datetime import timedelta

from django.core import mail
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from doctor import rules, services
from doctor.models import Booking, ConsultationNote
from doctor.tests.helpers import make_doctor, make_slot, make_user
from doctor.tests.test_dr2 import STORAGES, BookingTestCase

TXID = "8N7A6D5C4B"


class VideoRulesTest(SimpleTestCase):
    def test_links(self):
        # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room.
        for good in ("https://meet.google.com/abc-defg-hij", "https://meet.google.com/abc-defg-hij?authuser=1"):
            self.assertTrue(rules.video_link_ok(good), good)
        for bad in ("", "http://meet.google.com/x", "javascript:alert(1)", "https://meet.jit.si/FashionAI-1234", "https://zoom.us/j/123?pwd=x",
                    "https://meet.google.com/", "https://meet.google.com/abc-defg", "https://meet.google.com:8443/abc-defg-hij",
                    "https://meet.google.com.evil.test/abc-defg-hij", "https://evil.test/meet.google.com/abc-defg-hij",
                    "https://meet.google.com/abc-defg-hij#x", "https://x@meet.google.com/abc-defg-hij", "https://user:pw@evil.test/x", "https://meet google.com",
                    "https://localhost/x", "ftp://x.test", "https://" + "a" * 300 + ".test"):
            self.assertFalse(rules.video_link_ok(bad), bad)

    def test_notes_window(self):
        self.assertFalse(hasattr(rules, "jitsi_room"))          # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room.
        now = timezone.now()
        self.assertTrue(rules.can_write_notes(rules.CONFIRMED, now + timedelta(minutes=10), now))
        self.assertFalse(rules.can_write_notes(rules.CONFIRMED, now + timedelta(hours=1), now))
        self.assertFalse(rules.can_write_notes(rules.PAID, now - timedelta(hours=1), now))
        today = timezone.localdate()
        self.assertEqual(rules.follow_up_errors(today, today), ["follow_up"])
        self.assertEqual(rules.follow_up_errors(today + timedelta(days=181), today), ["follow_up"])
        self.assertEqual(rules.follow_up_errors(today + timedelta(days=30), today), [])


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class ConsultationTest(BookingTestCase):
    def setUp(self):
        super().setUp()
        self.owner = make_user(69, is_staff=True, is_superuser=True)
        self.booking, _ = self.book()

    def confirm(self, booking=None):
        booking = booking or self.booking
        services.submit_payment(booking, TXID if booking.pk == self.booking.pk else "QQQQQQQQQQ")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(services.confirm_payment(booking, self.owner, Booking.objects.get(pk=booking.pk).bkash_txid))
        booking.refresh_from_db()
        return booking

    def start_now(self, booking=None):
        """Move the consultation into the just-ended past, so notes can be written and complete the booking
        (DR-4 review M1: notes written before the end keep it confirmed; see test_dr4_review)."""
        booking = booking or self.booking
        Booking.objects.filter(pk=booking.pk).update(slot=make_slot(self.doctor, hours=-1, minutes=30))
        booking.refresh_from_db()
        return booking

    def test_confirming_without_a_default_link_leaves_it_for_the_doctor(self):
        # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room.
        mail.outbox.clear()
        booking = self.confirm()
        self.assertEqual(booking.video_link, "")
        confirmed = [m.body for m in mail.outbox if "confirmed" in m.subject.lower()]
        self.assertTrue(confirmed and all("The call link will be on the booking page" in body for body in confirmed))
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[booking.pk])), 'data-testid="video-pending"')
        self.client.force_login(self.doctor.user)
        self.assertContains(self.client.get(reverse("doctor_booking", args=[booking.pk])), 'data-testid="video-missing"')

    def test_other_video_services_are_refused_with_a_clear_message(self):
        self.confirm()
        self.client.force_login(self.doctor.user)
        response = self.client.post(reverse("doctor_booking_video", args=[self.booking.pk]), {"video_link": "https://zoom.us/j/123"}, follow=True)
        self.assertContains(response, "Only a Google Meet link works here")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.video_link, "")

    def test_doctor_default_link_is_used(self):
        self.doctor.default_video_link = "https://meet.google.com/abc-defg-hij"
        self.doctor.save()
        self.assertEqual(self.confirm().video_link, "https://meet.google.com/abc-defg-hij")

    def test_link_hidden_until_confirmed(self):
        Booking.objects.filter(pk=self.booking.pk).update(video_link="https://meet.jit.si/x")
        self.booking.refresh_from_db()
        self.assertEqual(services.booking_card(self.booking)["video_link"], "")
        self.client.force_login(self.patient)
        self.assertNotContains(self.client.get(reverse("booking_detail", args=[self.booking.pk])), "meet.jit.si")

    def test_doctor_pastes_a_link_web_and_api(self):
        self.confirm()
        self.client.force_login(self.doctor.user)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("doctor_booking_video", args=[self.booking.pk]), {"video_link": "https://meet.google.com/aaa-bbbb-ccc"})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.video_link, "https://meet.google.com/aaa-bbbb-ccc")
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])
        url = reverse("api_doctor_booking_video", args=[self.booking.pk])
        bad = self.client.post(url, {"video_link": "javascript:alert(1)"}, content_type="application/json")
        self.assertEqual(bad.json()["errors"]["codes"], ["video_link"])
        ok = self.client.post(url, {"video_link": ""}, content_type="application/json")
        self.assertEqual(ok.json()["video_link"], "")          # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room. empty: no link until the doctor pastes one

    def test_full_consultation_path_web(self):
        """book → bKash TxID → owner confirms → video link → doctor notes → patient reads them → follow-up email."""
        self.doctor.default_video_link = "https://meet.google.com/abc-defg-hij"        # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room.
        self.doctor.save()
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"txid": TXID})
        self.client.force_login(self.owner)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("admin:doctor_booking_changelist"), {"action": "confirm_payments", "_selected_action": [self.booking.pk],
                                                                          "post": "yes", f"txid_{self.booking.pk}": TXID})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.CONFIRMED)
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[self.booking.pk])), self.booking.video_link)
        self.client.force_login(self.doctor.user)
        page = self.client.get(reverse("doctor_booking", args=[self.booking.pk]))
        self.assertContains(page, "Start the call")
        self.assertContains(page, "15 minutes before")              # too early for notes
        self.start_now()
        follow = timezone.localdate() + timedelta(days=14)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("doctor_booking_notes", args=[self.booking.pk]),
                             {"notes": "Mild acne, no scarring.", "recommendations": "Keep the gentle cleanser.", "follow_up_on": follow.isoformat()})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.COMPLETED)
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[self.booking.pk])), "Keep the gentle cleanser.")
        self.assertContains(self.client.get(reverse("my_bookings")), "Mild acne, no scarring.")
        # Follow-up: not before the date, once on it.
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertEqual(mail.outbox, [])
        ConsultationNote.objects.filter(booking=self.booking).update(follow_up_on=timezone.localdate() - timedelta(days=1))
        out = io.StringIO()
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=out)
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertIn("follow-ups sent: 1", out.getvalue())
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])

    def test_notes_api_and_patient_list(self):
        self.confirm()
        self.start_now()
        self.client.force_login(self.doctor.user)
        url = reverse("api_doctor_booking_consultation", args=[self.booking.pk])
        self.assertEqual(self.client.post(url, {}, content_type="application/json").json()["errors"]["codes"], ["empty"])
        self.assertEqual(self.client.post(url, {"notes": "x", "follow_up_on": "2026-02-30"}, content_type="application/json").status_code, 400)
        self.assertEqual(self.client.post(url, {"notes": "x" * 5001}, content_type="application/json").json()["errors"]["codes"], ["notes"])
        ok = self.client.post(url, {"notes": "Rosacea signs.", "recommendations": "Avoid heat."}, content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual((ok.json()["status"], ok.json()["consultation"]["recommendations"]), (rules.COMPLETED, "Avoid heat."))
        edit = self.client.post(url, {"notes": "Rosacea signs, mild.", "recommendations": "Avoid heat."}, content_type="application/json")
        self.assertEqual(edit.json()["consultation"]["notes"], "Rosacea signs, mild.")
        self.client.force_login(self.patient)
        mine = self.client.get(reverse("api_my_consultations")).json()["consultations"]
        self.assertEqual([(c["booking_id"], c["notes"]) for c in mine], [(self.booking.pk, "Rosacea signs, mild.")])
        self.assertEqual(self.client.get(reverse("api_booking", args=[self.booking.pk])).json()["consultation"]["notes"], "Rosacea signs, mild.")

    def test_idor(self):
        self.confirm()
        self.start_now()
        services.save_consultation(self.booking, "Private note", "Private advice")
        other_doctor = make_doctor(77)
        for user in (self.stranger, other_doctor.user):
            self.client.force_login(user)
            for name in ("api_doctor_booking_consultation", "api_doctor_booking_video"):
                self.assertEqual(self.client.post(reverse(name, args=[self.booking.pk]), {"notes": "x", "video_link": ""},
                                                  content_type="application/json").status_code, 404, (user, name))
            for name in ("doctor_booking_notes", "doctor_booking_video"):
                self.assertEqual(self.client.post(reverse(name, args=[self.booking.pk]), {"notes": "x"}).status_code, 404)
            self.assertEqual(self.client.get(reverse("api_booking", args=[self.booking.pk])).status_code, 404)
            self.assertEqual(self.client.get(reverse("api_my_consultations")).json()["consultations"], [])
        self.client.force_login(self.patient)       # the patient can't write the doctor's notes
        self.assertEqual(self.client.post(reverse("api_doctor_booking_consultation", args=[self.booking.pk]), {"notes": "x"},
                                          content_type="application/json").status_code, 404)
        self.client.logout()
        self.assertIn(self.client.get(reverse("api_my_consultations")).status_code, (401, 403))

    def test_notes_not_before_confirmation_nor_on_a_cancelled_booking(self):
        self.start_now()
        self.assertEqual(services.save_consultation(self.booking, "x", ""), ["not_allowed"])
        services.cancel_booking(self.booking, by="system")
        self.assertEqual(services.save_consultation(self.booking, "x", ""), ["not_allowed"])

    def test_notes_are_deleted_with_the_patients_data_and_hidden_from_admin(self):
        from django.contrib.admin.sites import site
        self.confirm()
        self.start_now()
        services.save_consultation(self.booking, "Private note", "")
        self.assertNotIn(ConsultationNote, site._registry)
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(ConsultationNote.objects.exists())
