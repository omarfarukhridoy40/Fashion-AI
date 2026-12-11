"""
Sprint 5 'done when' (docs/plans/run-sprints-3-5.md): with a test doctor account, end to end over the web and the API:
book → pay by bKash TxID → the owner confirms in the admin → video link → doctor notes → follow-up email,
and a doctor's routine change shows for the patient on the web and via the API.
"""

import io
from datetime import timedelta

from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from doctor import rules
from doctor.models import Booking, ConsultationNote, Slot
from doctor.tests.helpers import make_doctor, make_user
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

TXID = "9X8Y7Z6W5V"


@override_settings(BKASH_NUMBER="01700000000", ADMINS=[("Owner", "owner@example.test")])
class Sprint5AcceptanceTest(SeededTestCase):
    def test_end_to_end(self):
        doctor = make_doctor(240, name="Dr. Test Dermatologist")
        patient = make_user(241)
        owner = make_user(249, is_staff=True, is_superuser=True)

        # The patient has a skin result, from the red-flag entry point.
        self.client.force_login(patient)
        result = self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="I have painful cystic acne")))
        self.assertContains(result, f'href="{reverse("book_dermatologist")}"')
        self.assertContains(self.client.get(reverse("dashboard")), 'data-testid="red-flag-badge"')

        # The doctor publishes a time (API).
        self.client.force_login(doctor.user)
        start = (timezone.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        made = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": start.isoformat(), "minutes": 30}, content_type="application/json")
        self.assertEqual(made.status_code, 201, made.content)
        slot = Slot.objects.get(doctor=doctor)

        # Book with the skin result shared (API), then pay by bKash TxID (web).
        self.client.force_login(patient)
        self.assertRedirects(self.client.get(reverse("book_dermatologist")), reverse("doctor_list"), fetch_redirect_response=False)
        self.assertContains(self.client.get(reverse("doctor_list")), "Dr. Test Dermatologist")
        with self.captureOnCommitCallbacks(execute=True):
            booked = self.client.post(reverse("api_bookings"), {"doctor_id": doctor.pk, "slot_id": slot.pk, "reason": "Cysts on the jaw",
                                                                "share_result": True, "consent": True}, content_type="application/json")
        self.assertEqual(booked.status_code, 201, booked.content)
        booking = Booking.objects.get(pk=booked.json()["id"])
        self.assertIn("01700000000", mail.outbox[-1].body)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("booking_detail", args=[booking.pk]), {"txid": TXID})
        booking.refresh_from_db()
        self.assertEqual(booking.status, rules.PAID)

        # The owner confirms in the admin; the call link appears for both.
        # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room. The doctor's default Meet link is used.
        booking.doctor.default_video_link = "https://meet.google.com/abc-defg-hij"
        booking.doctor.save()
        self.client.force_login(owner)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("admin:doctor_booking_changelist"), {"action": "confirm_payments", "_selected_action": [booking.pk],
                                                                          "post": "yes", f"txid_{booking.pk}": TXID})
        booking.refresh_from_db()
        self.assertEqual(booking.status, rules.CONFIRMED)
        self.assertEqual(booking.video_link, "https://meet.google.com/abc-defg-hij")
        self.client.force_login(patient)
        self.assertEqual(self.client.get(reverse("api_booking", args=[booking.pk])).json()["video_link"], booking.video_link)

        # The doctor sees the shared result, changes the routine (API) and, after the call, writes notes (web).
        self.client.force_login(doctor.user)
        detail = self.client.get(reverse("api_doctor_booking", args=[booking.pk])).json()
        self.assertTrue(detail["shared_result"]["red_flag"])
        changed = self.client.post(reverse("api_doctor_booking_routine", args=[booking.pk]),
                                   {"part": "night", "action": "add", "step_type": "Treatment", "instruction": "Azelaic acid 15% gel, thin layer"},
                                   content_type="application/json")
        self.assertEqual(changed.status_code, 200, changed.content)
        Slot.objects.filter(pk=slot.pk).update(starts_at=timezone.now() - timedelta(minutes=45))
        follow_up = timezone.localdate() + timedelta(days=28)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("doctor_booking_notes", args=[booking.pk]),
                             {"notes": "Nodular acne on the jaw.", "recommendations": "Use the gel at night; see me in 4 weeks.",
                              "follow_up_on": follow_up.isoformat()})
        booking.refresh_from_db()
        self.assertEqual(booking.status, rules.COMPLETED)

        # The patient reads the notes and sees the doctor's change on the web and via the API.
        self.client.force_login(patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[booking.pk])), "see me in 4 weeks")
        page = self.client.get(reverse("my_routine"))
        self.assertContains(page, "Azelaic acid 15% gel, thin layer")
        self.assertContains(page, "Added by Dr. Test Dermatologist")
        night = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]["night"]
        self.assertIn(("Azelaic acid 15% gel, thin layer", "Dr. Test Dermatologist"),
                      [(s["instruction"], s.get("changed_by")) for s in night])

        # Follow-up email on the date.
        ConsultationNote.objects.filter(booking=booking).update(follow_up_on=timezone.localdate() - timedelta(days=1))
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertEqual([m.to for m in mail.outbox], [[patient.email]])
