"""
HD-7 (Sprint 7): the owner's weekly jobs in admin, with filters, bulk actions and plain labels:
verify doctors (BMDC), confirm bKash payments, curate trends, approve Bangla and AI suggestions, watch the metrics.
"""

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from ai.models import AITask, Suggestion
from doctor import rules, services
from doctor.models import Booking, Doctor
from doctor.tests.helpers import make_doctor, make_slot, make_user
from skin.models import TrendItem


class OwnerAdminTest(TestCase):
    def setUp(self):
        self.owner = make_user(700, is_staff=True, is_superuser=True)
        self.client.force_login(self.owner)
        self.waiting = make_doctor(701, verified=False, name="Dr. Waiting")
        self.verified = make_doctor(702, name="Dr. Verified")
        patient = make_user(703)
        with self.captureOnCommitCallbacks(execute=True):
            self.paid, _ = services.create_booking(patient, self.verified, make_slot(self.verified, hours=48).pk, consent=True)
            services.submit_payment(self.paid, "8N7A6D5C4B")
            self.unpaid, _ = services.create_booking(patient, self.verified, make_slot(self.verified, hours=72).pk, consent=True)
        task = AITask.objects.create(key="hd7-translate")
        self.suggestion = Suggestion.objects.create(task=task, kind="translation", target="skin.Ingredient:niacinamide:label_bn",
                                                    proposed={"text": "নিয়াসিনামাইড"})

    def test_admin_home_lists_the_weekly_jobs_with_counts_and_links(self):
        page = self.client.get(reverse("admin:index"))
        self.assertContains(page, "Your weekly jobs")
        self.assertContains(page, 'data-testid="job-doctors"')
        self.assertContains(page, "Doctors to verify (BMDC): 1")
        self.assertContains(page, "Payments to check: 1")
        self.assertContains(page, "Suggestions to review (Bangla and AI): 1")
        self.assertContains(page, reverse("staff_metrics"))
        self.assertContains(page, "?bmdc=waiting")
        self.assertContains(page, "?needs=payment")

    def test_doctors_waiting_for_a_bmdc_check_and_the_verify_action(self):
        changelist = reverse("admin:doctor_doctor_changelist")
        page = self.client.get(changelist + "?bmdc=waiting")
        self.assertContains(page, "Dr. Waiting")
        self.assertNotContains(page, "Dr. Verified")
        self.client.post(changelist, {"action": "verify", "_selected_action": [self.waiting.pk]})
        self.waiting.refresh_from_db()
        self.assertTrue(self.waiting.verified)
        self.assertIsNotNone(self.waiting.verified_at)

    def test_bookings_with_a_payment_to_check(self):
        page = self.client.get(reverse("admin:doctor_booking_changelist") + "?needs=payment")
        self.assertContains(page, "8N7A6D5C4B")
        self.assertEqual(list(page.context["cl"].queryset), [Booking.objects.get(status=rules.PAID)])

    def test_trend_actions(self):
        changelist = reverse("admin:skin_trenditem_changelist")
        old = TrendItem.objects.create(title="Old trend", why_trending="w", week_of=timezone.localdate() - timezone.timedelta(days=30),
                                       active=False)
        self.client.post(changelist, {"action": "show_this_week", "_selected_action": [old.pk]})
        old.refresh_from_db()
        self.assertTrue(old.active)
        self.assertEqual(old.week_of, timezone.localdate())
        self.client.post(changelist, {"action": "hide", "_selected_action": [old.pk]})
        old.refresh_from_db()
        self.assertFalse(old.active)

    def test_suggestions_show_what_is_proposed(self):
        page = self.client.get(reverse("admin:ai_suggestion_changelist") + "?status__exact=pending")
        self.assertContains(page, "নিয়াসিনামাইড")
        self.client.post(reverse("admin:ai_suggestion_changelist"), {"action": "approve", "_selected_action": [self.suggestion.pk]})
        self.suggestion.refresh_from_db()
        self.assertEqual(self.suggestion.status, "approved")

    def test_non_staff_cannot_open_admin(self):
        self.client.force_login(make_user(704))
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)
        self.assertEqual(Doctor.objects.filter(verified=True).count(), 1)


class OwnerAdminReviewTest(TestCase):
    """HD-7 review M3, M4: staff see only the jobs they may do; unverifying needs the change permission."""

    def test_staff_without_permissions_see_no_counts(self):
        from django.contrib.auth.models import Permission
        staff = make_user(710, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="view_trenditem"))
        self.client.force_login(staff)
        page = self.client.get(reverse("admin:index"))
        self.assertContains(page, "Your weekly jobs")
        self.assertContains(page, 'data-testid="job-trends"')
        for key in ("doctors", "payments", "suggestions"):
            self.assertNotContains(page, f'data-testid="job-{key}"')

    def test_unverify_needs_change_permission(self):
        from django.contrib.admin.sites import site
        from doctor.admin import DoctorAdmin
        self.assertEqual(DoctorAdmin(Doctor, site).unverify.allowed_permissions, ["change"])
