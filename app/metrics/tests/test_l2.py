"""L-2: privacy-safe event counts, the hooks that record them, and the staff-only page and API."""

from unittest import mock

from django.core.cache import cache
from django.db import DatabaseError
from django.test import TestCase
from django.urls import reverse

from doctor import services as doctor_services
from doctor.tests.helpers import make_doctor, make_slot, make_user
from metrics.models import DailyEventCount, record
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE


def count(name):
    return sum(DailyEventCount.objects.filter(name=name).values_list("count", flat=True))


class RecordTest(TestCase):
    def test_counts_only(self):
        self.assertEqual({f.name for f in DailyEventCount._meta.get_fields()}, {"id", "name", "day", "count"})
        record("quiz_started")
        record("quiz_started", 2)
        self.assertEqual(count("quiz_started"), 3)
        self.assertFalse(record("someone@example.com"))         # unknown names are refused
        self.assertFalse(DailyEventCount.objects.exclude(name__in=DailyEventCount.EVENTS).exists())

    def test_never_raises(self):
        with mock.patch("metrics.models.DailyEventCount.objects.filter", side_effect=DatabaseError):
            self.assertFalse(record("quiz_started"))


class HookTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_quiz_events(self):
        self.client.post("/api/v1/metrics/quiz-step/", {"step": "1"}, content_type="application/json")
        self.assertEqual(count("quiz_started"), 1)
        self.client.post(reverse("skin_form"), with_consent(dict(BASE, plain_text_input="", after_wash="unsure", pores="unsure")))
        self.assertEqual((count("quiz_finished"), count("not_sure_answer")), (1, 2))
        user = make_user(661)
        self.client.force_login(user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        self.assertEqual(count("result_saved"), 1)

    def test_trend_share_click_and_booking(self):
        from skin.trend_views import check, trend_user
        from skin.ingredients.service import profile_for_text
        patient = make_user(662)
        self.client.force_login(patient)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        check(profile_for_text("Aqua, Glycerin"), trend_user(patient))
        self.assertEqual(count("trend_check"), 1)
        doctor = make_doctor(663)
        with self.captureOnCommitCallbacks(execute=True):
            doctor_services.create_booking(patient, doctor, make_slot(doctor, hours=48).pk, consent=True)
        self.assertEqual(count("booking_made"), 1)


class StaffPageTest(TestCase):
    def test_staff_only(self):
        record("quiz_started", 4)
        record("quiz_finished", 2)
        self.assertEqual(self.client.get(reverse("staff_metrics")).status_code, 302)
        self.client.force_login(make_user(664))
        self.assertEqual(self.client.get(reverse("staff_metrics")).status_code, 302)
        self.assertIn(self.client.get("/api/v1/staff/metrics/").status_code, (401, 403))
        self.client.force_login(make_user(665, is_staff=True))
        page = self.client.get(reverse("staff_metrics"))
        self.assertContains(page, 'data-testid="funnel"')
        self.assertEqual(page["Cache-Control"], "private, no-store")
        data = self.client.get("/api/v1/staff/metrics/").json()
        self.assertEqual(data["totals"]["quiz_started"], 4)
        self.assertEqual([step["percent_of_start"] for step in data["funnel"]][:2], [100, 50])
        self.assertEqual(len(self.client.get("/api/v1/staff/metrics/", {"days": "90"}).json()["daily"]), 90)


class ReviewFollowUpTest(TestCase):
    """L-2 review follow-up (H1, L1, L4, test gaps)."""

    def test_a_failed_count_leaves_the_callers_transaction_usable(self):
        from django.db import transaction
        user = make_user(666)
        with transaction.atomic():
            with mock.patch("metrics.models.DailyEventCount.objects.filter", side_effect=DatabaseError):
                self.assertFalse(record("quiz_started"))
            user.first_name = "Still"
            user.save()                  # would raise TransactionManagementError without the savepoint
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Still")

    def test_only_step_1_starts_a_quiz(self):
        cache.clear()
        self.client.post("/api/v1/metrics/quiz-step/", {"step": "2"}, content_type="application/json")
        self.client.post("/api/v1/metrics/quiz-step/", {"step": "nope"}, content_type="application/json")
        self.assertEqual(count("quiz_started"), 0)

    def test_dhaka_day_and_no_deleting(self):
        from datetime import datetime, timezone as dt_timezone
        from django.contrib.admin.sites import site
        with mock.patch("django.utils.timezone.now", return_value=datetime(2026, 12, 9, 19, 0, tzinfo=dt_timezone.utc)):
            record("quiz_started")
        self.assertEqual(str(DailyEventCount.objects.get().day), "2026-12-10")      # 01:00 in Dhaka
        self.assertFalse(site._registry[DailyEventCount].has_delete_permission(None))
