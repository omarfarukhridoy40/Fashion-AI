"""
TR-1: Trend Picks and "Is this viral product right for me?" (parser and verdict, pages, API).

IC-4 (Sprint 9): the verdict is the one checker engine (skin/ingredients/), read against the loaded ingredient
knowledge, so these classes are seeded. Expectations that changed carry their reason inline ("IC-4:").
"""

import re

from django.test import SimpleTestCase

from skin.ingredient_data import ROUTINE_KEYS
from skin.ingredients import service
from skin.ingredients import verdict as engine
from django.urls import reverse

from doctor.tests.helpers import make_user
from skin import trends
from skin.models import TrendItem
from skin.tests.helpers import SeededTestCase, with_consent
from skin.tests.test_red_flag import BASE
from skin.trends import CARE, GOOD, NOT_FOR_YOU, NOT_NEEDED, item_fits


def parse_inci(text):
    return service.profile_for_text(text)


def verdict(profile, user, db=None, unsafe=None):
    """The personal verdict of the one engine (db and unsafe are the loaded tables now)."""
    return engine.check(profile, user, service.tables())["personal"]


def routine_keys(profile):
    return [k for k in profile["keys"] if k in ROUTINE_KEYS]


DB = {
    "niacinamide": {"label": "Niacinamide 5%", "targets": ["acne", "pigmentation"], "sensitivity_safe": True, "phase_min": 1},
    "retinol": {"label": "Retinol 0.3%", "targets": ["aging"], "sensitivity_safe": False, "phase_min": 3},
    "vitamin_c": {"label": "Vitamin C", "targets": ["dullness"], "sensitivity_safe": False, "phase_min": 2},
    "salicylic_acid": {"label": "Salicylic Acid 2%", "targets": ["acne"], "sensitivity_safe": False, "phase_min": 2},
    "hyaluronic_acid": {"label": "Hyaluronic Acid", "targets": ["dehydration"], "sensitivity_safe": True, "phase_min": 1},
}
UNSAFE = {"retinol", "salicylic_acid", "alpha_arbutin", "tranexamic_acid"}
PLAIN = {"skin_type": "Combination", "concerns": ["acne"], "routine_keys": []}


class ParseInciTest(SeededTestCase):
    def test_maps_names_brackets_and_strengths(self):
        parsed = parse_inci("Aqua (Water), Niacinamide 10%, Sodium Hyaluronate, Ceramide NP, Palmitoyl Tripeptide-1, "
                            "Cocos Nucifera (Coconut) Oil, Glycerin.")
        self.assertEqual(routine_keys(parsed), ["niacinamide", "hyaluronic_acid", "ceramides", "peptides", "glycerin"])
        self.assertNotIn("pore_clogging", parsed["flags"])      # IC-1: no comedogenic ratings (owner's Sprint 9 spec)
        self.assertEqual(parsed["unknown"], [])

    def test_lists_names_it_does_not_know(self):
        parsed = parse_inci("Water, Snail Secretion Filtrate, Niacinamide\nMystery Complex X")
        self.assertEqual(parsed["unknown"], ["Mystery Complex X"])      # IC-1: snail secretion filtrate is now known

    def test_safety_mappings(self):
        parsed = parse_inci("Hydroxypinacolone Retinoate, Betaine Salicylate, Ethylhexyl Salicylate, Hydroquinone, Glycolic Acid")
        self.assertEqual(routine_keys(parsed), ["retinol", "salicylic_acid", "spf"])        # a UV filter salicylate is not BHA
        # IC-2: hydroquinone is on the restricted (medicine-only) list, pregnancy-unsafe
        self.assertEqual([(h["term"], h["pregnancy_unsafe"]) for h in parsed["safety"]], [("hydroquinone", True)])
        self.assertIn("exfoliant", parsed["flags"])

    def test_fragrance_oils_and_alcohols(self):
        parsed = parse_inci("Alcohol Denat., Cetearyl Alcohol, Parfum, Lavandula Angustifolia (Lavender) Oil, Linalool")
        self.assertLessEqual({"drying_alcohol", "essential_oil", "fragrance", "eu_fragrance_allergen"}, set(parsed["flags"]))
        self.assertNotIn("drying_alcohol", parse_inci("Cetearyl Alcohol, Cetyl Alcohol")["flags"])      # fatty alcohols are not drying

    def test_long_input_is_capped(self):
        self.assertLessEqual(parse_inci(", ".join(["Water"] * 500))["count"], trends.MAX_TOKENS)
        self.assertTrue(parse_inci(", ".join(["Water"] * 500))["truncated"])
        self.assertEqual(parse_inci("")["keys"], [])


class VerdictTest(SeededTestCase):
    def run_verdict(self, text, **user):
        return verdict(parse_inci(text), dict(PLAIN, **user), DB, UNSAFE)

    def test_pregnancy_uses_the_floor(self):
        found = self.run_verdict("Water, Retinol, Niacinamide", pregnant=True)
        self.assertEqual(found["verdict"], NOT_FOR_YOU)
        self.assertIn("pregnancy", found["reasons"][0]["text"])
        self.assertEqual(self.run_verdict("Water, Hydroquinone", pregnant=True)["verdict"], NOT_FOR_YOU)
        self.assertNotEqual(self.run_verdict("Water, Retinol")["verdict"], NOT_FOR_YOU)

    def test_reactive_skin_and_acids(self):
        self.assertEqual(self.run_verdict("Water, Glycolic Acid", reactive=True)["verdict"], NOT_FOR_YOU)

    def test_barrier_repair_holds_back_strong_actives(self):
        found = self.run_verdict("Water, Ascorbic Acid", phased="barrier_state")
        self.assertEqual(found["verdict"], NOT_FOR_YOU)
        self.assertIn("barrier", found["reasons"][0]["text"])
        # IC-4: read against the real ingredient table, where niacinamide is phase 2 (the old fake table said 1), so a
        # gentle hydrator is the example of what a barrier-repair plan may use now.
        self.assertEqual(self.run_verdict("Water, Sodium Hyaluronate", phased="barrier_state")["verdict"], GOOD)

    def test_care_reasons(self):
        self.assertEqual(self.run_verdict("Water, Parfum, Niacinamide", sensitive=True)["verdict"], CARE)
        # IC-4: clashes are morning/night aware (design §3.5): the message names the other slot.
        clash = self.run_verdict("Water, Retinol", am=["vitamin_c"], routine_keys=["vitamin_c"])
        self.assertEqual(clash["verdict"], CARE)
        self.assertIn("different days", clash["reasons"][0]["text"])
        # IC-4 owner spec "do I need it": a gentle duplicate of the routine is Not needed (was Use with care).
        double = self.run_verdict("Water, Niacinamide", routine_keys=["niacinamide"])
        self.assertEqual((double["verdict"], double["reasons"][0]["code"]), (NOT_NEEDED, "duplicate"))
        # Owner decision N-15 (12 Dec 2026): "Using one or the other is usually enough" (was "Don't double up").
        self.assertIn("one or the other", self.run_verdict("Water, Retinol", pm=["retinol"], routine_keys=["retinol"])["reasons"][0]["text"])
        self.assertEqual(self.run_verdict("Mystery Complex X")["verdict"], CARE)
        # IC-1: no comedogenic ratings (owner's Sprint 9 spec), so coconut oil no longer gives Use with care.
        self.assertEqual(self.run_verdict("Coconut Oil, Water", skin_type="Oily")["verdict"], GOOD)

    def test_good_fit_gives_reasons_without_treatment_claims(self):
        found = self.run_verdict("Water, Niacinamide, Zinc Oxide")
        self.assertEqual(found["verdict"], GOOD)
        self.assertEqual(found["good"][0]["args"], {"name": "Niacinamide 5%", "concerns": ["acne"]})

    def test_no_message_claims_a_product_treats_or_cures(self):
        source = open(engine.__file__, encoding="utf-8").read()
        messages = re.findall(r'gettext_noop\(("(?:[^"\\]|\\.)*"(?:\s*"(?:[^"\\]|\\.)*")*)\)', source)
        self.assertGreater(len(messages), 10)
        for message in messages:
            self.assertIsNone(re.search(r"\b(treat|treats|cure|cures|heal|heals|fix|fixes)\b", message, re.I), message)


class ItemFitsTest(SimpleTestCase):
    def test_every_condition_must_match(self):
        user = {"concerns": ["acne"], "skin_type": "Oily", "persona": None, "season": "winter", "budget": None}
        self.assertEqual(item_fits({"concerns": ["acne", "aging"], "skin_types": ["Oily"]}, user), (True, [("concerns", ["acne"]), ("skin_type", "Oily")]))
        self.assertFalse(item_fits({"skin_types": ["Dry"]}, user)[0])
        self.assertFalse(item_fits({"personas": ["student"]}, user)[0])          # unknown persona never matches a persona rule
        self.assertTrue(item_fits({}, user)[0])


class TrendPagesTest(SeededTestCase):
    def setUp(self):
        self.user = make_user(621)
        self.client.force_login(self.user)

    def save_profile(self, **answers):
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="", **answers)))

    def item(self, **kw):
        # IC-4: a centella item, because the test user's routine already has niacinamide and a duplicate of the
        # routine is "Not needed" and no longer a pick (owner spec "do I need it").
        return TrendItem.objects.create(**dict(dict(title="Viral Niacinamide Serum", why_trending="Everywhere on TikTok",
                                                    ingredient_keys=["centella"], fit_concerns=["acne"]), **kw))

    def test_fitting_items_show_with_the_reason(self):
        self.save_profile()
        shown = self.item()
        self.item(title="Dry Only Balm", fit_concerns=[], fit_skin_types=["Dry"])
        page = self.client.get(reverse("trend_picks"))
        self.assertEqual([p["item"] for p in page.context["picks"]], [shown])
        self.assertContains(page, "Picked for your concerns")

    def test_not_for_you_items_are_hidden(self):
        self.save_profile(pregnancy="yes")
        self.item(title="Retinol Bomb", ingredient_keys=["retinol"])
        self.assertEqual(self.client.get(reverse("trend_picks")).context["picks"], [])
        page = self.client.post(reverse("trend_check"), {"inci": "Water, Retinol, Mystery Complex X"})
        self.assertEqual(page.context["result"]["verdict"], NOT_FOR_YOU)
        self.assertContains(page, "Mystery Complex X")
        self.assertEqual(page["Cache-Control"], "no-store")

    def test_check_a_trend_item_by_id(self):
        self.save_profile()
        item = self.item(ingredient_keys=["niacinamide"])
        page = self.client.post(reverse("trend_check"), {"item": str(item.pk)})
        # IC-4 owner spec "do I need it": the routine already has niacinamide, so Not needed (was Use with care).
        self.assertEqual(page.context["result"]["verdict"], NOT_NEEDED)
        self.assertEqual(self.client.post(reverse("trend_check"), {}).context["error"], "Pick a trend item or paste an ingredient list.")

    def test_without_a_profile_or_signed_out(self):
        self.assertRedirects(self.client.get(reverse("trend_picks")), reverse("my_routine"), fetch_redirect_response=False)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("trend_picks")).status_code, 302)

    def test_api(self):
        self.save_profile()
        self.item()
        picks = self.client.get("/api/v1/trends/").json()["picks"]
        self.assertEqual([p["title"] for p in picks], ["Viral Niacinamide Serum"])
        check = self.client.post("/api/v1/trends/check/", {"inci": "Water, Glycolic Acid"}, content_type="application/json")
        self.assertEqual(check.status_code, 200)
        self.assertIn(check.json()["verdict"], (GOOD, CARE, NOT_FOR_YOU))
        for bad in ({}, {"inci": "x" * 5001}, {"item": "1"}, {"item": True}):
            self.assertEqual(self.client.post("/api/v1/trends/check/", bad, content_type="application/json").status_code, 400, bad)
        self.assertEqual(self.client.post("/api/v1/trends/check/", {"item": 999999}, content_type="application/json").status_code, 404)


class ReviewFollowUpTest(SeededTestCase):
    """TR-1 healthcare review 1-7, 10 and django review H1-H2, M3."""

    def run_verdict(self, text, **user):
        return verdict(parse_inci(text), dict(PLAIN, **user), DB, UNSAFE)

    def test_every_spelling_of_a_floor_family_is_caught(self):
        parsed = parse_inci("Retinyl Propionate, Isotretinoin, Trifarotene, Capryloyl Salicylic Acid, Beta-Arbutin, Cetyl Tranexamate")
        self.assertEqual(routine_keys(parsed), ["retinol", "salicylic_acid", "alpha_arbutin", "tranexamic_acid"])
        self.assertEqual(routine_keys(parse_inci("Benzyl Salicylate")), [])                    # a fragrance, not BHA
        self.assertEqual(self.run_verdict("Water, Niacinamide, Retinyl Linoleate", pregnant=True)["verdict"], NOT_FOR_YOU)

    def test_a_partly_read_list_is_never_good_fit(self):
        found = self.run_verdict("Water, Niacinamide, Mystery Complex X")
        self.assertEqual(found["verdict"], CARE)
        pregnant = self.run_verdict("Water, Niacinamide, Mystery Complex X", pregnant=True)
        self.assertTrue(any("ask your doctor" in r["text"] for r in pregnant["reasons"]))

    def test_a_cut_list_is_reported(self):
        parsed = parse_inci(", ".join(["Water"] * 400) + ", Parfum")
        self.assertTrue(parsed["truncated"])
        self.assertEqual(verdict(parsed, PLAIN, DB, UNSAFE)["verdict"], CARE)

    def test_never_ingredients_for_anyone(self):
        for name in ("Mercurous Chloride", "Clobetasol Propionate", "Betamethasone Valerate"):
            self.assertEqual(self.run_verdict(f"Water, {name}, Niacinamide")["verdict"], NOT_FOR_YOU, name)
        # IC-4 owner spec: restricted / medicine-only is "use only with a doctor's advice" -> Not for you (was Use with care).
        found = self.run_verdict("Water, Hydroquinone")
        self.assertEqual((found["verdict"], found["reasons"][0]["code"]), (NOT_FOR_YOU, "medicine_only"))

    def test_phased_strong_actives_without_a_table_row(self):
        found = verdict(parse_inci("Water, Tranexamic Acid"), dict(PLAIN, phased="barrier_state"))
        self.assertEqual(found["verdict"], NOT_FOR_YOU)

    def test_benzoyl_peroxide_and_reactive_skin(self):
        self.assertEqual(self.run_verdict("Water, Benzoyl Peroxide", reactive=True)["verdict"], NOT_FOR_YOU)

    def test_uv_filter_wording_and_hexanediol(self):
        found = self.run_verdict("Water, Titanium Dioxide, 1,2-Hexanediol")
        self.assertEqual(found["verdict"], GOOD)
        self.assertTrue(any("SPF 30" in g["text"] for g in found["good"]))

    def test_essential_oils_without_oil_at_the_end(self):
        self.assertIn("essential_oil", parse_inci("Rosa Damascena Flower Oil, Jasminum Officinale (Jasmine) Oil Extract")["flags"])

    def test_adversarial_input_is_fast(self):
        import time
        start = time.monotonic()
        for text in ("1" * 5000, " " * 5000, "(" * 5000, "a" * 5000):
            parse_inci(text)
        self.assertLess(time.monotonic() - start, 1.0)


class ReviewFollowUpPagesTest(TrendPagesTest):
    def test_old_items_drop_off_and_curated_unknowns_count(self):
        from datetime import timedelta

        from django.utils import timezone
        self.save_profile()
        self.item(title="Old", week_of=timezone.localdate() - timedelta(weeks=9))
        self.item(title="Odd", ingredient_keys=[], inci_text="Water, Mystery Complex X")
        picks = self.client.get(reverse("trend_picks")).context["picks"]
        self.assertEqual([(p["title"], p["verdict"]) for p in picks], [("Odd", CARE)])

    def test_web_check_is_throttled(self):
        from unittest import mock
        self.save_profile()
        with mock.patch("skin.trend_views.rate_allowed", return_value=False):
            self.assertEqual(self.client.post(reverse("trend_check"), {"inci": "Water"}).status_code, 429)

    def test_admin_validation_of_conditions(self):
        from django.core.exceptions import ValidationError
        item = TrendItem(title="x", why_trending="y", fit_skin_types=["oily"], fit_seasons=["spring"])
        with self.assertRaises(ValidationError) as ctx:
            item.full_clean()
        self.assertEqual(set(ctx.exception.message_dict) & {"fit_skin_types", "fit_seasons"}, {"fit_skin_types", "fit_seasons"})
