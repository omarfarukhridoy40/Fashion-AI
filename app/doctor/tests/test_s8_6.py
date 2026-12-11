"""S8-6 (owner decision 6): prescriptions only by BMDC-verified doctors, labelled for the patient, logged; the pregnancy
confirmation still applies."""

from django.test import SimpleTestCase
from django.urls import reverse

from doctor import rules, services
from doctor.models import RoutineChange
from doctor.tests import test_dr6
from skin.rx_only import rx_terms_in

TYPES = {"cleanser", "serum", "spf"}


class RxRulesTest(SimpleTestCase):
    def errors(self, action="change", instruction="Tretinoin 0.025% cream", note="n", pregnant=False, confirmed=False, rx=True, verified=True):
        return rules.routine_change_errors("night", "Serum", action, instruction, note, TYPES, set(), pregnant, confirmed,
                                           is_prescription=rx, doctor_verified=verified)

    def test_terms(self):
        self.assertEqual(rx_terms_in("Tretinoin 0.025% and CLINDAMYCIN gel; tretinoin again"), ["tretinoin", "clindamycin"])
        self.assertEqual(rx_terms_in("Azelaic acid 10%, adapalene 0.1%, niacinamide"), [])
        self.assertEqual(rx_terms_in("nonsteroidal moisturiser"), [])        # whole words only

    def test_only_a_verified_doctor_prescribes(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.errors(verified=False), ["rx_not_allowed"])

    def test_a_prescription_only_medicine_must_be_marked(self):
        self.assertEqual(self.errors(rx=False), ["rx_flag_required"])
        self.assertEqual(self.errors(rx=False, instruction="Azelaic acid 10% gel"), [])

    def test_the_pregnancy_confirmation_stays(self):
        # Healthcare review H1: tretinoin is now refused outright in pregnancy, so this uses clindamycin.
        self.assertEqual(self.errors(pregnant=True, instruction="Clindamycin 1% gel"), ["pregnancy_confirm"])
        self.assertEqual(self.errors(pregnant=True, confirmed=True, instruction="Clindamycin 1% gel"), [])

    def test_s8_6_review_harmful_in_pregnancy_is_refused_even_when_confirmed(self):
        for medicine in ("Tretinoin 0.025% cream", "Spironolactone 50 mg", "Doxycycline 100 mg", "Tazarotene 0.1%", "Retino-A 0.05%"):
            self.assertEqual(self.errors(pregnant=True, confirmed=True, instruction=medicine), ["rx_pregnancy_unsafe"], medicine)
        self.assertEqual(self.errors(pregnant=False, instruction="Spironolactone 50 mg"), [])

    def test_s8_6_review_isotretinoin_never_goes_through_the_app(self):
        for medicine in ("Isotretinoin 10 mg", "Roaccutane 20 mg", "Accutane"):
            self.assertEqual(self.errors(instruction=medicine), ["rx_isotretinoin"], medicine)

    def test_s8_6_review_more_terms_and_brands(self):
        for text in ("Betnovate cream", "Dermovate", "Elocon", "Melacare", "Tri-Luma", "retin a 0.05%", "fusidic acid cream",
                     "mupirocin", "terbinafine 250 mg", "fluconazole", "clobetasone", "methotrexate", "tranexamic acid 500 mg tablet"):
            self.assertTrue(rx_terms_in(text), text)
        for text in ("tranexamic acid 3% serum", "salicylic acid 2%", "sulphur soap"):
            self.assertEqual(rx_terms_in(text), [], text)

    def test_only_an_added_or_changed_step(self):
        self.assertEqual(self.errors(action="remove"), ["rx_needs_a_step"])

    def test_the_step_carries_the_label(self):
        change = {"part": "morning", "step_type": "Serum", "action": "change", "instruction": "Clindamycin 1% gel", "note": "n",
                  "doctor_name": "Dr. Rahman", "prescription": True, "bmdc": "10140"}
        serum = [s for s in rules.apply_routine_changes(test_dr6.REC, [change])["morning"] if s["type"] == "Serum"][0]
        self.assertEqual(serum["prescribed_by"], "Dr. Rahman (BMDC 10140)")
        plain = dict(change, prescription=False, instruction="Azelaic acid 10%")
        serum = [s for s in rules.apply_routine_changes(test_dr6.REC, [plain])["morning"] if s["type"] == "Serum"][0]
        self.assertNotIn("prescribed_by", serum)


class PrescriptionFlowTest(test_dr6.DoctorRoutineTest):
    # Only the new tests here: the inherited DR-6 tests already run in their own module.
    def run(self, result=None):
        if not self._testMethodName.startswith("test_s8_6"):
            return None
        return super().run(result)

    def test_s8_6_a_verified_doctor_prescribes_and_the_patient_sees_who(self):
        self.analyse()
        booking = self.booking()
        self.client.force_login(self.doctor.user)
        with self.assertLogs("doctor.prescriptions", level="INFO") as logs:
            self.client.post(reverse("doctor_booking_routine", args=[booking.pk]),
                             {"part": "night", "action": "add", "step_type": "Treatment", "instruction": "Tretinoin 0.025% cream, pea-sized, 3 nights a week",
                              "note": "For comedonal acne", "is_prescription": "on"})
        self.assertIn(f"BMDC {self.doctor.bmdc_number}", logs.output[0])
        self.assertNotIn("Tretinoin", logs.output[0])                 # no health details in the log line
        change = RoutineChange.objects.get(step_type="Treatment")
        self.assertTrue(change.is_prescription)
        self.client.force_login(self.patient)
        web = self.client.get(reverse("my_routine"))
        self.assertContains(web, f"Prescribed by Dr. Rahman (BMDC {self.doctor.bmdc_number})")
        self.assertContains(web, 'data-testid="prescribed-by"')
        api = self.client.get(reverse("api_me_profile")).json()["routine"]["recommendation"]
        treatment = [s for s in api["night"] if s["type"] == "Treatment"][0]
        self.assertEqual(treatment["prescribed_by"], f"Dr. Rahman (BMDC {self.doctor.bmdc_number})")
        self.assertTrue(self.client.get(reverse("api_my_routine_changes")).json()["changes"][0]["prescription"])

    def test_s8_6_naming_a_prescription_medicine_without_marking_it_is_refused(self):
        self.analyse()
        booking = self.booking()
        errors = services.change_routine(booking, "night", "Treatment", "add", "Clindamycin 1% gel", note="Acne")
        self.assertEqual(errors, ["rx_flag_required"])
        self.assertFalse(RoutineChange.objects.exists())

    def test_s8_6_an_unverified_doctor_cannot_prescribe(self):
        self.analyse()
        booking = self.booking()
        type(self.doctor).objects.filter(pk=self.doctor.pk).update(verified=False)
        booking.refresh_from_db()
        errors = services.change_routine(booking, "night", "Treatment", "add", "Clindamycin 1% gel", note="Acne", is_prescription=True)
        self.assertIn(errors[0], ("not_allowed", "rx_not_allowed"))
        self.assertFalse(RoutineChange.objects.exists())

    def test_s8_6_the_owner_sees_the_prescription_log(self):
        self.analyse()
        booking = self.booking()
        self.assertEqual(services.change_routine(booking, "night", "Treatment", "add", "Clindamycin 1% gel", note="Acne", is_prescription=True), [])
        self.client.force_login(self.owner)
        page = self.client.get(reverse("admin:doctor_routinechange_changelist") + "?is_prescription__exact=1")
        self.assertContains(page, "Treatment")
        self.assertEqual(self.client.get(reverse("admin:doctor_routinechange_add")).status_code, 403)
