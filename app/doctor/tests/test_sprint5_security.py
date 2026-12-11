"""Sprint 5 security-reviewer follow-up: H1 TxID ledger survives delete-my-data, H2 doctor access ends (unverified,
inactive, or 90 days after), M1 API throttles and email caps, M2 upload size, M3 call-link host shown, M5 SITE_URL check,
L1 patient name hidden before confirmation, L2 one message for a bad or used TxID, L3 only a superuser confirms."""

from datetime import timedelta

from django.contrib.auth.models import Permission
from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse

from doctor import rules, services
from doctor.models import Booking, UsedTxid
from doctor.tests.helpers import make_slot, make_user
from doctor.tests.test_dr2 import STORAGES, BookingTestCase

TXID = "8N7A6D5C4B"


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class SecurityFollowUpTest(BookingTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.owner = make_user(89, is_staff=True, is_superuser=True)
        self.booking, _ = self.book()

    def confirm(self, booking, txid=TXID):
        services.submit_payment(booking, txid)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(services.confirm_payment(booking, self.owner, txid))
        booking.refresh_from_db()
        return booking

    def test_h1_a_txid_stays_used_after_delete_my_data(self):
        self.confirm(self.booking)
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(Booking.objects.exists())
        ledger = UsedTxid.objects.get()
        self.assertNotEqual(ledger.txid_hash, TXID)                 # stored as a hash, with no link to the patient
        # delete-my-data cancels active bookings before deleting them (DR-2 review), so the ledger says cancelled;
        # confirmed_at shows the owner it was paid (the refund trail).
        self.assertEqual((ledger.fee_bdt, ledger.status), (700, rules.CANCELLED))
        self.assertIsNotNone(ledger.confirmed_at)
        again, _ = self.book(slot=self.slot2)
        self.assertEqual(services.submit_payment(again, TXID), ["txid_used"])

    def test_h2_unverified_or_inactive_doctor_loses_patient_details(self):
        self.confirm(self.booking)
        self.assertTrue(services.doctor_sees_details(self.booking))
        self.doctor.verified = False
        self.doctor.save()
        self.booking.refresh_from_db()
        self.assertFalse(services.doctor_sees_details(self.booking))
        self.client.force_login(self.doctor.user)
        self.assertFalse(self.client.get(reverse("api_doctor_booking", args=[self.booking.pk])).json()["details_visible"])
        self.doctor.verified = True
        self.doctor.save()
        self.doctor.user.is_active = False
        self.doctor.user.save()
        self.booking.refresh_from_db()
        self.assertFalse(services.doctor_sees_details(self.booking))

    def test_h2_details_end_90_days_after_the_consultation(self):
        self.confirm(self.booking)
        Booking.objects.filter(pk=self.booking.pk).update(slot=make_slot(self.doctor, hours=-24 * 91))
        self.booking.refresh_from_db()
        self.assertFalse(services.doctor_sees_details(self.booking))

    def test_m1_payment_api_is_throttled(self):
        self.client.force_login(self.patient)
        url = reverse("api_booking_payment", args=[self.booking.pk])
        codes = [self.client.post(url, {"txid": "bad"}, content_type="application/json").status_code for _ in range(12)]
        self.assertIn(429, codes)

    def test_m1_routine_change_emails_are_capped(self):
        sent = [services.notify.booking_email_allowed("routine_changed", self.booking) for _ in range(3)]
        self.assertEqual(sent, [True, False, False])

    @override_settings(MAX_BOOKING_UPLOAD_BYTES=10)
    def test_m2_oversized_upload_is_refused_before_processing(self):
        from doctor.tests.test_dr2 import upload
        self.client.force_login(self.patient)
        response = self.client.post(reverse("api_booking_photos", args=[self.booking.pk]), {"photos": [upload()]})
        self.assertEqual(response.status_code, 413)

    def test_m3_patient_sees_the_link_host(self):
        self.doctor.default_video_link = "https://meet.google.com/abc-defg-hij"
        self.doctor.save()
        self.confirm(self.booking)
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[self.booking.pk])), "meet.google.com")

    def test_m5_site_url_deploy_check(self):
        from doctor.checks import site_url_is_https
        with override_settings(DEBUG=False, SITE_URL="http://localhost:8000"):
            self.assertEqual([w.id for w in site_url_is_https(None)], ["doctor.W004"])
        with override_settings(DEBUG=False, SITE_URL="https://app.example.test"):
            self.assertEqual(site_url_is_https(None), [])

    def test_l1_patient_name_hidden_until_confirmed(self):
        self.assertEqual(services.booking_card(self.booking, for_doctor=True)["patient"]["first_name"], "")
        self.confirm(self.booking)
        self.assertEqual(services.booking_card(self.booking, for_doctor=True)["patient"]["first_name"], self.patient.first_name)

    def test_l2_used_and_bad_txids_read_the_same(self):
        self.assertEqual(services.payment_error_text("txid_used"), services.payment_error_text("txid_unknown"))

    def test_l3_only_a_superuser_confirms_payments(self):
        services.submit_payment(self.booking, TXID)
        staff = make_user(88, is_staff=True)
        for code in ("view_booking", "change_booking"):
            staff.user_permissions.add(Permission.objects.get(codename=code))
        self.client.force_login(staff)
        self.client.post(reverse("admin:doctor_booking_changelist"), {"action": "confirm_payments", "_selected_action": [self.booking.pk],
                                                                      "post": "yes", f"txid_{self.booking.pk}": TXID})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, rules.PAID)
        mail.outbox.clear()
        self.assertEqual(timedelta(days=90), rules.DOCTOR_ACCESS_AFTER)


class SignalsStayConnectedTest(SimpleTestCase):
    """CI bug: the doctor receivers were local functions connected weakly, so outside development they were
    garbage-collected and never ran (no photo file deletes, no TxID ledger)."""

    def test_receivers_survive_garbage_collection(self):
        import gc

        from django.db.models.signals import post_delete, pre_delete

        from doctor.models import BookingPhoto

        gc.collect()
        self.assertTrue(pre_delete._live_receivers(Booking)[0])
        self.assertTrue(post_delete._live_receivers(BookingPhoto)[0])
