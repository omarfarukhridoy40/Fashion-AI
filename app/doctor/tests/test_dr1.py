"""DR-1: doctor profiles (owner-verified), slots, and the doctor dashboard behind the doctor role."""

from datetime import datetime, timedelta, timezone as dt_timezone

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from doctor import rules
from doctor.models import Slot
from doctor.tests.helpers import make_doctor, make_slot, make_user

NOW = datetime(2026, 12, 10, 6, 0, tzinfo=dt_timezone.utc)


class RulesTest(SimpleTestCase):
    def test_bmdc_format(self):
        for good in ("12345", "A-1234", "1"):
            self.assertTrue(rules.bmdc_ok(good), good)
        for bad in ("", "abc", "1234567", "A1234", "12 34"):
            self.assertFalse(rules.bmdc_ok(bad), bad)

    def test_overlap_but_touching_is_fine(self):
        start = NOW + timedelta(hours=2)
        self.assertTrue(rules.overlaps(start, 30, start + timedelta(minutes=29), 15))
        self.assertFalse(rules.overlaps(start, 30, start + timedelta(minutes=30), 15))
        self.assertFalse(rules.overlaps(start + timedelta(minutes=30), 15, start, 30))

    def test_slot_errors(self):
        later = NOW + timedelta(days=1)
        self.assertEqual(rules.slot_errors(later, 20, NOW), [])
        self.assertEqual(rules.slot_errors(NOW, 20, NOW), ["past"])
        self.assertEqual(rules.slot_errors(NOW + timedelta(days=rules.MAX_DAYS_AHEAD, minutes=1), 20, NOW), ["too_far"])
        self.assertEqual(rules.slot_errors(later, 25, NOW), ["minutes"])
        self.assertEqual(rules.slot_errors(later, 20, NOW, existing=[(later + timedelta(minutes=10), 20)]), ["overlap"])
        self.assertEqual(rules.slot_errors(later, 20, NOW, open_count=rules.MAX_OPEN_SLOTS), ["too_many"])


class DoctorModelTest(TestCase):
    def test_verified_at_follows_verified(self):
        doctor = make_doctor(1, verified=False)
        self.assertIsNone(doctor.verified_at)
        doctor.verified = True
        doctor.save()
        self.assertIsNotNone(doctor.verified_at)
        doctor.verified = False
        doctor.save()
        self.assertIsNone(doctor.verified_at)

    def test_bmdc_and_fee_validated(self):
        doctor = make_doctor(2)
        doctor.bmdc_number = "not-a-number"
        doctor.fee_bdt = 50
        with self.assertRaises(ValidationError) as ctx:
            doctor.full_clean()
        self.assertIn("bmdc_number", ctx.exception.message_dict)
        self.assertIn("fee_bdt", ctx.exception.message_dict)

    def test_doctor_rows_cascade_with_the_account(self):
        doctor = make_doctor(3)
        make_slot(doctor)
        doctor.user.delete()
        self.assertFalse(Slot.objects.exists())


class ListingTest(TestCase):
    def setUp(self):
        self.verified = make_doctor(10, name="Dr. Listed")
        self.unverified = make_doctor(11, verified=False, name="Dr. Hidden")
        self.inactive = make_doctor(12, name="Dr. Inactive")
        self.inactive.user.is_active = False
        self.inactive.user.save()

    def test_only_verified_active_doctors_are_listed(self):
        page = self.client.get(reverse("doctor_list"))
        self.assertContains(page, "Dr. Listed")
        self.assertNotContains(page, "Dr. Hidden")
        self.assertNotContains(page, "Dr. Inactive")
        api = self.client.get(reverse("api_doctor_list")).json()
        self.assertEqual([d["name"] for d in api["doctors"]], ["Dr. Listed"])

    def test_unverified_doctor_pages_do_not_exist(self):
        for doctor in (self.unverified, self.inactive):
            self.assertEqual(self.client.get(reverse("doctor_detail", args=[doctor.pk])).status_code, 404)
            self.assertEqual(self.client.get(reverse("api_doctor_slots", args=[doctor.pk])).status_code, 404)

    def test_only_future_slots_are_offered(self):
        future = make_slot(self.verified, hours=5)
        Slot.objects.create(doctor=self.verified, starts_at=timezone.now() - timedelta(hours=1), minutes=20)
        data = self.client.get(reverse("api_doctor_slots", args=[self.verified.pk])).json()
        self.assertEqual([s["id"] for s in data["slots"]], [future.pk])
        self.assertEqual(data["doctor"]["fee_bdt"], 500)
        self.assertContains(self.client.get(reverse("doctor_detail", args=[self.verified.pk])), "doctor-slots")

    def test_bangla_pages_render(self):
        self.verified.display_name_bn = "ডা. তালিকা"
        self.verified.save()
        page = self.client.get(reverse("doctor_list"), HTTP_ACCEPT_LANGUAGE="bn")
        self.assertContains(page, "ডা. তালিকা")

    def test_empty_list_says_so(self):
        self.verified.delete()
        self.assertContains(self.client.get(reverse("doctor_list")), "no-doctors")


class DoctorDashboardTest(TestCase):
    def setUp(self):
        self.doctor = make_doctor(20)
        self.other = make_doctor(21)
        self.patient = make_user(22)

    def test_doctor_area_needs_the_doctor_role(self):
        self.assertEqual(self.client.get(reverse("doctor_dashboard")).status_code, 302)    # anonymous: to login
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("doctor_dashboard")).status_code, 404)
        self.assertEqual(self.client.get(reverse("api_doctor_me")).status_code, 404)
        self.assertNotContains(self.client.get(reverse("dashboard")), "doctor-area")
        self.client.force_login(self.doctor.user)
        self.assertEqual(self.client.get(reverse("doctor_dashboard")).status_code, 200)
        self.assertContains(self.client.get(reverse("dashboard")), "doctor-area")

    def test_unverified_doctor_sees_waiting_notice(self):
        self.doctor.verified = False
        self.doctor.save()
        self.client.force_login(self.doctor.user)
        self.assertContains(self.client.get(reverse("doctor_dashboard")), "doctor-unverified")
        self.assertFalse(self.client.get(reverse("api_doctor_me")).json()["verified"])

    def test_add_slot_on_the_web_in_bangladesh_time(self):
        self.client.force_login(self.doctor.user)
        day = (timezone.now() + timedelta(days=3)).astimezone(rules.DHAKA).date()
        response = self.client.post(reverse("doctor_dashboard"), {"date": day.isoformat(), "time": "18:30", "minutes": "30"})
        self.assertRedirects(response, reverse("doctor_dashboard"))
        slot = Slot.objects.get(doctor=self.doctor)
        self.assertEqual(slot.starts_at.astimezone(rules.DHAKA).strftime("%H:%M"), "18:30")
        self.assertEqual(slot.starts_at.astimezone(dt_timezone.utc).strftime("%H:%M"), "12:30")
        self.assertEqual(slot.minutes, 30)

    def test_overlapping_slot_is_refused_on_the_web(self):
        slot = make_slot(self.doctor, hours=72, minutes=30)
        local = slot.starts_at.astimezone(rules.DHAKA) + timedelta(minutes=15)
        self.client.force_login(self.doctor.user)
        response = self.client.post(reverse("doctor_dashboard"), {"date": local.date().isoformat(), "time": local.strftime("%H:%M"), "minutes": "20"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "overlaps")
        self.assertEqual(Slot.objects.filter(doctor=self.doctor).count(), 1)

    def test_slot_api(self):
        self.client.force_login(self.doctor.user)
        start = (timezone.now() + timedelta(days=2)).replace(microsecond=0)
        made = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": start.isoformat(), "minutes": 20}, content_type="application/json")
        self.assertEqual(made.status_code, 201, made.content)
        again = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": start.isoformat(), "minutes": 20}, content_type="application/json")
        self.assertEqual(again.status_code, 400)
        self.assertEqual(again.json()["errors"]["codes"], ["overlap"])
        naive = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": "2030-01-01T10:00:00", "minutes": 20}, content_type="application/json")
        self.assertEqual(naive.status_code, 400)
        self.assertEqual(len(self.client.get(reverse("api_doctor_me")).json()["slots"]), 1)
        self.assertEqual(self.client.delete(reverse("api_doctor_slot", args=[made.json()["id"]])).status_code, 204)

    def test_patient_cannot_create_slots(self):
        self.client.force_login(self.patient)
        start = (timezone.now() + timedelta(days=2)).isoformat()
        self.assertEqual(self.client.post(reverse("api_doctor_slot_create"), {"starts_at": start, "minutes": 20},
                                          content_type="application/json").status_code, 404)

    def test_a_doctor_cannot_remove_another_doctors_slot(self):
        theirs = make_slot(self.other)
        self.client.force_login(self.doctor.user)
        self.client.post(reverse("doctor_slot_delete", args=[theirs.pk]))
        self.assertEqual(self.client.delete(reverse("api_doctor_slot", args=[theirs.pk])).status_code, 404)
        self.assertTrue(Slot.objects.filter(pk=theirs.pk).exists())

    def test_past_slots_cannot_be_removed(self):
        past = Slot.objects.create(doctor=self.doctor, starts_at=timezone.now() - timedelta(hours=2), minutes=20)
        self.client.force_login(self.doctor.user)
        self.assertEqual(self.client.delete(reverse("api_doctor_slot", args=[past.pk])).status_code, 404)


class ReviewFollowUpTest(TestCase):
    """DR-1 django-reviewer follow-up: H1, M3, M5, L11 and test gaps."""

    def setUp(self):
        self.doctor = make_doctor(30)

    def test_impossible_date_is_a_400_not_a_500(self):
        self.client.force_login(self.doctor.user)
        for bad in ("2026-13-45T10:00:00+06:00", "2026-02-30T10:00:00+06:00", "nonsense"):
            response = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": bad, "minutes": 20}, content_type="application/json")
            self.assertEqual(response.status_code, 400, bad)
        response = self.client.post(reverse("api_doctor_slot_create"), {"starts_at": (timezone.now() + timedelta(days=1)).isoformat(),
                                                                        "minutes": True}, content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_a_running_slot_still_blocks_overlaps(self):
        from doctor import services
        running = Slot.objects.create(doctor=self.doctor, starts_at=timezone.now() - timedelta(minutes=30), minutes=60)
        slot, errors = services.add_slot(self.doctor, running.starts_at + timedelta(minutes=45), 15)
        self.assertIsNone(slot)
        self.assertEqual(errors, ["overlap"])
        # A slot starting just after "now" but inside the running slot is refused for overlapping.
        start = (timezone.now() + timedelta(minutes=5)).replace(second=0, microsecond=0)
        slot, errors = services.add_slot(self.doctor, start, 15)
        self.assertEqual(errors, ["overlap"])

    def test_verified_needs_verified_at_in_the_database(self):
        from django.db import IntegrityError, transaction
        from doctor.models import Doctor
        with self.assertRaises(IntegrityError), transaction.atomic():
            Doctor.objects.filter(pk=self.doctor.pk).update(verified=True, verified_at=None)

    def test_bmdc_number_is_normalised(self):
        from doctor.models import Doctor
        doctor = make_doctor(31)
        doctor.bmdc_number = " a-00123 "
        doctor.save()
        self.assertEqual(Doctor.objects.get(pk=doctor.pk).bmdc_number, "A-123")

    def test_revoking_verification_hides_slots(self):
        make_slot(self.doctor)
        self.doctor.verified = False
        self.doctor.save()
        self.assertEqual(self.client.get(reverse("api_doctor_slots", args=[self.doctor.pk])).status_code, 404)

    def test_anonymous_cannot_use_the_doctor_api(self):
        self.assertIn(self.client.get(reverse("api_doctor_me")).status_code, (401, 403))
        self.assertIn(self.client.post(reverse("api_doctor_slot_create"), {}, content_type="application/json").status_code, (401, 403))

    def test_admin_unverify_action(self):
        from django.contrib.admin.sites import site
        from doctor.models import Doctor
        admin = site._registry[Doctor]
        admin.message_user = lambda *a, **k: None
        admin.unverify(None, Doctor.objects.filter(pk=self.doctor.pk))
        self.doctor.refresh_from_db()
        self.assertFalse(self.doctor.verified)
        self.assertIsNone(self.doctor.verified_at)
