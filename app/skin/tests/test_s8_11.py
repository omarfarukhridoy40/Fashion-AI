"""
S8-11 (owner decision 13): the clinical decisions, each set to the safe, evidence-based option.

C1 phased template follows skin type; C2 no BHA toner on dehydrated skin and an acne 'see a dermatologist' note;
C3 phased acne note; C4 salicylic acid cleanser at night only; C5 an unsure or missing reaction answer counts as
reactive for the acid and active gates; C6 acne timeline and purge text; C7 wording; C8 caffeine eye cream type;
C9 tranexamic acid moves to the night when vitamin C is in the morning; C10 steroid advice and fairness creams;
C11 acid cleansers for sensitive skin; C12 Glow Challenge emergency line; C13 dashboard after a consultation;
C15 reactive skin and retinoids in Trend Picks.
"""

from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from skin.logic import RED_FLAG_ADVICE, run_skin_engine
from skin.management.commands.load_initial_data import AVOID_MAP, CONCERN_TIMELINES, GOALS_DB, INGREDIENT_DB, NEXT_GOALS
from skin.trends import NOT_FOR_YOU

from .test_tr1 import parse_inci, verdict

from .helpers import SeededTestCase, qd

OILY = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", reaction="fine",
            age_group="adult_20_27", experience="advanced", sleep="7-8", sun_exposure="medium_sun")
DRY = dict(after_wash="tight", after_hours="dry", pores="not_visible", flaky="often", reaction="fine",
           age_group="adult_20_27", experience="advanced", sleep="7-8", sun_exposure="medium_sun")
ACNE_NOTE = "If your spots aren't better after 8 to 12 weeks, or keep leaving dark marks, see a dermatologist."
PHASED_ACNE_NOTE = "If your spots are painful, inflamed or leaving dark marks, don't wait for Phase 3: book a dermatologist."


def run(**fields):
    return run_skin_engine(qd(**fields))


def steps(rec, slot):
    return rec[slot]


def texts(result):
    """Every user-facing engine sentence in a result (routine, notes, story, states)."""
    rec = result["recommendation"]
    out = list(rec.get("notes", [])) + [result.get("skin_story", "")] + [s["reason"] for s in result["skin_states"]]
    routines = rec.get("phases", []) if rec.get("mode") == "phased" else [rec]
    for routine in routines:
        for slot in ("morning", "night"):
            out += [step["instruction"] for step in routine.get(slot, [])] + [step["why"] for step in routine.get(slot, [])]
        out.append(routine.get("hero_why", ""))
    return out


class PhasedSkinTypeTest(SeededTestCase):
    """C1, C3."""

    def phased(self, base, **extra):
        result = run(**dict(base, reaction="burning", concerns=["acne"], **extra))
        self.assertEqual(result["recommendation"]["mode"], "phased")
        return result

    def test_oily_skin_gets_a_gel_cleanser_and_light_gel_moisturizer(self):
        result = self.phased(OILY)
        self.assertIn(result["skin_type"], ("Oily", "Combination"))
        phase1 = result["recommendation"]["phases"][0]
        self.assertEqual(phase1["morning"][0]["instruction"], "Gentle fragrance-free gel cleanser (non-foaming)")
        self.assertNotIn("milk", " ".join(s["instruction"] for slot in ("morning", "night") for s in phase1[slot]))
        moisturizers = [s for p in result["recommendation"]["phases"] for slot in ("morning", "night") for s in p[slot]
                        if s["type"] == "Moisturizer"]
        for step in moisturizers:
            self.assertEqual(step["instruction"], "Light ceramide gel moisturizer")
            self.assertEqual(step["ingredient"], "ceramides")

    def test_dry_skin_keeps_milk_cleanser_and_phase_3_ceramide_moisturizer(self):
        result = self.phased(DRY)
        self.assertEqual(result["skin_type"], "Dry")
        phases = result["recommendation"]["phases"]
        self.assertEqual(phases[0]["morning"][0]["instruction"], "Fragrance-free gentle milk cleanser")
        self.assertEqual(phases[0]["morning"][2]["instruction"], "Ceramide-rich moisturizer")
        phase3_moist = [s for s in phases[2]["morning"] if s["type"] == "Moisturizer"][0]
        self.assertEqual(phase3_moist["instruction"], "Ceramide moisturizer")
        self.assertEqual(phase3_moist["ingredient"], "ceramides")

    def test_phased_acne_gets_the_dont_wait_note(self):
        self.assertIn(PHASED_ACNE_NOTE, self.phased(OILY)["recommendation"]["notes"])
        no_acne = run(**dict(DRY, reaction="burning", concerns=["dryness"]))
        self.assertEqual(no_acne["recommendation"]["mode"], "phased")
        self.assertNotIn(PHASED_ACNE_NOTE, no_acne["recommendation"]["notes"])


class StandardRoutineGatesTest(SeededTestCase):
    """C2, C4, C5, C8, C9."""

    def test_no_bha_toner_on_dehydrated_skin(self):
        result = run(**dict(OILY, after_wash="tight", after_hours="oily_tzone", concerns=["acne", "comedones"]))
        self.assertIn("Dehydrated", [s["state"] for s in result["skin_states"]])
        self.assertEqual(result["recommendation"]["mode"], "standard")
        self.assertNotIn("salicylic_acid", result["recommendation"]["ingredient_keys"])

    def test_acne_gets_the_see_a_dermatologist_note(self):
        result = run(**dict(OILY, concerns=["acne"]))
        self.assertIn("acne", result["top_concerns"])
        self.assertIn(ACNE_NOTE, result["recommendation"]["notes"])
        self.assertNotIn(ACNE_NOTE, run(**dict(DRY, concerns=["dryness"]))["recommendation"]["notes"])

    def test_salicylic_acid_cleanser_is_for_night_only(self):
        result = run(**dict(OILY, experience="basic", concerns=["dullness"]))
        rec = result["recommendation"]
        self.assertEqual(rec["mode"], "standard")
        self.assertNotIn("salicylic_acid", rec["morning_keys"])
        self.assertIsNone(rec["morning"][0]["ingredient"])
        self.assertEqual(rec["night"][0]["ingredient"], "salicylic_acid")

    def test_unsure_or_missing_reaction_keeps_acids_and_actives_out(self):
        for reaction in ("unsure", None):
            fields = dict(OILY, concerns=["acne", "aging"], age_group="adult_35_plus")
            fields["reaction"] = reaction
            result = run(**fields)
            keys = result["recommendation"]["ingredient_keys"]
            for key in ("salicylic_acid", "retinol"):
                self.assertNotIn(key, keys, reaction)
            self.assertIn("niacinamide", keys)
            self.assertTrue(any("weren't sure how your skin reacts" in n for n in result["recommendation"]["notes"]), reaction)
        sure = run(**dict(OILY, concerns=["acne"]))
        self.assertIn("salicylic_acid", sure["recommendation"]["ingredient_keys"])
        self.assertFalse(any("weren't sure how your skin reacts" in n for n in sure["recommendation"]["notes"]))

    def test_unsure_reaction_does_not_change_scoring(self):
        unsure = run(**dict(OILY, concerns=["acne"], reaction="unsure"))
        slight = run(**dict(OILY, concerns=["acne"], reaction="slight"))
        self.assertEqual(unsure["scores"], slight["scores"])
        self.assertEqual(unsure["top_concerns"], slight["top_concerns"])

    def test_standard_caffeine_is_an_eye_cream(self):
        result = run(**dict(OILY, concerns=["dark_circles"]))
        caffeine = [s for s in result["recommendation"]["morning"] if s["ingredient"] == "caffeine"]
        self.assertEqual(len(caffeine), 1)
        self.assertEqual(caffeine[0]["type"], "Eye Cream")

    def test_tranexamic_acid_moves_to_night_with_vitamin_c(self):
        result = run(**dict(DRY, after_wash="normal", after_hours="normal", flaky="no", sun_exposure="high_sun",
                            concerns=["dullness", "pigmentation"]))
        rec = result["recommendation"]
        self.assertIn("vitamin_c", rec["morning_keys"])
        self.assertNotIn("tranexamic_acid", rec["morning_keys"])
        self.assertIn("tranexamic_acid", rec["night_keys"])

    def test_tranexamic_acid_stays_in_the_morning_without_vitamin_c(self):
        rec = run(**dict(DRY, after_wash="normal", after_hours="normal", flaky="no", concerns=["pigmentation"]))["recommendation"]
        self.assertNotIn("vitamin_c", rec["morning_keys"])
        self.assertIn("tranexamic_acid", rec["morning_keys"])


class WordingTest(SeededTestCase):
    """C7 engine wording."""

    RETIRED = ("This is reversible", "safe for your reactive skin", "gentle enough for your reactive skin", "essential for comedones",
               "dehydrated skin produces more oil", "refill immediately", "focuses on prevention", "the only ingredient",
               "highly effective for Bangladesh skin tones", "gentle enough for sensitive and dry")

    def test_retired_phrases_are_gone_from_results(self):
        cases = [
            dict(OILY, reaction="burning", experience="advanced", concerns=["oiliness", "comedones", "acne"]),
            dict(OILY, reaction="redness", concerns=["aging"], age_group="adult_35_plus"),
            dict(OILY, concerns=["none"]),
            dict(DRY, concerns=["pigmentation"]),
            dict(OILY, after_wash="normal", concerns=["oiliness"]),
        ]
        for fields in cases:
            joined = " ".join(texts(run(**fields)))
            for phrase in self.RETIRED:
                self.assertNotIn(phrase, joined, fields)

    def test_no_concern_note(self):
        notes = run(**dict(OILY, concerns=["none"]))["recommendation"]["notes"]
        self.assertIn("You didn't pick a concern, so this routine is based on your other answers.", notes)

    def test_steroid_advice(self):
        # Owner decision N-15 (12 Dec 2026, IC-8 review follow-up): no command; the sense (no sudden stop) is kept.
        self.assertEqual(
            RED_FLAG_ADVICE["prescription"],
            "If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, stopping it "
            "suddenly can cause a flare; a doctor can tell you how to come off it safely.")


class ContentTest(SimpleTestCase):
    """C6, C7, C10, C11 seed content."""

    def test_acne_timeline_and_purge_text(self):
        acne = CONCERN_TIMELINES["acne"]
        self.assertEqual(acne["weeks"], "6-8")
        self.assertIn("If you use an exfoliating acid, a few extra small spots in weeks 1 to 2 can happen.", acne["popup"])
        self.assertIn("If spots appear in new places, or your skin burns, stays red, swells or gets a rash, stop the new product "
                      "and let your skin settle.", acne["popup"])
        self.assertIn("still getting worse after 4 weeks", acne["popup"])
        self.assertIn("deep, painful", acne["popup"])
        self.assertNotIn("normal purging", acne["popup"])
        self.assertTrue(acne["purge_warning"])
        template = (Path(settings.BASE_DIR) / "templates" / "skin_profile" / "result.html").read_text(encoding="utf-8")
        self.assertIn("stop the new product and let your skin settle", template)
        self.assertNotIn("This is the active accelerating cell turnover", template)

    def test_ingredient_wording(self):
        self.assertIn("well tolerated by most skin, including sensitive skin", INGREDIENT_DB["niacinamide"]["why"])
        self.assertIn("the evidence for creams is smaller than for tablets", INGREDIENT_DB["tranexamic_acid"]["why"])
        azelaic = INGREDIENT_DB["azelaic_acid"]["why"]
        self.assertIn("it may sting a little at first", azelaic)
        self.assertNotIn("gentle for sensitive", azelaic)
        spf = INGREDIENT_DB["spf"]["caution"]
        self.assertIn("Reapply every two hours outdoors and after heavy sweating", spf)
        self.assertNotIn("zinc oxide", spf)

    def test_goal_and_next_goal_wording(self):
        self.assertIn("Phase 3 can add squalane at night if your skin is dry; skip it if your skin is oily.",
                      GOALS_DB["hydration_plump"]["roadmap_text"])
        self.assertNotIn("sealing facial oil", GOALS_DB["hydration_plump"]["roadmap_text"])
        lactic = NEXT_GOALS["pigmentation"]
        self.assertIn("once a week at first, after a patch test", lactic)
        self.assertIn("keep using sunscreen every day, and for a week after you stop", lactic)

    def test_avoid_lists(self):
        self.assertIn("Mixed or 'fairness' creams that contain a steroid", AVOID_MAP["pigmentation"])
        self.assertIn("Acid (BHA/AHA) cleansers", AVOID_MAP["sensitivity"])

    def test_migration_snapshot_matches_the_seed(self):
        from skin.migrations._content_2026_12_s8_11 import CONTENT
        for key, data in CONTENT["INGREDIENT_DB"].items():
            for field, value in data.items():
                self.assertEqual(INGREDIENT_DB[key][field], value, (key, field))
        for key, data in CONTENT["CONCERN_TIMELINES"].items():
            for field, value in data.items():
                self.assertEqual(CONCERN_TIMELINES[key][field], value, (key, field))
        for concern, names in CONTENT["AVOID_MAP"].items():
            for name in names:
                self.assertIn(name, AVOID_MAP[concern])
        for key, text in CONTENT["NEXT_GOALS"].items():
            self.assertEqual(NEXT_GOALS[key], text)
        for key, data in CONTENT["GOALS_DB"].items():
            self.assertEqual(GOALS_DB[key]["roadmap_text"], data["roadmap_text"])


class ChallengeWorseAdviceTest(SimpleTestCase):
    """C12."""

    def test_worse_advice_has_the_emergency_line(self):
        source = (Path(settings.BASE_DIR) / "growth" / "templates" / "growth" / "challenge.html").read_text(encoding="utf-8")
        self.assertIn("get emergency care if your lips or throat swell or breathing is hard", source)


class TrendRetinoidTest(SeededTestCase):
    """C15 (IC-4: checked by the one checker engine against the loaded tables)."""

    DB = None

    def test_reactive_skin_and_a_retinoid_is_not_for_you(self):
        user = {"skin_type": "Combination", "concerns": ["aging"], "routine_keys": [], "reactive": True}
        for inci in ("Water, Retinol", "Water, Retinyl Palmitate", "Water, Hydroxypinacolone Retinoate"):
            self.assertEqual(verdict(parse_inci(inci), user, self.DB, set())["verdict"], NOT_FOR_YOU, inci)
        self.assertNotEqual(verdict(parse_inci("Water, Retinol"), dict(user, reactive=False), self.DB, set())["verdict"], NOT_FOR_YOU)


class DashboardAfterConsultationTest(SeededTestCase):
    """C13."""

    def setUp(self):
        from doctor.tests.helpers import make_doctor, make_user
        from skin.tests.helpers import with_consent
        from skin.tests.test_red_flag import BASE

        super().setUp()
        self.user = make_user(711)
        self.doctor = make_doctor(712)
        self.client.force_login(self.user)
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="there is pus and oozing")))

    def book(self, status):
        from doctor import rules
        from doctor.models import Booking
        from doctor.tests.helpers import make_slot

        slot = make_slot(self.doctor, hours=-48 if status == "completed" else 48)
        return Booking.objects.create(patient=self.user, doctor=self.doctor, slot=slot, fee_bdt=500, consent_at=timezone.now() - timedelta(days=3),
                                      status=getattr(rules, status.upper()))

    def test_badge_before_a_consultation(self):
        page = self.client.get(reverse("dashboard"))
        self.assertContains(page, 'data-testid="red-flag-badge"')
        self.assertContains(page, "Please see a dermatologist")
        self.assertNotContains(page, "You've seen a doctor about this")

    def analysed_days_ago(self, days):
        from skin.models import UserSkinProfile
        UserSkinProfile.objects.filter(linked_user=self.user).update(updated_at=timezone.now() - timedelta(days=days))

    def test_badge_after_a_completed_consultation(self):
        self.analysed_days_ago(5)
        self.book("completed")
        page = self.client.get(reverse("dashboard"))
        self.assertContains(page, 'data-testid="red-flag-badge"')
        self.assertContains(page, "You've seen a doctor about this. Follow their advice, and book again if it changes or gets worse.")
        self.assertNotContains(page, "Please see a dermatologist")
        self.assertContains(page, reverse("book_dermatologist"))

    def test_a_confirmed_booking_is_not_a_consultation_yet(self):
        self.book("confirmed")
        self.assertContains(self.client.get(reverse("dashboard")), "Please see a dermatologist")


class ReviewFollowUpTest(SeededTestCase):
    """S8-11 healthcare review: H1 'not sure' reaches every acid gate; H2 the badge needs a consultation after the result."""

    def test_h1_unsure_reaction_drops_acids_from_the_next_goal_too(self):
        for concern in ("pigmentation", "comedones"):
            result = run(**dict(DRY, after_wash="normal", after_hours="normal", flaky="no", concerns=[concern], reaction="unsure"))
            self.assertTrue(result["reactive_filter"], concern)
            goal = result.get("next_goal") or result["recommendation"].get("next_goal") or ""
            self.assertNotRegex(goal.lower(), r"lactic|bha|salicylic|glycolic", concern)

    def test_h1_trend_picks_use_the_results_reactive_flag(self):
        from unittest import mock

        from skin import trend_views
        profile = mock.Mock(raw_input={"reaction": ["unsure"]})
        result = {"skin_type": "Dry", "top_concerns": [], "recommendation": {"ingredient_keys": []}, "reactive_filter": True}
        with mock.patch.object(trend_views.UserSkinProfile.objects, "filter") as flt, \
                mock.patch.object(trend_views, "_regenerate_result", return_value=result), \
                mock.patch.object(trend_views.FashionProfile.objects, "filter") as fashion, \
                mock.patch.object(trend_views, "_user_is_sensitivity_restricted", return_value=False):
            flt.return_value.first.return_value = profile
            fashion.return_value.only.return_value.first.return_value = None
            self.assertTrue(trend_views.trend_user(object())["reactive"])

    def test_h3_lactic_acid_texts_agree(self):
        lactic = INGREDIENT_DB["lactic_acid"]
        self.assertIn("once a week", lactic["caution"].lower())
        self.assertNotIn("twice a week", lactic["caution"].lower())
        self.assertNotIn("Safe for dry skin", lactic["why"])


class DashboardOldConsultationTest(DashboardAfterConsultationTest):
    """H2: a consultation from before this result is not about this red flag."""

    def test_badge_after_a_completed_consultation(self):
        pass

    def test_h2_an_older_consultation_still_says_see_a_dermatologist(self):
        self.book("completed")          # 48 hours ago; the result is from now
        page = self.client.get(reverse("dashboard"))
        self.assertContains(page, "Please see a dermatologist")
        self.assertNotContains(page, "You've seen a doctor about this")
