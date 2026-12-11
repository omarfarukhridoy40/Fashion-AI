"""
S8-8 (owner decisions 9 and 10):
- a doctor's change expires 6 months after it was made: the app's own step returns and the patient sees
  "Time for a check-up" with a Book button (to the doctor who made it); no other new button.
- "prefer not to say" counts as "no" for pregnancy, the doctor's pregnancy check included.
"""

from datetime import datetime, timedelta
from datetime import timezone as dt_tz

from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from doctor import rules, services
from doctor.models import RoutineChange
from doctor.tests import test_dr6
from doctor.tests.test_dr6 import REC, chg

NOW = datetime(2026, 12, 1, tzinfo=dt_tz.utc)


class CheckupRulesTest(SimpleTestCase):
    def change(self, days_old, **kw):
        return {**chg("change", instruction="Azelaic acid 10% gel"), "created_at": (NOW - timedelta(days=days_old)).isoformat(),
                "context": {}, "pregnancy_confirmed": False, "doctor_id": 7, **kw}

    def test_s8_8_an_expired_change_asks_for_a_check_up_with_that_doctor(self):
        out = rules.apply_routine_changes(REC, [self.change(181)], {}, NOW)
        self.assertEqual(out["doctor_checkup"], [{"doctor_id": 7, "doctor_name": "Dr. Test"}])
        self.assertEqual(out["doctor_paused_safety"], [])
        serum = [s for s in out["morning"] if s["type"] == "Serum"][0]
        self.assertNotIn("changed_by", serum)                       # the app's own step is back

    def test_s8_8_a_recent_change_asks_nothing(self):
        out = rules.apply_routine_changes(REC, [self.change(30)], {}, NOW)
        self.assertEqual(out["doctor_checkup"], [])

    def test_s8_8_a_safety_pause_is_not_a_check_up(self):
        out = rules.apply_routine_changes(REC, [self.change(30)], {"red_flag": True}, NOW)
        self.assertEqual(out["doctor_checkup"], [])
        self.assertEqual(out["doctor_paused_safety"][0]["reason"], "changed")


class CheckupFlowTest(test_dr6.DoctorRoutineTest):
    def run(self, result=None):
        if not self._testMethodName.startswith("test_s8_8"):
            return None
        return super().run(result)

    def make_change(self, days_old):
        self.analyse()
        booking = self.booking()
        services.change_routine(booking, "morning", "Serum", "change", instruction="Azelaic acid 10% gel", note="Gentler")
        RoutineChange.objects.update(created_at=timezone.now() - timedelta(days=days_old))
        self.client.force_login(self.patient)

    def test_s8_8_the_patient_sees_time_for_a_check_up_with_a_book_button(self):
        self.make_change(181)
        page = self.client.get(reverse("my_routine"))
        self.assertContains(page, 'data-testid="doctor-checkup"')
        self.assertContains(page, "Time for a check-up")
        self.assertContains(page, reverse("doctor_detail", args=[self.doctor.pk]))
        self.assertNotContains(page, "Changed by Dr. Rahman")
        self.assertNotContains(page, 'data-testid="doctor-paused"')
        api = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        self.assertEqual(api["doctor_checkup"][0]["doctor_id"], self.doctor.pk)

    def test_s8_8_no_check_up_before_six_months(self):
        self.make_change(100)
        page = self.client.get(reverse("my_routine"))
        self.assertNotContains(page, 'data-testid="doctor-checkup"')
        self.assertContains(page, "Changed by Dr. Rahman")

    def test_s8_8_prefer_not_to_say_is_no_for_the_doctors_pregnancy_check(self):
        self.analyse(pregnancy="prefer_not")
        booking = self.booking()
        self.assertFalse(services.routine_card(booking)["pregnant"])
        errors = services.change_routine(booking, "night", "Serum", "change", instruction="Retinol 0.3% serum", note="n")
        self.assertEqual(errors, [])
