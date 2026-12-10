"""DR-6: the doctor adds, changes or removes routine steps; the patient sees 'changed by Dr. X' (web and API);
every change is logged; pregnant patients get an ingredient check; regeneration never silently undoes a change."""

from datetime import timedelta

from django.core import mail
from django.test import SimpleTestCase
from django.urls import reverse

from doctor import rules, services
from doctor.models import Booking, RoutineChange
from doctor.tests.helpers import make_doctor, make_slot, make_user
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE

REC = {"mode": "standard", "ingredient_keys": ["tranexamic_acid", "spf", "niacinamide"],
       "morning": [{"step": 1, "type": "Cleanser", "instruction": "Gel cleanser", "ingredient": None},
                   {"step": 2, "type": "Serum", "instruction": "Tranexamic acid", "ingredient": "tranexamic_acid"},
                   {"step": 3, "type": "SPF", "instruction": "SPF 50", "ingredient": "spf"}],
       "night": [{"step": 1, "type": "Cleanser", "instruction": "Gel cleanser", "ingredient": None},
                 {"step": 2, "type": "Serum", "instruction": "Niacinamide", "ingredient": "niacinamide"}]}


def chg(action, part="morning", step_type="Serum", instruction="", note=""):
    return {"part": part, "step_type": step_type, "action": action, "instruction": instruction, "note": note, "doctor_name": "Dr. Test"}


class ApplyRulesTest(SimpleTestCase):
    def test_change_add_remove_and_keys(self):
        out = rules.apply_routine_changes(REC, [chg("change", instruction="Azelaic acid 10%"), chg("remove", "night", "Serum"),
                                                chg("add", "morning", "Toner", "Hydrating toner")])
        morning = out["morning"]
        self.assertEqual([s["type"] for s in morning], ["Cleanser", "Serum", "Toner", "SPF"])    # sunscreen stays last
        self.assertEqual([s["step"] for s in morning], [1, 2, 3, 4])
        self.assertEqual((morning[1]["instruction"], morning[1]["changed_by"], morning[1]["ingredient"]), ("Azelaic acid 10%", "Dr. Test", None))
        self.assertEqual([s["type"] for s in out["night"]], ["Cleanser"])
        self.assertEqual(out["doctor_removed"][0]["type"], "Serum")
        self.assertEqual(out["ingredient_keys"], ["spf"])          # no products for replaced or removed engine steps
        self.assertEqual(REC["morning"][1]["instruction"], "Tranexamic acid")    # pure

    def test_latest_wins_and_revert_hands_back(self):
        out = rules.apply_routine_changes(REC, [chg("change", instruction="A"), chg("change", step_type="serum", instruction="B")])
        self.assertEqual(out["morning"][1]["instruction"], "B")
        out = rules.apply_routine_changes(REC, [chg("change", instruction="A"), chg("revert")])
        self.assertEqual(out["morning"][1]["instruction"], "Tranexamic acid")

    def test_change_survives_an_engine_that_no_longer_has_the_step(self):
        engine = dict(REC, morning=[s for s in REC["morning"] if s["type"] != "Serum"])
        out = rules.apply_routine_changes(engine, [chg("change", instruction="Azelaic acid 10%")])
        self.assertIn("Azelaic acid 10%", [s["instruction"] for s in out["morning"]])

    def test_phased_routine_changes_every_phase(self):
        phased = {"mode": "phased", "phases": [{"morning": list(REC["morning"]), "night": []}, {"morning": list(REC["morning"]), "night": []}]}
        out = rules.apply_routine_changes(phased, [chg("change", instruction="Panthenol")])
        self.assertTrue(all(p["morning"][1]["instruction"] == "Panthenol" for p in out["phases"]))

    def test_errors(self):
        types = {"cleanser", "serum", "spf"}
        self.assertEqual(rules.routine_change_errors("noon", "Serum", "change", "x", "", types, set(), False, False), ["part"])
        # Clinical review 7: change and remove need a note now, so these pass one ("n") to reach the check under test.
        self.assertEqual(rules.routine_change_errors("morning", "Toner", "change", "x", "n", types, set(), False, False), ["not_found"])
        self.assertEqual(rules.routine_change_errors("morning", "Serum", "change", "", "n", types, set(), False, False), ["instruction"])
        self.assertEqual(rules.routine_change_errors("morning", "Serum", "revert", "", "", types, set(), False, False), ["nothing_to_revert"])
        self.assertEqual(rules.routine_change_errors("morning", "Serum", "change", "x", "n", types, set(), True, False), ["pregnancy_confirm"])
        self.assertEqual(rules.routine_change_errors("morning", "Serum", "change", "x", "", types, set(), False, False), ["note_required"])
        self.assertEqual(rules.routine_change_errors("morning", "Serum", "add", "x", "", types, set(), False, False), ["exists"])
        self.assertEqual(rules.routine_change_errors("morning", "Toner", "add", "x", "", types, set(), False, False), [])


class DoctorRoutineTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.doctor = make_doctor(140, name="Dr. Rahman")
        self.other_doctor = make_doctor(141)
        self.patient = make_user(142)
        self.stranger = make_user(143)
        self.owner = make_user(149, is_staff=True, is_superuser=True)

    def analyse(self, user=None, **answers):
        self.client.force_login(user or self.patient)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="", **answers)))

    def booking(self, share=True, confirm=True, patient=None, doctor=None):
        doctor = doctor or self.doctor
        slot = make_slot(doctor, hours=48 + Booking.objects.count() * 2)
        booking, errors = services.create_booking(patient or self.patient, doctor, slot.pk, consent=True, share_result=share)
        self.assertEqual(errors, [])
        if confirm:
            txid = f"T{booking.pk:09d}"
            services.submit_payment(booking, txid)
            self.assertTrue(services.confirm_payment(booking, self.owner, txid))
        booking.refresh_from_db()
        return booking

    def test_change_shows_for_the_patient_on_the_web_and_in_the_api_and_is_logged(self):
        self.analyse()
        booking = self.booking()
        self.client.force_login(self.doctor.user)
        page = self.client.get(reverse("doctor_booking", args=[booking.pk]))
        self.assertContains(page, 'data-testid="doctor-routine"')
        self.assertContains(page, "Tranexamic")
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("doctor_booking_routine", args=[booking.pk]),
                             {"part": "morning", "action": "change", "step_type": "Serum", "instruction": "Azelaic acid 10% gel", "note": "Gentler"})
        self.assertEqual([m.to for m in mail.outbox], [[self.patient.email]])
        self.client.force_login(self.patient)
        web = self.client.get(reverse("my_routine"))
        self.assertContains(web, "Azelaic acid 10% gel")
        self.assertContains(web, "Changed by Dr. Rahman")
        api = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        serum = [s for s in api["morning"] if s["type"] == "Serum"][0]
        self.assertEqual((serum["instruction"], serum["changed_by"]), ("Azelaic acid 10% gel", "Dr. Rahman"))
        self.assertEqual(self.client.get(reverse("api_my_routine_changes")).json()["changes"][0]["instruction"], "Azelaic acid 10% gel")
        self.assertContains(self.client.get(reverse("my_bookings")), 'data-testid="my-routine-changes"')

    def test_regeneration_and_reanalysis_never_silently_undo_a_change(self):
        self.analyse()
        booking = self.booking()
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "change", "Azelaic acid 10% gel", note="Reason"), [])
        self.assertEqual(services.change_routine(booking, "night", "Cleanser", "remove", note="Reason"), [])
        for _ in range(2):                                    # regenerated twice
            self.client.force_login(self.patient)
            self.assertContains(self.client.get(reverse("my_routine")), "Azelaic acid 10% gel")
        self.analyse(concerns=["acne"], skin_goals=["glow"])  # the patient re-takes the quiz with different answers
        rec = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        self.assertIn("Azelaic acid 10% gel", [s["instruction"] for s in rec["morning"]])
        self.assertNotIn("Cleanser", [s["type"] for s in rec["night"]])
        # Clinical review 4: burning skin is a new safety flag, so the doctor's changes pause (they used to apply to every phase).
        self.analyse(reaction="burning")
        rec = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        self.assertEqual(rec["mode"], "phased")
        self.assertFalse(any("Azelaic acid 10% gel" in [s["instruction"] for s in p["morning"]] for p in rec["phases"]))
        self.assertEqual({(p["type"], p["reason"]) for p in rec["doctor_paused"]}, {("Serum", "changed"), ("Cleanser", "changed")})

    def test_revert_and_append_only_log(self):
        self.analyse()
        booking = self.booking()
        services.change_routine(booking, "morning", "Serum", "change", "A", note="Reason")
        services.change_routine(booking, "morning", "Serum", "revert")
        self.assertEqual(list(RoutineChange.objects.values_list("action", flat=True)), ["change", "revert"])
        self.client.force_login(self.patient)
        self.assertNotContains(self.client.get(reverse("my_routine")), "Changed by")
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "revert"), ["nothing_to_revert"])

    def test_removed_step_loses_its_products_and_is_listed(self):
        self.analyse()
        booking = self.booking()
        services.change_routine(booking, "morning", "Serum", "remove", note="Pause for now")
        self.client.force_login(self.patient)
        page = self.client.get(reverse("my_routine"))
        self.assertContains(page, 'data-testid="doctor-removed"')
        self.assertNotIn("tranexamic_acid", [m["ingredient_key"] for m in page.context["product_matches"]])

    def test_pregnant_patient_needs_confirmation_and_gets_the_ingredient_list(self):
        self.analyse(pregnancy="yes")
        booking = self.booking()
        card = services.routine_card(booking)
        self.assertTrue(card["pregnant"])
        self.assertTrue(card["pregnancy_ingredients"])
        self.assertTrue(all(i["pregnancy_safe"] for i in card["pregnancy_ingredients"]))     # the engine already filtered
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "change", "Retinol 0.3%", note="Reason"), ["pregnancy_confirm"])
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "change", "Azelaic acid", pregnancy_confirmed=True, note="Reason"), [])
        card = services.routine_card(booking)
        self.assertIn({"key": "", "label": "Azelaic acid", "pregnancy_safe": None}, card["pregnancy_ingredients"])
        self.client.force_login(self.doctor.user)
        self.assertContains(self.client.get(reverse("doctor_booking", args=[booking.pk])), 'data-testid="pregnancy-check"')

    def test_only_the_bookings_doctor_after_confirmation_with_a_shared_result(self):
        self.analyse()
        unshared = self.booking(share=False)
        unconfirmed = self.booking(confirm=False)
        booking = self.booking()
        self.assertEqual(services.change_routine(unshared, "morning", "Serum", "change", "x", note="Reason"), ["not_allowed"])
        self.assertEqual(services.change_routine(unconfirmed, "morning", "Serum", "change", "x", note="Reason"), ["not_allowed"])
        body = {"part": "morning", "action": "change", "step_type": "Serum", "instruction": "x", "note": "Reason"}
        for user in (self.other_doctor.user, self.stranger, self.patient):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("api_doctor_booking_routine", args=[booking.pk])).status_code, 404)
            self.assertEqual(self.client.post(reverse("api_doctor_booking_routine", args=[booking.pk]), body,
                                              content_type="application/json").status_code, 404)
            self.assertEqual(self.client.post(reverse("doctor_booking_routine", args=[booking.pk]), body).status_code, 404)
        self.client.force_login(self.doctor.user)
        for b in (unshared, unconfirmed):
            self.assertEqual(self.client.get(reverse("api_doctor_booking_routine", args=[b.pk])).status_code, 404)
        ok = self.client.post(reverse("api_doctor_booking_routine", args=[booking.pk]), body, content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual(ok.json()["history"][0]["action"], "change")
        self.assertFalse(RoutineChange.objects.exclude(booking=booking).exists())

    def test_edit_window_closes_30_days_after(self):
        self.analyse()
        booking = self.booking()
        Booking.objects.filter(pk=booking.pk).update(slot=make_slot(self.doctor, hours=-24 * 31))
        booking.refresh_from_db()
        self.assertEqual(services.change_routine(booking, "morning", "Serum", "change", "x", note="Reason"), ["not_allowed"])

    def test_other_patients_are_untouched_and_delete_my_data_removes_changes(self):
        self.analyse()
        other = make_user(144)
        self.analyse(user=other)
        services.change_routine(self.booking(), "morning", "Serum", "change", "Azelaic acid", note="Reason")
        self.client.force_login(other)
        self.assertNotContains(self.client.get(reverse("my_routine")), "Azelaic acid")
        self.client.force_login(self.patient)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("delete_my_data"))
        self.assertFalse(RoutineChange.objects.exists())

    def test_anonymous_results_never_get_changes(self):
        self.analyse()
        services.change_routine(self.booking(), "morning", "Serum", "change", "Azelaic acid", note="Reason")
        self.client.logout()
        page = self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        self.assertNotContains(page, "Azelaic acid")
        self.assertEqual(timedelta(days=30), rules.ROUTINE_EDIT_AFTER)
