"""
IC-9 / IC-10 healthcare review follow-up (12 Dec 2026): the steroid texts (H1, H4, H5, L8, L9), the fourth red-flag question
(H1), eight more steroid generic names (H7, migration 0045), the sunscreen coach texts checked against their sources (H2, H3,
H6, L10, L11, L12) and the DF-1 consent wording (L13, consent version 2026-12-5).
"""

import importlib
from pathlib import Path

from django.apps import apps as django_apps
from django.conf import settings
from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation

from skin import anonymise
from skin import views as skin_views
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import medicine, service
from skin.ingredients import sunscreen as ss
from skin.models import SafetySubstance
from skin.rx_only import STEROID_TERMS, rx_terms_in

from .helpers import SeededTestCase
from .test_ic8c import problems
from .test_ic9 import entry

H7_TERMS = ("beclometasone", "beclomethasone", "diflucortolone", "alclometasone", "fluocinonide", "prednicarbate", "flumetasone",
            "flumethasone")
MIGRATION = "skin.migrations.0045_ic9_healthcare_review"


class SteroidTextsTest(SimpleTestCase):
    def test_long_use_pregnancy_stopping_and_the_vitamin_d_label(self):
        about = medicine.describe(["calcipotriol", "betamethasone dipropionate", "tretinoin"])
        self.assertIn("Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible "
                      "blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker "
                      "patches. Near the eyes, long use can raise eye pressure.", about["to_know"])
        self.assertIn("Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly.", about["to_know"])
        self.assertEqual(about["pregnancy_note"], "Not suggested in pregnancy. If you are pregnant, could become pregnant or are "
                                                  "breastfeeding, the doctor who prescribed it can advise.")
        self.assertIn({"kind": "vitamin_d", "label": "Vitamin D-like medicine", "name": "calcipotriol"}, about["others"])

    def test_the_fourth_question_and_its_outcomes(self):
        self.assertEqual([key for key, _text in medicine.RF_QUESTIONS], ["ring", "spreading", "came_back", "face_or_child"])
        self.assertEqual(dict(medicine.RF_QUESTIONS)["face_or_child"],
                         "Is it on the face or near the eyes, or on a baby or young child?")
        no = {"ring": False, "spreading": False, "came_back": False}
        self.assertIsNone(medicine.red_flag_outcome(no))
        self.assertEqual(medicine.red_flag_outcome({**no, "face_or_child": True}), medicine.SEE_DOCTOR)
        self.assertEqual(medicine.red_flag_outcome({**no, "face_or_child": False}), medicine.CLEAR)
        self.assertEqual(medicine.red_flag_text(medicine.CLEAR), [
            "None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If the rash "
            "spreads, changes, or hasn't settled within a week or two, a doctor can check it."])
        self.assertEqual(medicine.RF_INTRO, "Four quick questions about the rash. Your answers are not saved.")

    def test_calm_words_and_bangla_drafts(self):
        texts = [medicine.LONG_USE, medicine.STOPPING, medicine.PREGNANCY, medicine.KIND_LABELS["vitamin_d"], medicine.RF_INTRO,
                 medicine.RF_CLEAR, medicine.RF_INCOMPLETE, dict(medicine.RF_QUESTIONS)["face_or_child"], ss.AMOUNT, ss.GENEROUS,
                 ss.TWO_FINGERS, ss.MAY_DO_TINTED, ss.MIDDAY, ss.COST, "Answer all four questions with true or false."]
        for text in texts:
            self.assertEqual(problems(text), [], text)
            with translation.override("bn"):
                self.assertRegex(translation.gettext(text), r"[ঀ-৿]", text)

    def test_h7_names_are_steroids_and_paste_scanned(self):
        for term in H7_TERMS:
            self.assertIn(term, STEROID_TERMS)
            self.assertTrue(medicine.is_steroid_name(f"{term} dipropionate"), term)
            self.assertEqual(rx_terms_in(f"Aqua, {term.title()} Valerate, Glycerin", brands=False), [term])
            self.assertIn((term, *safety_seed._STEROID), [row[:3] for row in safety_seed.restricted_rows()])


class SunscreenTextsTest(SimpleTestCase):
    def test_the_texts_say_only_what_their_sources_say(self):
        self.assertIn("over an average adult's face and neck", ss.AMOUNT)
        self.assertEqual(ss.GENEROUS, "Cancer Council Australia's everyday guide: about 1 teaspoon (5 ml) for the face, including "
                                      "the neck and ears.")
        self.assertIn("The American Academy of Dermatology suggests at least 1 teaspoon for the face, about this amount.", ss.TWO_FINGERS)
        self.assertIn("used it for the head, face and neck together", ss.TWO_FINGERS)
        self.assertNotIn("hot days", ss.MIDDAY)
        self.assertTrue(ss.MIDDAY.startswith("The sun's UV is strongest from two hours before to two hours after solar noon"))
        self.assertIn("iron oxides also blocks some visible light", ss.MAY_DO_TINTED)
        self.assertIn("at the tested amount", ss.COST)
        self.assertEqual((ss.FACE_CM2, ss.NECK_CM2), (565, 320))

    def test_the_coach_keeps_its_sources(self):
        coach = service.sunscreen_coach()
        self.assertEqual([s["name"] for s in coach["generous_sources"]], ["Cancer Council Australia"])
        self.assertEqual([s["name"] for s in coach["two_fingers_sources"]], ["American Academy of Dermatology", "Taylor and Diffey, BMJ 2002"])
        self.assertEqual([s["name"] for s in coach["may_do_sources"]], ["American Academy of Dermatology"])


class RedFlagFourthQuestionTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse("medicine_check", args=[entry("Elocon").pk])
        self.api = reverse("api_medicine_red_flags", args=[entry("Elocon").pk])

    def test_face_or_child_yes_reads_worth_showing_a_doctor(self):
        html = self.client.post(self.url, {"ring": "no", "spreading": "no", "came_back": "no", "face_or_child": "yes"}).content.decode()
        self.assertIn('data-outcome="see_doctor"', html)
        self.assertIn('data-testid="rf-face_or_child-yes"', html)
        self.assertIn('data-testid="rf-book"', html)
        body = self.client.post(self.api, {"ring": False, "spreading": False, "came_back": False, "face_or_child": True},
                                content_type="application/json").json()
        self.assertEqual(body["outcome"], "see_doctor")


class SteroidContentTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_the_seeded_rows(self):
        for term in ("clobetasol", *H7_TERMS):
            row = SafetySubstance.objects.get(level="restricted", term=term)
            self.assertEqual((row.reason, row.reason_bn, row.rx_only), (*safety_seed._STEROID, True), term)

    def test_a_paste_with_each_new_name_is_flagged(self):
        for term in H7_TERMS:
            found = service.check(service.profile_for_text(f"Aqua, {term.title()} Dipropionate, Glycerin"), None)
            self.assertEqual(found["safety"]["level"], "restricted", term)
            self.assertIn("restricted_rx", {f["code"] for f in found["safety"]["findings"]}, term)
            self.assertIn("Near the eyes, long use can raise eye pressure.", " ".join(f["text"] for f in found["safety"]["findings"]))

    def test_the_migration_changes_only_old_texts_and_reverses(self):
        migration = importlib.import_module(MIGRATION)
        SafetySubstance.objects.filter(term="clobetasol").update(reason=migration._STEROID_OLD[0], reason_bn=migration._STEROID_OLD[1])
        SafetySubstance.objects.filter(term="betamethasone").update(reason="An admin's own text.")
        SafetySubstance.objects.filter(term="fluocinonide").update(reason="An admin's own text.")
        migration.forwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.filter(term="clobetasol").values_list("reason", "reason_bn").get(), migration._STEROID_NEW)
        self.assertEqual(SafetySubstance.objects.get(term="betamethasone").reason, "An admin's own text.")
        migration.backwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.filter(term="clobetasol").values_list("reason", "reason_bn").get(), migration._STEROID_OLD)
        self.assertEqual(set(SafetySubstance.objects.filter(term__in=H7_TERMS).values_list("term", flat=True)), {"fluocinonide"})
        migration.forwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.filter(term__in=H7_TERMS).count(), len(H7_TERMS))
        self.assertEqual(SafetySubstance.objects.get(term="fluocinonide").reason, "An admin's own text.")
        self.assertEqual(migration._STEROID_NEW, safety_seed._STEROID)          # the seed and the migration agree

    def test_the_migration_skips_an_empty_database(self):
        from skin.models import Ingredient

        migration = importlib.import_module(MIGRATION)
        Ingredient.objects.all().delete()
        SafetySubstance.objects.all().delete()
        migration.forwards(django_apps, None)
        self.assertFalse(SafetySubstance.objects.exists())


class ConsentWordingTest(SimpleTestCase):
    def test_the_df1_consent_says_not_linked_and_has_a_new_version(self):
        html = (Path(settings.BASE_DIR) / "templates" / "skin_profile" / "skin_form.html").read_text(encoding="utf-8")
        self.assertIn("that copy is not linked to me, so it stays", html)
        self.assertNotIn("can't be traced back to me", html)
        self.assertEqual(skin_views.CONSENT_VERSION, "2026-12-5")
        self.assertIn(skin_views.CONSENT_VERSION, anonymise.KEEP_CONSENT_VERSIONS)
        self.assertIn(skin_views.CONSENT_VERSION, anonymise.SCAN_KEEP_CONSENT_VERSIONS)
        self.assertIn("2026-12-4", anonymise.SCAN_KEEP_CONSENT_VERSIONS)          # scans kept under the earlier text stay kept
