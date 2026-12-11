"""DR-2 django-reviewer follow-up: H1 web photos, H2 removing a slot with a cancelled booking, H3 decompression bombs, M1, M3, M5, M7, M8, M10, LOW."""

import io
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from doctor import rules, services
from doctor.models import Booking, BookingPhoto
from doctor.tests.helpers import make_slot
from doctor.tests.test_dr2 import STORAGES, BookingTestCase, upload


@override_settings(STORAGES=STORAGES, ENVIRONMENT="development")
class ReviewFollowUpTest(BookingTestCase):
    def test_h1_web_booking_with_photos(self):
        self.client.force_login(self.patient)
        for n, slot in ((1, self.slot), (3, self.slot2)):
            response = self.client.post(reverse("doctor_book", args=[self.doctor.pk, slot.pk]),
                                        {"consent": "on", "photos": [upload(f"p{i}.jpg") for i in range(n)]})
            self.assertEqual(response.status_code, 302, response.content[:500])
            self.assertEqual(Booking.objects.get(slot=slot).photos.count(), n)

    def test_h2_slot_with_a_cancelled_booking_is_not_removable_and_not_a_500(self):
        booking, _ = self.book()
        services.cancel_booking(booking, by="patient")
        self.assertFalse(services.delete_slot(self.doctor, self.slot.pk))
        self.client.force_login(self.doctor.user)
        self.assertEqual(self.client.delete(reverse("api_doctor_slot", args=[self.slot.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("doctor_slot_delete", args=[self.slot.pk])).status_code, 302)

    def test_h3_huge_pixel_count_is_refused(self):
        out = io.BytesIO()
        Image.new("1", (6000, 6000)).save(out, format="PNG")      # 36 megapixels, a few KB on disk
        self.assertLess(len(out.getvalue()), rules.MAX_PHOTO_BYTES)
        self.assertEqual(self.book(photos=[upload("big.png", out.getvalue(), "image/png")])[1], ["photo_size"])

    def test_png_transparency_becomes_white(self):
        out = io.BytesIO()
        Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(out, format="PNG")
        booking, _ = self.book(photos=[upload("t.png", out.getvalue(), "image/png")])
        with booking.photos.get().image.open("rb") as handle:
            self.assertGreater(Image.open(handle).convert("RGB").getpixel((5, 5))[0], 240)

    def test_m1_files_are_removed_only_after_commit(self):
        booking, _ = self.book(photos=[upload()])
        photo = booking.photos.get()
        storage, name = photo.image.storage, photo.image.name
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            BookingPhoto.objects.filter(pk=photo.pk).delete()
        self.assertTrue(storage.exists(name))          # not yet: the transaction could still roll back
        for callback in callbacks:
            callback()
        self.assertFalse(storage.exists(name))

    def test_m1_storage_error_does_not_break_delete(self):
        booking, _ = self.book(photos=[upload()])
        with mock.patch("django.core.files.storage.FileSystemStorage.delete", side_effect=OSError("bucket down")), \
                self.assertLogs("doctor", "ERROR"), self.captureOnCommitCallbacks(execute=True):
            Booking.objects.filter(pk=booking.pk).delete()
        self.assertFalse(Booking.objects.exists())

    def test_m3_photos_refused_on_a_cancelled_booking(self):
        booking, _ = self.book()
        services.cancel_booking(booking, by="patient")
        self.assertEqual(services.add_photos(booking, [upload()]), ["not_allowed"])

    def test_m5_delete_my_data_tells_the_doctor_about_a_confirmed_booking(self):
        booking, _ = self.book()
        Booking.objects.filter(pk=booking.pk).update(status=rules.CONFIRMED)
        mail.outbox.clear()
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(Booking.objects.exists())
        self.assertIn([self.doctor.user.email], [m.to for m in mail.outbox])

    def test_system_cancel_does_not_repeat_on_a_cancelled_booking(self):
        booking, _ = self.book()
        self.assertTrue(services.cancel_booking(booking, by="patient"))
        self.assertFalse(services.cancel_booking(booking, by="system"))

    def test_m7_missing_photo_file_is_a_404(self):
        booking, _ = self.book(photos=[upload()])
        photo = booking.photos.get()
        photo.image.storage.delete(photo.image.name)
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("booking_photo", args=[booking.pk, photo.pk])).status_code, 404)

    def test_m8_in_memory_or_subclassed_disk_storage_counts_as_no_object_storage(self):
        from doctor.checks import photos_enabled
        for backend in ("django.core.files.storage.InMemoryStorage", "django.core.files.storage.FileSystemStorage"):
            with override_settings(ENVIRONMENT="staging", STORAGES=dict(STORAGES, private={"BACKEND": backend})):
                self.assertFalse(photos_enabled(), backend)

    def test_m10_no_reminder_for_a_booking_cancelled_meanwhile(self):
        soon = make_slot(self.doctor, hours=20)
        booking = Booking.objects.create(patient=self.patient, doctor=self.doctor, slot=soon, fee_bdt=500, consent_at=soon.starts_at,
                                         status=rules.CONFIRMED)
        real_filter = Booking.objects.filter

        def cancel_then_filter(*args, **kwargs):     # the booking is cancelled between the select and the claim
            if "reminder_sent_at__isnull" in kwargs and "pk" in kwargs:
                Booking.objects.filter(pk=booking.pk).update(status=rules.CANCELLED)
            return real_filter(*args, **kwargs)
        mail.outbox.clear()
        with mock.patch.object(Booking.objects, "filter", side_effect=cancel_then_filter), self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertEqual(mail.outbox, [])

    def test_a_doctor_cannot_book_their_own_slot(self):
        self.assertEqual(services.create_booking(self.doctor.user, self.doctor, self.slot.pk, consent=True)[1], ["own_slot"])

    def test_subjects_are_not_html_escaped(self):
        self.doctor.display_name = "Dr. O'Brien"
        self.doctor.save()
        self.book()
        self.assertIn("O'Brien", mail.outbox[-1].subject)
