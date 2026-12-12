"""DR-2: booking (consent, skin-result snapshot, photos), cancel and reschedule, emails, reminders, privacy (IDOR, delete-my-data)."""

import atexit
import io
import shutil
import tempfile
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.core.files.storage import Storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from doctor import rules, services
from doctor.models import Booking, BookingPhoto
from doctor.tests.helpers import make_doctor, make_slot, make_user
from skin.models import UserSkinProfile

TMP = tempfile.mkdtemp(prefix="dr2-photos-")
atexit.register(shutil.rmtree, TMP, True)        # other modules' classes use STORAGES too; removed once, when the run ends
STORAGES = {"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
            "private": {"BACKEND": "django.core.files.storage.FileSystemStorage", "OPTIONS": {"location": TMP}}}

FAKE_RESULT = {"skin_type": "Oily", "top_concerns": ["acne"], "skin_states": [{"state": "Congested"}], "red_flag": None,
               "pregnancy_filter": True, "confidence": {"level": "high"},
               "recommendation": {"morning": [{"step": 1, "type": "Cleanser", "instruction": "Gel cleanser", "ingredient": "salicylic_acid"}],
                                  "night": [{"step": 1, "type": "Moisturizer", "instruction": "Gel moisturizer", "ingredient": None}]}}


class FakeObjectStorage(Storage):
    """Stands in for an object-storage backend in the photos-enabled check."""


def jpeg_with_gps(size=(40, 40)):
    image = Image.new("RGB", size, (200, 120, 90))
    exif = Image.Exif()
    exif[0x8825] = {2: (23.0, 48.0, 0.0)}     # GPS IFD: latitude
    exif[0x010F] = "PhoneMaker"
    out = io.BytesIO()
    image.save(out, format="JPEG", exif=exif)
    return out.getvalue()


def upload(name="a.jpg", data=None, content_type="image/jpeg"):
    return SimpleUploadedFile(name, data if data is not None else jpeg_with_gps(), content_type=content_type)


# Photos are on only in development or with object storage (doctor.W001); CI runs with DEBUG off, so the
# booking tests state the development setup they exercise (local private storage) instead of inheriting it.
@override_settings(STORAGES=STORAGES, ENVIRONMENT="development")
class BookingTestCase(TestCase):
    # Sprint 11 gate (bug ledger T2): TMP is made once, when the parent process imports this module, so under --parallel
    # every worker shared it, and each class's tearDownClass deleted it while another worker's PhotoTest was reading its
    # photos (404). Each class now gets its own folder and deletes only that.
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.photo_dir = tempfile.mkdtemp(prefix="dr2-photos-")
        cls.addClassCleanup(shutil.rmtree, cls.photo_dir, ignore_errors=True)
        own = override_settings(STORAGES=dict(STORAGES, private={**STORAGES["private"], "OPTIONS": {"location": cls.photo_dir}}))
        own.enable()
        cls.addClassCleanup(own.disable)

    def setUp(self):
        self.doctor = make_doctor(40, fee=700)
        self.other_doctor = make_doctor(41)
        self.patient = make_user(42)
        self.stranger = make_user(43)
        self.slot = make_slot(self.doctor, hours=48)
        self.slot2 = make_slot(self.doctor, hours=72)

    def book(self, user=None, slot=None, **extra):
        with self.captureOnCommitCallbacks(execute=True):
            return services.create_booking(user or self.patient, self.doctor, (slot or self.slot).pk, consent=True, **extra)


class CreateBookingTest(BookingTestCase):
    def test_web_booking_needs_consent_then_books_and_emails(self):
        self.client.force_login(self.patient)
        url = reverse("doctor_book", args=[self.doctor.pk, self.slot.pk])
        self.assertContains(self.client.get(url), "booking-form")
        self.client.post(url, {"reason": "Acne on cheeks"})
        self.assertFalse(Booking.objects.exists())
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(url, {"reason": "Acne on cheeks", "consent": "on"})
        booking = Booking.objects.get()
        self.assertRedirects(response, reverse("booking_detail", args=[booking.pk]))
        self.assertEqual((booking.status, booking.fee_bdt, booking.reason, booking.patient), (rules.PENDING, 700, "Acne on cheeks", self.patient))
        self.assertIsNotNone(booking.consent_at)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.patient.email])
        self.assertIn("৳700", mail.outbox[0].body)
        self.assertIn("— — —", mail.outbox[0].body)       # English, then Bangla

    def test_skin_result_shared_only_when_asked_and_consented(self):
        UserSkinProfile.objects.create(skin_type="Oily", session_key="s42", linked_user=self.patient, raw_input={"after_wash": ["oily"]},
                                       consent_version="1", consent_given_at=timezone.now())
        with mock.patch("skin.views._regenerate_result", return_value=FAKE_RESULT):
            plain, _ = self.book()
            shared, _ = self.book(slot=self.slot2, share_result=True)
        self.assertFalse(plain.share_result)
        self.assertEqual(plain.result_snapshot, {})
        self.assertTrue(shared.share_result)
        snap = shared.result_snapshot
        self.assertEqual((snap["skin_type"], snap["top_concerns"], snap["skin_states"], snap["pregnant"]), ("Oily", ["acne"], ["Congested"], True))
        self.assertEqual(snap["routine"]["morning"][0]["ingredient"], "salicylic_acid")

    def test_no_consented_profile_means_nothing_shared(self):
        UserSkinProfile.objects.create(skin_type="Oily", session_key="s42", linked_user=self.patient)    # saved before consent
        booking, _ = self.book(share_result=True)
        self.assertFalse(booking.share_result)

    def test_a_slot_can_be_booked_once_and_is_freed_by_cancelling(self):
        first, _ = self.book()
        again, errors = self.book(user=self.stranger)
        self.assertIsNone(again)
        self.assertEqual(errors, ["taken"])
        self.assertNotIn(self.slot.pk, [s["id"] for s in self.client.get(reverse("api_doctor_slots", args=[self.doctor.pk])).json()["slots"]])
        services.cancel_booking(first, by="patient")
        second, errors = self.book(user=self.stranger)
        self.assertEqual(errors, [])

    def test_too_soon_and_too_many(self):
        soon = make_slot(self.doctor, hours=1)
        self.assertEqual(self.book(slot=soon)[1], ["too_soon"])     # inside the 2-hour lead (and not offered on the pages)
        self.assertNotIn(soon.pk, [s["id"] for s in self.client.get(reverse("api_doctor_slots", args=[self.doctor.pk])).json()["slots"]])
        for n in range(rules.MAX_ACTIVE_PER_PATIENT):
            self.assertEqual(self.book(slot=make_slot(self.doctor, hours=100 + n))[1], [])
        self.assertEqual(self.book(slot=make_slot(self.doctor, hours=200))[1], ["too_many"])

    def test_rules_too_soon(self):
        now = timezone.now()
        self.assertEqual(rules.booking_errors(now + timedelta(minutes=30), now, False, 0, True), ["too_soon"])
        self.assertEqual(rules.booking_errors(now + timedelta(hours=3), now, False, 0, False), ["consent"])

    def test_unverified_doctor_cannot_be_booked(self):
        self.doctor.verified = False
        self.doctor.save()
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("doctor_book", args=[self.doctor.pk, self.slot.pk])).status_code, 404)
        response = self.client.post(reverse("api_bookings"), {"doctor_id": self.doctor.pk, "slot_id": self.slot.pk, "consent": True},
                                    content_type="application/json")
        self.assertEqual(response.status_code, 404)

    def test_slot_of_another_doctor_is_refused(self):
        theirs = make_slot(self.other_doctor, hours=50)
        self.assertEqual(self.book(slot=theirs)[1], ["taken"])

    def test_booked_slot_cannot_be_removed_by_the_doctor(self):
        self.book()
        self.assertFalse(services.delete_slot(self.doctor, self.slot.pk))
        self.assertTrue(services.delete_slot(self.doctor, self.slot2.pk))


class PhotoTest(BookingTestCase):
    def test_this_class_has_its_own_photo_folder(self):         # ledger T2
        from django.conf import settings
        self.assertEqual(settings.STORAGES["private"]["OPTIONS"]["location"], self.photo_dir)
        self.assertNotEqual(self.photo_dir, TMP)

    def test_photos_are_reencoded_without_exif(self):
        booking, errors = self.book(photos=[upload()])
        self.assertEqual(errors, [])
        photo = booking.photos.get()
        with photo.image.open("rb") as handle:
            stored = Image.open(handle)
            self.assertEqual(stored.format, "JPEG")
            self.assertEqual(len(stored.getexif()), 0)
        # Sprint 11 (QA-1 ledger T1): the name is a random uuid, nothing about the patient. The old check (the patient's pk not
        # a substring of the name) failed about 1 run in 8 when the pk was two digits ("19" inside a random hex name).
        self.assertRegex(photo.image.name.split("/")[-1], r"^[0-9a-f]{32}\.jpg$")

    def test_photo_limits(self):
        self.assertEqual(self.book(photos=[upload() for _ in range(4)])[1], ["photo_count"])
        self.assertEqual(self.book(photos=[upload("x.txt", b"not an image", "text/plain")])[1], ["photo_type"])
        with mock.patch.object(rules, "MAX_PHOTO_BYTES", 10):
            self.assertEqual(self.book(photos=[upload()])[1], ["photo_size"])
        gif = io.BytesIO()
        Image.new("RGB", (5, 5)).save(gif, format="GIF")
        self.assertEqual(self.book(photos=[upload("a.gif", gif.getvalue(), "image/gif")])[1], ["photo_type"])
        self.assertFalse(Booking.objects.exists())

    def test_photo_access_patient_and_confirmed_doctor_only(self):
        booking, _ = self.book(photos=[upload()])
        url = reverse("booking_photo", args=[booking.pk, booking.photos.get().pk])
        self.client.force_login(self.patient)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        for user in (self.stranger, self.other_doctor.user, self.doctor.user):     # the doctor: not before confirmation
            self.client.force_login(user)
            self.assertEqual(self.client.get(url).status_code, 404)
        Booking.objects.filter(pk=booking.pk).update(status=rules.CONFIRMED)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.other_doctor.user)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_add_photos_by_api(self):
        booking, _ = self.book()
        self.client.force_login(self.patient)
        response = self.client.post(reverse("api_booking_photos", args=[booking.pk]), {"photos": [upload(), upload()]})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(len(response.json()["photos"]), 2)
        response = self.client.post(reverse("api_booking_photos", args=[booking.pk]), {"photos": [upload(), upload()]})
        self.assertEqual(response.json()["errors"]["codes"], ["photo_count"])
        self.client.force_login(self.stranger)
        self.assertEqual(self.client.post(reverse("api_booking_photos", args=[booking.pk]), {"photos": [upload()]}).status_code, 404)

    def test_deleting_a_booking_removes_the_files(self):
        booking, _ = self.book(photos=[upload()])
        photo = booking.photos.get()
        storage, name = photo.image.storage, photo.image.name
        self.assertTrue(storage.exists(name))
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):    # review M1: files go once the delete commits
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(BookingPhoto.objects.exists())
        self.assertFalse(storage.exists(name))


class ChangeBookingTest(BookingTestCase):
    def test_patient_cancels_on_the_web_and_both_get_email_when_confirmed(self):
        booking, _ = self.book()
        Booking.objects.filter(pk=booking.pk).update(status=rules.CONFIRMED)
        self.client.force_login(self.patient)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("booking_cancel", args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual((booking.status, booking.cancelled_by), (rules.CANCELLED, "patient"))
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), sorted([self.patient.email, self.doctor.user.email]))
        self.assertIn("/doctor/bookings/", [m for m in mail.outbox if m.to == [self.doctor.user.email]][0].body)

    def test_past_or_cancelled_bookings_cannot_change(self):
        booking, _ = self.book()
        self.assertTrue(services.cancel_booking(booking, by="patient"))
        self.assertFalse(services.cancel_booking(booking, by="patient"))
        self.assertEqual(services.reschedule_booking(booking, self.slot2.pk), ["not_allowed"])

    def test_reschedule(self):
        booking, _ = self.book()
        taken, _ = self.book(user=self.stranger, slot=self.slot2)
        self.assertEqual(services.reschedule_booking(booking, self.slot2.pk), ["taken"])
        self.assertEqual(services.reschedule_booking(booking, make_slot(self.other_doctor, hours=60).pk), ["taken"])
        free = make_slot(self.doctor, hours=96)
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_reschedule", args=[booking.pk])), f'value="{free.pk}"')
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(reverse("api_booking_reschedule", args=[booking.pk]), {"slot_id": free.pk}, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        booking.refresh_from_db()
        self.assertEqual(booking.slot, free)
        # The old slot is open again.
        self.assertIn(self.slot.pk, [s["id"] for s in self.client.get(reverse("api_doctor_slots", args=[self.doctor.pk])).json()["slots"]])

    def test_doctor_cancels(self):
        booking, _ = self.book()
        self.client.force_login(self.doctor.user)
        response = self.client.post(reverse("api_doctor_booking_cancel", args=[booking.pk]))
        self.assertEqual(response.json()["status"], rules.CANCELLED)


class PrivacyTest(BookingTestCase):
    def test_patients_only_see_their_own_bookings(self):
        booking, _ = self.book(reason="private note")
        self.client.force_login(self.stranger)
        for url in (reverse("booking_detail", args=[booking.pk]), reverse("api_booking", args=[booking.pk]),
                    reverse("booking_reschedule", args=[booking.pk])):
            self.assertEqual(self.client.get(url).status_code, 404, url)
        self.assertEqual(self.client.post(reverse("api_booking_cancel", args=[booking.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("booking_cancel", args=[booking.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("api_bookings")).json(), {"bookings": []})
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("booking_detail", args=[booking.pk])), "private note")

    def test_doctors_only_see_their_own_patients_and_details_after_confirmation(self):
        booking, _ = self.book(reason="private note")
        self.client.force_login(self.other_doctor.user)
        self.assertEqual(self.client.get(reverse("doctor_booking", args=[booking.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("api_doctor_booking", args=[booking.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("api_doctor_booking_cancel", args=[booking.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("api_doctor_bookings")).json(), {"bookings": []})
        self.client.force_login(self.doctor.user)
        hidden = self.client.get(reverse("api_doctor_booking", args=[booking.pk])).json()
        self.assertEqual((hidden["details_visible"], hidden["reason"]), (False, ""))
        self.assertContains(self.client.get(reverse("doctor_booking", args=[booking.pk])), "details-hidden")
        Booking.objects.filter(pk=booking.pk).update(status=rules.CONFIRMED)
        shown = self.client.get(reverse("api_doctor_booking", args=[booking.pk])).json()
        self.assertEqual(shown["reason"], "private note")
        self.assertContains(self.client.get(reverse("doctor_dashboard")), "doctor-bookings")
        # A patient is not a doctor: the doctor booking area does not exist for them.
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("doctor_booking", args=[booking.pk])).status_code, 404)

    def test_api_delete_my_data_covers_bookings(self):
        self.book()
        self.client.force_login(self.patient)
        body = self.client.delete(reverse("api_me_profile")).json()
        self.assertGreaterEqual(body["doctor_deleted"], 1)
        self.assertFalse(Booking.objects.filter(patient=self.patient).exists())

    def test_patient_account_deletion_cascades(self):
        self.book(photos=[upload()])
        self.patient.delete()
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(BookingPhoto.objects.exists())


class ApiAndRemindersTest(BookingTestCase):
    def test_api_booking_flow(self):
        self.client.force_login(self.patient)
        refused = self.client.post(reverse("api_bookings"), {"doctor_id": self.doctor.pk, "slot_id": self.slot.pk, "consent": False},
                                   content_type="application/json")
        self.assertEqual(refused.json()["errors"]["codes"], ["consent"])
        bad = self.client.post(reverse("api_bookings"), {"doctor_id": "x"}, content_type="application/json")
        self.assertEqual(bad.status_code, 400)
        made = self.client.post(reverse("api_bookings"), {"doctor_id": self.doctor.pk, "slot_id": self.slot.pk, "consent": True,
                                                          "reason": "itchy"}, content_type="application/json")
        self.assertEqual(made.status_code, 201, made.content)
        self.assertEqual(made.json()["status"], rules.PENDING)
        self.assertEqual(len(self.client.get(reverse("api_bookings")).json()["bookings"]), 1)
        self.assertContains(self.client.get(reverse("my_bookings")), "my-bookings")
        cancelled = self.client.post(reverse("api_booking_cancel", args=[made.json()["id"]]))
        self.assertEqual(cancelled.json()["status"], rules.CANCELLED)
        self.assertEqual(self.client.post(reverse("api_booking_cancel", args=[made.json()["id"]])).status_code, 400)

    def test_reminders_once_for_confirmed_bookings_within_a_day(self):
        soon = make_slot(self.doctor, hours=20)
        later = make_slot(self.doctor, hours=30)
        for slot in (soon, later):
            Booking.objects.create(patient=self.patient, doctor=self.doctor, slot=slot, fee_bdt=500, consent_at=timezone.now(),
                                   status=rules.CONFIRMED)
        Booking.objects.create(patient=self.stranger, doctor=self.doctor, slot=make_slot(self.doctor, hours=10), fee_bdt=500,
                               consent_at=timezone.now())      # unpaid: no reminder
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertEqual(len(mail.outbox), 2)        # patient + doctor, for the one confirmed booking within 24 hours
        with self.captureOnCommitCallbacks(execute=True):
            call_command("doctor_reminders", stdout=io.StringIO())
        self.assertEqual(len(mail.outbox), 2)

    def test_sms_is_a_hook_only(self):
        from doctor import notify
        with self.assertLogs("doctor.notify", "INFO"):
            self.assertFalse(notify.send_sms("01700000000", "hello"))

    def test_email_failure_does_not_break_booking(self):
        with mock.patch("doctor.notify.send_mail", side_effect=OSError("smtp down")), self.assertLogs("doctor.notify", "ERROR"):
            booking, errors = self.book()
        self.assertEqual(errors, [])
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())

    def test_photos_off_outside_development_without_object_storage(self):
        from doctor.checks import private_storage_is_not_the_app_disk
        with override_settings(ENVIRONMENT="production"):
            self.assertEqual([e.id for e in private_storage_is_not_the_app_disk(None)], ["doctor.W001"])
            self.assertEqual(self.book(photos=[upload()])[1], ["photos_off"])
            self.assertEqual(self.book()[1], [])                 # booking still works without photos
            self.client.force_login(self.stranger)
            self.assertNotContains(self.client.get(reverse("doctor_book", args=[self.doctor.pk, self.slot2.pk])), 'name="photos"')
        # The check imports the backend class (review M8); django-storages isn't installed, so a stub stands in for S3.
        object_storage = dict(STORAGES, private={"BACKEND": "doctor.tests.test_dr2.FakeObjectStorage"})
        with override_settings(ENVIRONMENT="production", STORAGES=object_storage):
            self.assertEqual(private_storage_is_not_the_app_disk(None), [])
        with override_settings(ENVIRONMENT="development"):
            self.assertEqual(private_storage_is_not_the_app_disk(None), [])
