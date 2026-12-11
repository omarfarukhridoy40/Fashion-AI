"""DR-6 clinical (healthcare-reviewer) and django-reviewer follow-up: a doctor's change pauses when the patient becomes
pregnant without a pregnancy-safe confirmation, when a new safety flag appears, and after 6 months; phased plans keep new steps
out of the repair phases; every step of a type is changed; derived keys and ingredient cards follow the doctor's routine;
change and remove need a reason; urgent-care advice on the doctor list."""

from datetime import datetime, timedelta, timezone as dt_tz

from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from doctor import rules, services
from doctor.models import RoutineChange
from doctor.tests.test_dr6 import REC, DoctorRoutineTest, chg

NOW = datetime(2026, 12, 1, tzinfo=dt_tz.utc)


class PauseRulesTest(SimpleTestCase):
    def change(self, **kw):
        return {**chg("change", instruction="Retinol 0.3%"), "created_at": NOW.isoformat(), "context": {}, "pregnancy_confirmed": False, **kw}

    def test_pregnant_without_confirmation_is_paused(self):
        out = rules.apply_routine_changes(REC, [self.change()], {"pregnant": True}, NOW)
        self.assertEqual(out["morning"][1]["instruction"], "Tranexamic acid")      # the app's step is back
        self.assertEqual(out["doctor_paused"][0]["reason"], "pregnancy")
        ok = rules.apply_routine_changes(REC, [self.change(pregnancy_confirmed=True, context={"pregnant": True})], {"pregnant": True}, NOW)
        self.assertEqual(ok["morning"][1]["instruction"], "Retinol 0.3%")

    def test_new_safety_flag_pauses_and_an_existing_one_does_not(self):
        for flag in ("red_flag", "reactive"):
            self.assertEqual(rules.apply_routine_changes(REC, [self.change()], {flag: True}, NOW)["doctor_paused"][0]["reason"], "changed")
            kept = rules.apply_routine_changes(REC, [self.change(context={flag: True})], {flag: True}, NOW)
            self.assertEqual(kept["doctor_paused"], [])

    def test_expires_after_six_months(self):
        old = self.change(created_at=(NOW - timedelta(days=181)).isoformat())
        self.assertEqual(rules.apply_routine_changes(REC, [old], {}, NOW)["doctor_paused"][0]["reason"], "expired")
        self.assertEqual(rules.apply_routine_changes(REC, [self.change()], {}, NOW)["doctor_paused"], [])

    def test_phased_new_steps_go_to_the_last_phase_only(self):
        repair = {"morning": [{"type": "Cleanser", "instruction": "Gentle", "ingredient": None},
                              {"type": "SPF", "instruction": "SPF 50", "ingredient": "spf"}], "night": [], "hero_keys": [], "hero_ingredients": []}
        treat = {"morning": [dict(s) for s in REC["morning"]], "night": [], "hero_keys": ["tranexamic_acid"], "hero_ingredients": ["Tranexamic acid"]}
        phased = {"mode": "phased", "phases": [repair, treat], "ingredient_keys": ["spf", "tranexamic_acid"]}
        out = rules.apply_routine_changes(phased, [chg("change", instruction="Azelaic acid"), chg("add", "night", "Treatment", "Adapalene")])
        first, last = out["phases"]
        self.assertNotIn("Azelaic acid", [s["instruction"] for s in first["morning"]])      # no active in the repair phase
        self.assertEqual(first["night"], [])
        self.assertIn("Azelaic acid", [s["instruction"] for s in last["morning"]])
        self.assertEqual([s["instruction"] for s in last["night"]], ["Adapalene"])
        self.assertEqual((last["morning_keys"], last["hero_keys"], last["hero_ingredients"]), (["spf"], [], []))
        self.assertEqual(out["doctor_dropped_keys"], ["tranexamic_acid"])

    def test_every_step_of_the_type_is_changed_or_removed(self):
        doubled = dict(REC, morning=REC["morning"][:2] + [{"type": "Serum", "instruction": "Vitamin C", "ingredient": "vitamin_c"}] + REC["morning"][2:])
        changed = rules.apply_routine_changes(doubled, [chg("change", instruction="Azelaic acid")])
        self.assertEqual([s["instruction"] for s in changed["morning"] if s["type"] == "Serum"], ["Azelaic acid"])
        removed = rules.apply_routine_changes(doubled, [chg("remove")])
        self.assertEqual([s["type"] for s in removed["morning"]], ["Cleanser", "SPF"])


class PauseFlowTest(DoctorRoutineTest):
    def test_patient_who_later_reports_pregnancy_gets_the_app_step_and_a_paused_notice(self):
        self.analyse()
        booking = self.booking()
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "change", "Retinol 0.3% serum", note="For texture"), [])
        self.assertFalse(RoutineChange.objects.get().safety_context["pregnant"])
        self.analyse(pregnancy="yes")
        page = self.client.get(reverse("my_routine"))
        self.assertNotContains(page, "Retinol 0.3% serum")
        self.assertContains(page, 'data-testid="doctor-paused"')
        rec = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        self.assertEqual(rec["doctor_paused"][0]["reason"], "pregnancy")
        self.client.force_login(self.doctor.user)
        self.assertContains(self.client.get(reverse("doctor_booking", args=[booking.pk])), 'data-testid="doctor-paused-for-doctor"')

    def test_old_change_expires(self):
        self.analyse()
        services.change_routine(self.booking(), "morning", "Serum", "change", "Azelaic acid", note="Gentler")
        RoutineChange.objects.update(created_at=timezone.now() - timedelta(days=200))
        self.client.force_login(self.patient)
        self.assertNotContains(self.client.get(reverse("my_routine")), "Changed by")

    def test_removed_ingredient_loses_its_card_and_the_notice_shows(self):
        self.analyse()
        self.client.force_login(self.patient)
        before = self.client.get(reverse("my_routine")).context["recommendation"]["ingredients_used"]
        self.assertIn("Tranexamic Acid 3-5%", [i["label"] for i in before])
        services.change_routine(self.booking(), "morning", "Serum", "remove", note="Not now")
        page = self.client.get(reverse("my_routine"))
        self.assertNotIn("Tranexamic Acid 3-5%", [i["label"] for i in page.context["recommendation"]["ingredients_used"]])
        self.assertContains(page, 'data-testid="doctor-changed-notice"')

    def test_reason_required_and_add_of_an_existing_step_refused(self):
        self.analyse()
        booking = self.booking()
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "remove"), ["note_required"])
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "add", "Another serum"), ["exists"])

    def test_urgent_care_advice_on_the_doctor_list(self):
        self.client.force_login(self.patient)
        self.assertContains(self.client.get(reverse("doctor_list")), 'data-testid="urgent-care"')
