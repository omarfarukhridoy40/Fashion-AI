"""DR-3 django-reviewer follow-up: H1 confirm bound to the checked TxID, H2 admin permissions/audit, H3 grace, H4 reject resets the window, M5-M8, LOW."""

import io
from datetime import timedelta

from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Permission
from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from doctor import rules, services
from doctor.models import Booking
from doctor.tests.helpers import make_slot, make_user
from doctor.tests.test_dr2 import STORAGES, BookingTestCase

TXID = "8N7A6D5C4B"


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class PaymentReviewTest(BookingTestCase):
    def setUp(self):
        super().setUp()
        self.owner = make_user(59, is_staff=True, is_superuser=True)
        self.booking, _ = self.book()
        services.submit_payment(self.booking, TXID)
        self.changelist = reverse("admin:doctor_booking_changelist")

    def test_h1_confirm_shows_the_txid_and_refuses_if_it_changed(self):
        self.client.force_login(self.owner)
        page = self.client.post(self.changelist, {"action": "confirm_payments", "_selected_action": [self.booking.pk]})
        self.assertContains(page, TXID)                   # an intermediate page shows what is being confirmed
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PAID)
        services.submit_payment(self.booking, "ZZZZZZZZZZ")    # the patient changes the TxID meanwhile
        self.client.post(self.changelist, {"action": "confirm_payments", "_selected_action": [self.booking.pk], "post": "yes",
                                           f"txid_{self.booking.pk}": TXID})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PAID)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.changelist, {"action": "confirm_payments", "_selected_action": [self.booking.pk], "post": "yes",
                                               f"txid_{self.booking.pk}": "ZZZZZZZZZZ"})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.CONFIRMED)
        self.assertTrue(LogEntry.objects.filter(object_id=str(self.booking.pk), change_message__icontains="confirmed").exists())

    def test_h2_view_only_staff_cannot_run_actions_and_nobody_deletes(self):
        viewer = make_user(58, is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(codename="view_booking"))
        self.client.force_login(viewer)
        self.client.post(self.changelist, {"action": "confirm_payments", "_selected_action": [self.booking.pk], "post": "yes",
                                           f"txid_{self.booking.pk}": TXID})
        self.client.post(self.changelist, {"action": "cancel_bookings", "_selected_action": [self.booking.pk]})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PAID)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(reverse("admin:doctor_booking_delete", args=[self.booking.pk])).status_code, 403)

    def test_h2_reject_is_audited(self):
        self.client.force_login(self.owner)
        self.client.post(self.changelist, {"action": "reject_payments", "_selected_action": [self.booking.pk]})
        self.assertTrue(LogEntry.objects.filter(object_id=str(self.booking.pk), change_message__icontains=TXID).exists())

    def test_h3_a_late_payment_has_an_hour_of_grace(self):
        late, _ = self.book(user=self.stranger, slot=self.slot2)
        Booking.objects.filter(pk=late.pk).update(created_at=timezone.now() - timedelta(hours=24, minutes=30))
        self.assertEqual(services.release_unpaid(), 0)
        Booking.objects.filter(pk=late.pk).update(created_at=timezone.now() - timedelta(hours=25, minutes=1))
        self.assertEqual(services.release_unpaid(), 1)

    def test_h4_reject_restarts_the_payment_window(self):
        Booking.objects.filter(pk=self.booking.pk).update(created_at=timezone.now() - timedelta(hours=30))
        services.reject_payment(self.booking)
        self.assertEqual(services.release_unpaid(), 0)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PENDING)

    def test_m5_confirm_refuses_a_slot_in_the_past(self):
        Booking.objects.filter(pk=self.booking.pk).update(slot=make_slot(self.doctor, hours=-1))
        self.assertFalse(services.confirm_payment(self.booking, self.owner, TXID))

    def test_m6_owner_told_about_refunds(self):
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            services.cancel_booking(self.booking, by="patient")
        owner = [m for m in mail.outbox if m.to == ["owner@example.test"]]
        self.assertEqual(len(owner), 1)
        self.assertIn("refund", owner[0].subject.lower())
        self.assertNotIn(self.patient.email, owner[0].body)

    def test_m7_submissions_are_capped(self):
        for n in range(rules.MAX_TXID_ATTEMPTS - 1):
            self.assertEqual(services.submit_payment(self.booking, f"AAAAAAAAA{n}"), [])
        self.assertEqual(services.submit_payment(self.booking, "BBBBBBBBBB"), ["attempts"])

    def test_m8_deploy_checks(self):
        from doctor.checks import payment_setup
        with override_settings(ADMINS=[], BKASH_NUMBER=""):
            self.assertEqual(sorted(w.id for w in payment_setup(None)), ["doctor.W002", "doctor.W003"])
        self.assertEqual(payment_setup(None), [])

    def test_low_unicode_lookalikes_are_refused(self):
        self.assertFalse(rules.txid_ok("ıııııııııı"))     # dotless i would upper-case to I
        self.assertTrue(rules.txid_ok("8n7a6d5c4b"))

    def test_release_is_still_run_by_the_command(self):
        Booking.objects.filter(pk=self.booking.pk).update(status=rules.PENDING, created_at=timezone.now() - timedelta(days=2))
        out = io.StringIO()
        call_command("doctor_reminders", stdout=out)
        self.assertIn("unpaid released: 1", out.getvalue())
