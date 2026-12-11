"""DR-4 django-reviewer follow-up: M1 completion only after the slot ends, M2 bounded edits that tell the patient,
M3 editing keeps a past follow-up date, M4 follow-ups only for live bookings, M5 the default link is checked, L6 no repeat link email."""

import io
from datetime import timedelta

from django.core import mail
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone

from doctor import rules, services
from doctor.models import Booking, ConsultationNote
from doctor.tests.helpers import make_slot, make_user
from doctor.tests.test_dr2 import STORAGES, BookingTestCase


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class ConsultationReviewTest(BookingTestCase):
    def setUp(self):
        super().setUp()
        self.owner = make_user(79, is_staff=True, is_superuser=True)
        self.booking, _ = self.book()
        services.submit_payment(self.booking, "8N7A6D5C4B")
        with self.captureOnCommitCallbacks(execute=True):
            services.confirm_payment(self.booking, self.owner, "8N7A6D5C4B")
        self.booking.refresh_from_db()

    def move(self, hours):
        Booking.objects.filter(pk=self.booking.pk).update(slot=make_slot(self.doctor, hours=hours, minutes=30))
        self.booking.refresh_from_db()

    def test_m1_early_notes_keep_the_booking_confirmed_and_the_link_editable(self):
        self.move(0.1)                                    # starts in 6 minutes
        self.assertEqual(services.save_consultation(self.booking, "Prep note", ""), [])
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.CONFIRMED)
        self.assertEqual(services.set_video_link(self.booking, "https://meet.google.com/aaa-bbbb-ccc"), [])

    def test_m1_completed_once_the_slot_has_ended(self):
        self.move(-1)                                     # ended 30 minutes ago
        services.save_consultation(self.booking, "Done", "")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.COMPLETED)

    def test_m1_early_notes_are_completed_by_the_command_after_the_slot(self):
        self.move(0.1)
        services.save_consultation(self.booking, "Prep note", "")
        Booking.objects.filter(pk=self.booking.pk).update(slot=make_slot(self.doctor, hours=-2, minutes=30))
        call_command("doctor_reminders", stdout=io.StringIO())
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.COMPLETED)

    def test_m2_edits_tell_the_patient_and_stop_after_the_window(self):
        self.move(-1)
        services.save_consultation(self.booking, "First", "")
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(services.save_consultation(self.booking, "Changed", ""), [])
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])
        self.assertNotIn("Changed", mail.outbox[0].body)          # never the note text in an email
        self.move(-(rules.NOTES_EDIT_WINDOW.total_seconds() / 3600) - 2)
        self.assertEqual(services.save_consultation(self.booking, "Too late", ""), ["not_allowed"])

    def test_m3_editing_keeps_a_follow_up_date_that_has_passed(self):
        self.move(-1)
        services.save_consultation(self.booking, "First", "", timezone.localdate() + timedelta(days=3))
        past = timezone.localdate() - timedelta(days=1)
        ConsultationNote.objects.filter(booking=self.booking).update(follow_up_on=past)
        self.assertEqual(services.save_consultation(self.booking, "Typo fixed", "", past), [])
        self.assertEqual(services.save_consultation(self.booking, "x", "", past - timedelta(days=1)), ["follow_up"])

    def test_m4_no_follow_up_for_a_cancelled_booking(self):
        self.move(-1)
        services.save_consultation(self.booking, "x", "", timezone.localdate() + timedelta(days=3))
        ConsultationNote.objects.filter(booking=self.booking).update(follow_up_on=timezone.localdate() - timedelta(days=1))
        Booking.objects.filter(pk=self.booking.pk).update(status=rules.CANCELLED)
        self.assertEqual(services.send_follow_ups(), 0)

    def test_m5_default_link_must_be_https(self):
        self.doctor.default_video_link = "http://meet.example.test/room"
        with self.assertRaises(ValidationError):
            self.doctor.full_clean()
        self.doctor.save()
        other, _ = self.book(user=self.stranger, slot=self.slot2)
        services.submit_payment(other, "QQQQQQQQQQ")
        services.confirm_payment(other, self.owner, "QQQQQQQQQQ")
        other.refresh_from_db()
        self.assertEqual(other.video_link, "")          # S8-5 (owner decision 5): Google Meet only; no generated Jitsi room. An invalid default is never used.

    def test_l6_same_link_is_not_emailed_again(self):
        link = self.booking.video_link
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            services.set_video_link(self.booking, link)
        self.assertEqual(mail.outbox, [])
