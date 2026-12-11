"""
HD-4 (Sprint 7) security pass, Sprint 5 code (DR-2, DR-3): the web booking and payment forms had no per-user limit
(the API has booking 20/day and payment 10/hour), so one account could book and cancel with three photos each time,
over and over, on a small server.
"""

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from doctor.models import Booking

from .helpers import make_doctor, make_slot, make_user


@override_settings(BKASH_NUMBER="01700000000", ADMINS=[("Owner", "owner@example.test")])
class WebBookingLimitTest(TestCase):
    def setUp(self):
        cache.clear()
        self.doctor = make_doctor(60)
        self.patient = make_user(61)
        self.client.force_login(self.patient)

    def test_web_booking_stops_after_twenty_a_day(self):
        with self.settings(WEB_BOOKING_LIMIT=(2, 86400)):
            for hours in (24, 30):
                slot = make_slot(self.doctor, hours=hours)
                self.client.post(reverse("doctor_book", args=[self.doctor.pk, slot.pk]), {"reason": "r", "consent": "on"})
            Booking.objects.update(status="cancelled")
            slot = make_slot(self.doctor, hours=36)
            response = self.client.post(reverse("doctor_book", args=[self.doctor.pk, slot.pk]), {"reason": "r", "consent": "on"})
        self.assertEqual(Booking.objects.count(), 2)
        self.assertContains(response, "Too many attempts", status_code=429)      # HD-5: a friendly 429 page

    def test_web_payment_stops_after_ten_an_hour(self):
        slot = make_slot(self.doctor, hours=48)
        self.client.post(reverse("doctor_book", args=[self.doctor.pk, slot.pk]), {"reason": "r", "consent": "on"})
        booking = Booking.objects.get()
        url = reverse("booking_detail", args=[booking.pk])
        for _ in range(10):
            self.client.post(url, {"txid": "123"})
        response = self.client.post(url, {"txid": "8n7a6d5c4b"})
        booking.refresh_from_db()
        self.assertEqual(booking.bkash_txid, "")
        self.assertContains(response, "Too many attempts", status_code=429)      # HD-5: a friendly 429 page
