"""DR-3: bKash Stage A. The patient enters the TxID; the owner confirms in the admin; unpaid bookings are released."""

import io
from datetime import timedelta

from django.contrib.admin.sites import site
from django.core import mail
from django.core.management import call_command
from django.test import RequestFactory, SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from doctor import rules, services
from doctor.models import Booking
from doctor.tests.helpers import make_slot, make_user
from doctor.tests.test_dr2 import STORAGES, BookingTestCase

TXID = "8N7A6D5C4B"


class TxidRulesTest(SimpleTestCase):
    def test_format(self):
        self.assertTrue(rules.txid_ok(TXID))
        self.assertTrue(rules.txid_ok(" 8n7a 6d5c4b "))
        for bad in ("", "8N7A6D5C4", "8N7A6D5C4BX", "8N7A-6D5C4"):
            self.assertFalse(rules.txid_ok(bad), bad)

    def test_unpaid_expiry(self):
        now = timezone.now()
        self.assertFalse(rules.unpaid_expired(rules.PENDING, now - timedelta(hours=23), now + timedelta(days=2), now))
        # DR-3 review H3: release only after PAY_WITHIN plus an hour's grace.
        self.assertFalse(rules.unpaid_expired(rules.PENDING, now - timedelta(hours=24), now + timedelta(days=2), now))
        self.assertTrue(rules.unpaid_expired(rules.PENDING, now - timedelta(hours=25), now + timedelta(days=2), now))
        self.assertTrue(rules.unpaid_expired(rules.PENDING, now - timedelta(hours=1), now, now))
        self.assertFalse(rules.unpaid_expired(rules.PAID, now - timedelta(days=3), now + timedelta(days=2), now))


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class PaymentTest(BookingTestCase):
    def setUp(self):
        super().setUp()
        self.owner = make_user(49, is_staff=True, is_superuser=True)
        self.booking, _ = self.book()

    def admin_action(self, name, queryset):
        admin = site._registry[Booking]
        request = RequestFactory().post("/")
        request.user = self.owner
        admin.message_user = lambda *a, **k: None
        with self.captureOnCommitCallbacks(execute=True):
            getattr(admin, name)(request, queryset)

    def test_booking_page_shows_bkash_instructions_and_the_booked_email_names_the_number(self):
        self.client.force_login(self.patient)
        page = self.client.get(reverse("booking_detail", args=[self.booking.pk]))
        self.assertContains(page, "01700000000")
        self.assertContains(page, "payment-form")
        self.assertIn("01700000000", mail.outbox[0].body)

    def test_without_a_bkash_number_no_payment_form(self):
        with override_settings(BKASH_NUMBER=""):
            self.client.force_login(self.patient)
            page = self.client.get(reverse("booking_detail", args=[self.booking.pk]))
        self.assertNotContains(page, "payment-form")

    def test_full_stage_a_path(self):
        self.client.force_login(self.patient)
        bad = self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"txid": "123"})
        self.assertContains(bad, "10-character")
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("booking_detail", args=[self.booking.pk]), {"txid": "8n7a6d5c4b"})
        self.booking.refresh_from_db()
        self.assertEqual((self.booking.status, self.booking.bkash_txid), (rules.PAID, TXID))
        self.assertEqual(mail.outbox[-1].to, ["owner@example.test"])         # the owner is told there is a payment to check
        self.assertNotIn(self.patient.email, mail.outbox[-1].body)
        # Not confirmed yet: the doctor still can't see the details.
        self.assertFalse(services.booking_card(self.booking, for_doctor=True)["details_visible"])
        mail.outbox.clear()
        self.client.force_login(self.owner)     # the owner confirms the TxID shown on the admin's confirmation page
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("admin:doctor_booking_changelist"), {"action": "confirm_payments", "_selected_action": [self.booking.pk],
                                                                          "post": "yes", f"txid_{self.booking.pk}": TXID})
        self.booking.refresh_from_db()
        self.assertEqual((self.booking.status, self.booking.payment_confirmed_by), (rules.CONFIRMED, self.owner))
        self.assertIsNotNone(self.booking.payment_confirmed_at)
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), sorted([self.patient.email, self.doctor.user.email]))
        self.assertTrue(services.booking_card(self.booking, for_doctor=True)["details_visible"])

    def test_owner_can_only_confirm_submitted_payments(self):
        self.admin_action("confirm_payments", Booking.objects.filter(pk=self.booking.pk))     # still waiting for payment
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PENDING)

    def test_reject_sends_the_patient_back(self):
        services.submit_payment(self.booking, TXID)
        mail.outbox.clear()
        self.admin_action("reject_payments", Booking.objects.filter(pk=self.booking.pk))
        self.booking.refresh_from_db()
        self.assertEqual((self.booking.status, self.booking.bkash_txid), (rules.PENDING, ""))
        self.assertEqual(mail.outbox[0].to, [self.patient.email])

    def test_a_txid_pays_for_one_booking_only(self):
        self.assertEqual(services.submit_payment(self.booking, TXID), [])
        other, errors = self.book(user=self.stranger, slot=self.slot2)
        self.assertEqual(errors, [])
        self.assertEqual(services.submit_payment(other, TXID), ["txid_used"])

    def test_txid_can_be_corrected_before_confirmation_only(self):
        services.submit_payment(self.booking, TXID)
        self.assertEqual(services.submit_payment(self.booking, "AAAAAAAAAA"), [])
        services.confirm_payment(self.booking, self.owner, "AAAAAAAAAA")
        self.assertEqual(services.submit_payment(self.booking, "BBBBBBBBBB"), ["not_allowed"])
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.bkash_txid, "AAAAAAAAAA")

    def test_payment_api(self):
        self.client.force_login(self.patient)
        url = reverse("api_booking_payment", args=[self.booking.pk])
        self.assertEqual(self.client.post(url, {"txid": "nope"}, content_type="application/json").json()["errors"]["codes"], ["txid"])
        ok = self.client.post(url, {"txid": TXID}, content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual((ok.json()["status"], ok.json()["payment"]["txid"]), (rules.PAID, TXID))
        self.client.force_login(self.stranger)
        self.assertEqual(self.client.post(url, {"txid": "CCCCCCCCCC"}, content_type="application/json").status_code, 404)
        self.client.force_login(self.doctor.user)          # the doctor isn't the patient either
        self.assertEqual(self.client.post(url, {"txid": "CCCCCCCCCC"}, content_type="application/json").status_code, 404)

    def test_unpaid_bookings_are_released_and_the_slot_freed(self):
        Booking.objects.filter(pk=self.booking.pk).update(created_at=timezone.now() - timedelta(hours=26))
        paid, _ = self.book(user=self.stranger, slot=self.slot2)
        services.submit_payment(paid, "DDDDDDDDDD")
        Booking.objects.filter(pk=paid.pk).update(created_at=timezone.now() - timedelta(hours=26))
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.booking.refresh_from_db()
        paid.refresh_from_db()
        self.assertEqual((self.booking.status, self.booking.cancelled_by), (rules.CANCELLED, "system"))
        self.assertEqual(paid.status, rules.PAID)             # a submitted payment is never released automatically
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])
        self.assertIn(self.slot.pk, [s["id"] for s in self.client.get(reverse("api_doctor_slots", args=[self.doctor.pk])).json()["slots"]])

    def test_admin_hides_health_data(self):
        admin = site._registry[Booking]
        for field in ("reason", "result_snapshot"):
            self.assertNotIn(field, admin.fields)
        self.client.force_login(self.owner)
        page = self.client.get(reverse("admin:doctor_booking_change", args=[self.booking.pk]))
        self.assertEqual(page.status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:doctor_booking_changelist")).status_code, 200)

    def test_new_slot_for_cancelled_owner_action(self):
        self.admin_action("cancel_bookings", Booking.objects.filter(pk=self.booking.pk))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.cancelled_by, "owner")
        self.assertTrue(make_slot(self.doctor, hours=5))
