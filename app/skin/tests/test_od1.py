"""
OD-1 (Sprint 11): the PR #11 decisions and two small fixes.
(b) N-18b: a finding on a "not suggested" substance (mercury) reads "Not suggested", as the safety label and as the personal
    verdict label, signed in or out; precedence "Not suggested" > "Ask a doctor first" > "Use with care".
(c) N-18c: every prescription-medicine brand name is left out of the paste scan (generic names only); doctor steps keep them.
(d) N-18d: the dashboard consent box says "is not linked to me", with a new consent version that keeps the same meaning.
FA-13: the planner's research range is labelled "older research estimate". Go-live: DJANGO_SECRET_KEY_FALLBACKS in render.yaml.
"""

import re
import unittest
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation

from doctor.tests.helpers import make_user
from skin import anonymise, rx_only, views
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.models import SafetySubstance

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_ic8c import problems
from .test_red_flag import BASE

APP = Path(settings.BASE_DIR)
BRANDS = {"retin a", "retino a", "accutane", "roaccutane", "melacare", "tri luma", "betnovate", "dermovate", "diprosone", "elocon"}


class NotSuggestedLabelsTest(SimpleTestCase):
    def test_the_safety_label(self):
        mercury = {"code": "banned_substance", "not_suggested": True}
        self.assertEqual(service.safety_label(engine.BANNED, [mercury]), "Not suggested")
        self.assertEqual(service.safety_label(engine.RESTRICTED, [{"code": "restricted_rx"}, mercury]), "Not suggested")
        self.assertEqual(service.safety_label(engine.BANNED, [{"code": "banned_substance", "not_suggested": False}]), "Caution")

    def test_the_personal_label_and_its_precedence(self):
        mercury = [{"code": "banned_substance", "not_suggested": True}]
        reasons = [{"level": engine.NOT_FOR_YOU, "code": code} for code in ("banned", "pregnancy", "medicine_only", "red_flag")]
        self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, reasons, mercury), "Not suggested")
        self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, reasons[:2]), "Ask a doctor first")
        self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, reasons[:1]), "Use with care")
        self.assertEqual(service.verdict_label(engine.NOT_FOR_YOU, reasons[:1], [{"code": "banned_substance"}]), "Use with care")
        self.assertEqual(service.verdict_label(engine.GOOD, [], mercury), "Good fit")   # only a "not for you" verdict changes

    def test_the_label_reads_calmly(self):
        self.assertEqual(service.NOT_SUGGESTED, "Not suggested")
        self.assertEqual(problems(service.NOT_SUGGESTED), [])


class NotSuggestedDataTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_mercury_is_seeded_not_suggested_and_nothing_else(self):
        flagged = set(SafetySubstance.objects.filter(not_suggested=True).values_list("term", flat=True))
        self.assertIn("mercury", flagged)
        self.assertEqual(flagged, set(safety_seed.NOT_SUGGESTED_TERMS) & set(SafetySubstance.objects.values_list("term", flat=True)))
        mercury_rows = {row[0] for row in safety_seed.BANNED if row[2] == safety_seed._MERCURY[0]}     # every mercury name, no other
        self.assertEqual(set(safety_seed.NOT_SUGGESTED_TERMS), mercury_rows)
        self.assertFalse(SafetySubstance.objects.filter(not_suggested=True, term="hydroquinone").exists())

    def test_the_admin_can_edit_the_flag(self):
        from django.contrib import admin
        from django.test import RequestFactory
        request = RequestFactory().get("/")
        request.user = make_user(1803)
        request.user.is_staff = request.user.is_superuser = True
        model_admin = admin.site._registry[SafetySubstance]
        self.assertIn("not_suggested", model_admin.get_form(request).base_fields)
        self.assertIn("not_suggested", model_admin.list_filter)

    def test_a_pasted_list_with_mercury(self):
        with translation.override("en"):
            result = service.check(service.profile_for_text("Aqua, Mercury, Glycerin"), None)
        self.assertEqual(result["safety"]["level_label"], "Not suggested")
        self.assertIsNone(result["personal"])
        reason = SafetySubstance.objects.get(term="mercury").reason
        self.assertTrue(any(reason in f["text"] for f in result["safety"]["findings"]))    # the reviewed text stays

    def test_the_product_page_signed_out_and_in(self):
        product = make_product(name="Testbrand Glow Cream", inci_raw="Aqua, Mercury, Glycerin", source_kind="manufacturer")
        url = reverse("product_check", args=[product.pk])
        self.assertContains(self.client.get(url), 'data-testid="ic-level">Not suggested<')
        self.client.force_login(make_user(1801))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(url)
        self.assertContains(page, 'data-testid="ic-level">Not suggested<')
        self.assertContains(page, '<span class="chip">Not suggested</span>', html=True)
        self.assertNotContains(page, '<span class="chip">Use with care</span>', html=True)
        body = self.client.get(f"/api/v1/products/{product.pk}/check/").json()
        self.assertEqual(body["safety"]["level_label"], "Not suggested")

    def test_a_pregnant_user_still_reads_not_suggested(self):
        product = make_product(name="Testbrand Spot Cream", inci_raw="Aqua, Mercury, Hydroquinone, Glycerin")
        self.client.force_login(make_user(1802))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, pregnancy="yes", plain_text_input="")))
        page = self.client.get(reverse("product_check", args=[product.pk]))
        self.assertContains(page, '<span class="chip">Not suggested</span>', html=True)


class GenericNamesOnlyTest(SimpleTestCase):
    def test_every_brand_is_marked_in_one_place(self):
        self.assertEqual(set(rx_only.RX_BRAND_TERMS), BRANDS)
        keys = {rx_only.term_key(t) for t in rx_only.RX_ONLY_TERMS}
        self.assertTrue(BRANDS <= keys)
        self.assertEqual(rx_only.RX_GENERIC_TERMS, keys - BRANDS)

    def test_a_paste_is_scanned_for_generic_names_only(self):
        for brand in ("Retin-A", "Retin A", "Retino-A", "Accutane", "Roaccutane", "Melacare", "Tri-Luma", "Tri Luma", "Betnovate"):
            self.assertEqual(rx_only.rx_terms_in(f"Aqua, {brand} cream", brands=False), [], brand)
            self.assertTrue(rx_only.rx_terms_in(f"apply {brand} at night"), brand)       # a doctor's step still counts it

    def test_each_removed_brand_keeps_its_generics(self):
        # Retin-A / Retino-A: tretinoin. Accutane / Roaccutane: isotretinoin. Melacare and Tri-Luma: hydroquinone 4 %,
        # tretinoin 0.05 %, fluocinolone acetonide 0.01 % (as printed on the packs).
        for generics in (["tretinoin"], ["isotretinoin"], ["hydroquinone", "tretinoin", "fluocinolone"]):
            self.assertEqual(rx_only.rx_terms_in(", ".join(generics), brands=False), generics)

    def test_no_brand_is_a_paste_safety_term(self):
        terms = {row[0] for row in safety_seed.restricted_rows()}
        self.assertEqual(terms & BRANDS, set())


class GenericNamesDataTest(SeededTestCase):
    def test_no_brand_row_is_left_in_the_database(self):
        self.assertFalse(SafetySubstance.objects.filter(term__in=BRANDS).exists())

    def test_a_pasted_brand_name_finds_no_medicine(self):
        # Expectation changed in Sprint 12 (OD-2, owner decision N-19a): a brand pasted alone ("Accutane", "Melacare cream",
        # "Tri-Luma") now shows the medicine it contains (skin.tests.test_od2). Inside a list or with other words, a brand
        # still finds nothing (N-18c), which is what this test keeps.
        cache.clear()
        with translation.override("en"):
            for text in ("Aqua, Retin-A, Glycerin", "Accutane, Glycerin", "Melacare cream with aloe vera", "Water Tri-Luma"):
                result = service.check(service.profile_for_text(text), None)
                self.assertFalse([f for f in result["safety"]["findings"] if f["code"] == "restricted_rx"], text)
            result = service.check(service.profile_for_text("Aqua, Tretinoin, Glycerin"), None)
        self.assertEqual(result["safety"]["level_label"], "Caution: medicine")


class DashboardConsentTest(SimpleTestCase):
    def test_the_new_version_keeps_the_same_meaning(self):
        self.assertEqual(views.DASHBOARD_CONSENT_VERSION, "2026-12-5d")
        self.assertIn("2026-12-5d", anonymise.KEEP_CONSENT_VERSIONS)
        self.assertIn("2026-12-3d", anonymise.KEEP_CONSENT_VERSIONS)       # profiles that agreed to the old text keep it
        self.assertNotIn("2026-12-5d", anonymise.SCAN_KEEP_CONSENT_VERSIONS)  # the box names no camera numbers

    def test_the_wording(self):
        html = (APP / "templates" / "dashboards" / "dashboard.html").read_text(encoding="utf-8")
        self.assertNotIn("traced back", html)
        self.assertIn("that copy is not linked to me, so it stays", html)
        self.assertIn("it isn't linked to you, so it can't be found and removed later", html)


class PlannerEstimateLabelTest(SeededTestCase):
    def test_the_research_range_is_labelled(self):
        from fashion import services
        from fashion.tests.test_fa9 import _profile, _user
        user = _user(email="od1@example.com", phone="01700001801")
        with translation.override("en"):
            data = services.planner(_profile(user), "winter")
        for entry in data["capsule"] + data["next_items"]:
            self.assertTrue(entry["price_text"].startswith("older research estimate: "), entry["price_text"])
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("fashion_planner") + "?season=winter"), "older research estimate")


@unittest.skipUnless((APP.parent / "render.yaml").exists(), "render.yaml is outside app/ (not mounted in the container; CI has it)")
class RenderYamlTest(SimpleTestCase):
    def test_the_key_fallbacks_are_a_dashboard_secret(self):
        text = (APP.parent / "render.yaml").read_text(encoding="utf-8")
        block = re.search(r"- key: DJANGO_SECRET_KEY_FALLBACKS\n((?:[ \t]+[\w#].*\n)+)", text)
        self.assertIsNotNone(block)
        self.assertIn("sync: false", block.group(1))
        self.assertIn("LAUNCH_CHECKLIST", text)
