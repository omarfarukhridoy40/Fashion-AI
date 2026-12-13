"""
IC-8 / IC-8c review follow-up (12 Dec 2026). Healthcare-reviewer findings H1-H4, M5-M10, L11-L13 and the red-flag banner
under N-15; django-reviewer findings D1-D6. Written before the fixes (tests first).

Regulatory facts checked on EUR-Lex (12 Dec 2026): Reg 1004/2014 Art 2-3 (from 16 April 2015; entry 12a lists the sodium and
potassium salts of propyl- and butylparaben); Reg 2019/1966 Art 3 (Article 1, the salicylic acid change, applies from 1 May
2020; Annex III 98 "not to be used in preparations for children under 3 years of age"); Reg 1223/2009 Art 40 (applies from
11 July 2013) and Annex V entries 39 (MCI/MI, rinse-off only), 56 (IPBC) and 57 (MI, rinse-off only).
"""

import importlib

from django.apps import apps as django_apps
from django.contrib import admin
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import RequestFactory
from django.utils import translation

from doctor.tests.helpers import make_user
from skin import logic
from skin.ingredient_data import categories as category_seed
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.match import match_label
from skin.models import BannedProduct, ChildSafetyRule, ProductCategory, SafetySubstance

from .helpers import SeededTestCase
from .test_ic8c import problems
from .test_ic_addendum import product_facts

MIGRATION = "skin.migrations.0040_ic8_review_follow_up"
MERCURY = ("Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin "
           "discolouration and scarring, and harm an unborn baby.")
STEROID = ("A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time "
           "on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne "
           "and marks. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly after "
           "long use can cause a flare.")
NO_LIST_WHITENING = ("We found no ingredient list for this whitening or beauty cream. BSTI has found mercury and hydroquinone "
                     "above the legal limits in some whitening creams sold here, and these are rarely printed on labels. Mercury "
                     "can damage the kidneys and nerves. If you use it, buy from a trusted seller and look for the list on the pack.")


def check(text, name="Fakeco Thing", category="", user=None, for_baby=False):
    product = product_facts(name, category) if category else None
    return engine.check(match_label(text, service.knowledge(), product), user, service.tables(), for_baby=for_baby)


def findings(found, code=None):
    return [f for f in found["safety"]["findings"] if code is None or f["code"] == code]


def rendered(text, name="Fakeco Thing", category="", user=None):
    product = product_facts(name, category) if category else None
    return service.check(match_label(text, service.knowledge(), product), user)


class HealthcareTextsTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_h1_a_known_regulator_list_substance_is_named(self):
        found = rendered("Aqua, Mercury, Glycerin", user={"concerns": []})
        reason = [r for r in found["personal"]["reasons"] if r["code"] == "banned"][0]
        self.assertEqual(reason["text"], "It contains mercury (see the safety notes). You may prefer another product.")
        self.assertEqual(found["personal"]["verdict"], "not_for_you")         # key unchanged
        # Expectation changed with a reason: owner decision N-18b (OD-1, Sprint 11): a mercury finding reads "Not suggested".
        self.assertEqual(found["personal"]["verdict_label"], "Not suggested")

    def test_h1_a_bsti_named_product_with_no_substance_keeps_the_regulator_list_text(self):
        found = rendered("", name="Chandni Whitening Cream", category="whitening_cream", user={"concerns": []})
        reason = [r for r in found["personal"]["reasons"] if r["code"] == "banned"][0]
        self.assertEqual(reason["text"], "It includes something on a regulator's list (see the safety notes).")

    def test_h2_mercury_reason(self):
        self.assertEqual(safety_seed.BANNED[0][2], MERCURY)
        self.assertEqual(set(SafetySubstance.objects.filter(term__in=["mercury", "calomel"]).values_list("reason", flat=True)), {MERCURY})

    def test_h3_no_list_whitening(self):
        self.assertEqual(engine.NO_LIST_WHITENING, NO_LIST_WHITENING)
        found = rendered("", name="Fakeco Whitening Cream", category="whitening_cream", user={"concerns": []})
        self.assertEqual(found["safety"]["headline"], NO_LIST_WHITENING)
        self.assertIn(NO_LIST_WHITENING, [r["text"] for r in found["personal"]["reasons"]])

    def test_h4_steroid_reason(self):
        # IC-9 (owner decision N-16, both sides; 12 Dec 2026): what it does fast comes first; the H4 text follows unchanged.
        reason = SafetySubstance.objects.get(level="restricted", term="clobetasol").reason
        # IC-9 healthcare review H4 and L8 (12 Dec 2026, migration 0045): text changed by review (long use on the face and near
        # the eyes; how to stop). The H4 core (stretch marks, blood vessels, the ring-shaped rash) stays.
        self.assertEqual(reason, safety_seed._STEROID[0])
        self.assertTrue(reason.startswith("A steroid medicine: it calms itch and redness, usually within days. If"))
        for part in ("thin the skin (with stretch marks and visible blood vessels)", "On an itchy ring-shaped rash it can hide a "
                     "fungal infection and let it spread.", "Stopping suddenly after long use can cause a flare"):
            self.assertIn(part, reason)

    def test_m10_hydroquinone_reason(self):
        reason = SafetySubstance.objects.get(level="restricted", term="hydroquinone").reason
        self.assertTrue(reason.startswith("A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. "
                                          "Used for months, at high strength or mixed into other creams,"), reason)
        self.assertIn("blue-black darkening (ochronosis)", reason)
        self.assertTrue(reason.endswith("Not suggested in pregnancy."))
        # Other medicines keep the plain medicine reason.
        self.assertEqual(SafetySubstance.objects.get(level="restricted", term="tretinoin").reason, safety_seed._RX_REASON[0])

    def test_m9_pregnancy_note(self):
        found = check("Aqua, Retinol", category="moisturiser")
        note = findings(found, "gtk_pregnancy")[0]
        self.assertEqual(note["text"], "%(names)s: this app doesn't suggest it during pregnancy or breastfeeding. This matters if "
                                       "you are pregnant or breastfeeding.")

    def test_l13_no_pregnancy_note_on_a_baby_product(self):
        self.assertTrue(findings(check("Aqua, Retinol", category="moisturiser"), "gtk_pregnancy"))
        self.assertFalse(findings(check("Aqua, Retinol", name="Fakeco Baby Lotion", category="baby"), "gtk_pregnancy"))
        self.assertFalse(findings(check("Aqua, Retinol", for_baby=True), "gtk_pregnancy"))

    def test_l11_mercury_says_where_and_since_correctly(self):
        text = [f["text"] for f in rendered("Aqua, Mercury")["safety"]["findings"] if f["code"] == "banned_substance"][0]
        self.assertIn("which is not allowed in cosmetics in the EU, and above 1 ppm under the Minamata Convention since 2020.", text)

    def test_l11_an_old_annex_ii_ban_does_not_claim_a_recent_year(self):
        # Hexachlorophene's source is the 2009 regulation itself, not the date its ban started: no "since".
        text = [f["text"] for f in rendered("Aqua, Hexachlorophene")["safety"]["findings"] if f["code"] == "banned_substance"][0]
        self.assertIn("which is not allowed in cosmetics in the EU.", text)
        self.assertNotIn("since", text)
        lilial = [f["text"] for f in rendered("Aqua, Butylphenyl Methylpropional")["safety"]["findings"]
                  if f["code"] == "banned_substance"][0]
        self.assertIn("not allowed in cosmetics in the EU since 2022", lilial)

    def test_l12_bsti_2022_bangla_says_named(self):
        reasons = set(BannedProduct.objects.filter(source_date="2022-07-13").values_list("reason_bn", flat=True))
        # OD-3 follow-up (13 Dec 2026): the notice names hydroquinone for two of its 17 products only, so the rows now have
        # two reasons (mercury; mercury and hydroquinone; test_od3.ReasonTest). Was one. Each still says "named".
        self.assertEqual(len(reasons), 2)
        for reason in reasons:
            self.assertNotIn("নিষিদ্ধ", reason)
            self.assertIn("নাম প্রকাশ", reason)

    def test_the_new_texts_read_calmly(self):
        for text in (MERCURY, STEROID, NO_LIST_WHITENING, safety_seed._HYDROQUINONE[0]):
            self.assertEqual(problems(text), [], text)


class ChildRulesReviewTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_m5_dates_and_sources(self):
        rules = {r.code: r for r in ChildSafetyRule.objects.all()}
        self.assertEqual(rules["under3_parabens"].source_date.isoformat(), "2015-04-16")
        self.assertEqual(rules["under3_ipbc"].source_date.isoformat(), "2013-07-11")
        self.assertEqual(rules["under3_salicylic_acid"].source_name,
                         "EU Regulation 1223/2009, Annex V entry 3 and Annex III entry 98 (as amended by 2019/1966)")
        # Verified on EUR-Lex: Reg 2019/1966 Art 3, Article 1 applies from 1 May 2020 (decided differently from the
        # reviewer's 11 Jul 2013: the under-3 rule for salicylic acid itself, without the shampoo exception, is from 2020).
        self.assertEqual(rules["under3_salicylic_acid"].source_date.isoformat(), "2020-05-01")

    def test_m6_potassium_parabens(self):
        for name in ("Potassium Propylparaben", "Potassium Butylparaben"):
            self.assertTrue(findings(check(f"Aqua, {name}", name="Fakeco Baby Lotion", category="baby"), "under3_parabens"), name)

    def test_m7_baby_shampoo_is_rinse_off_for_the_leave_on_rules(self):
        self.assertFalse(findings(check("Aqua, Methylisothiazolinone", name="Fakeco Baby Shampoo", category="baby"), "leave_on"))
        self.assertTrue(findings(check("Aqua, Methylisothiazolinone", name="Fakeco Baby Lotion", category="baby"), "leave_on"))
        for name in ("Fakeco Baby Wash", "Fakeco Baby Bath", "Fakeco Baby Soap", "ফেকো বেবি শ্যাম্পু", "ফেকো বেবি সাবান"):
            self.assertFalse(findings(check("Aqua, Methylisothiazolinone", name=name, category="baby"), "leave_on"), name)

    def test_m7_rinse_off_words_are_data(self):
        self.assertIn("shampoo", ProductCategory.objects.get(key="baby").rinse_off_words)
        moisturiser = ProductCategory.objects.get(key="moisturiser")
        self.assertTrue(findings(check("Aqua, Methylisothiazolinone", name="Fakeco Body Wash Lotion", category="moisturiser"), "leave_on"))
        moisturiser.rinse_off_words = ["wash"]
        moisturiser.save()
        self.assertFalse(findings(check("Aqua, Methylisothiazolinone", name="Fakeco Body Wash Lotion", category="moisturiser"), "leave_on"))

    def test_m7_children_rule_exceptions_in_a_rinse_off_baby_product(self):
        shampoo = check("Aqua, Propylparaben, Iodopropynyl Butylcarbamate", name="Fakeco Baby Shampoo", category="baby")
        self.assertFalse(findings(shampoo, "under3_parabens"))              # the paraben rule is about leave-on products
        # Expectation changed with a reason: IC-12 (Sprint 11) makes the IPBC rule leave-on only. EU Regulation 1223/2009 Annex V
        # entry 56 excepts bath products, shower gels and shampoo, so a rinse-off baby shampoo no longer gets the note.
        self.assertFalse(findings(shampoo, "under3_ipbc"))

    def test_m8_salicylic_acid_and_ipbc_in_a_leave_on_baby_product_are_a_caution(self):
        found = check("Aqua, Propylparaben, Salicylic Acid, Iodopropynyl Butylcarbamate", name="Fakeco Baby Lotion", category="baby")
        levels = {f["code"]: f["level"] for f in findings(found)}
        self.assertEqual((levels["under3_salicylic_acid"], levels["under3_ipbc"], levels["under3_parabens"]),
                         ("restricted", "restricted", "good_to_know"))
        self.assertEqual(found["safety"]["level"], "restricted")
        self.assertEqual(service.safety_label(found["safety"]["level"], found["safety"]["findings"]), "Caution")
        self.assertEqual(check("Aqua, Propylparaben", name="Fakeco Baby Lotion", category="baby")["safety"]["level"], "good_to_know")

    def test_m8_a_paste_for_a_baby_keeps_the_note_level(self):
        # A paste has no category or name: leave-on or rinse-off is not known, so the rule is a note (like the MI paste note).
        found = check("Aqua, Salicylic Acid", for_baby=True)
        self.assertEqual([f["level"] for f in findings(found, "under3_salicylic_acid")], ["good_to_know"])

    def test_m8_ipbc_text(self):
        rule = ChildSafetyRule.objects.get(code="under3_ipbc")
        self.assertIn("and not in body lotions or body creams", rule.reason)
        self.assertEqual(problems(rule.reason), [])


class RedFlagBannerTest(SeededTestCase):
    """Owner decision N-15: the red-flag banner says what can happen; first-aid specificity kept; the emergency line stays."""

    def test_the_new_texts(self):
        self.assertEqual(logic.RED_FLAG_ADVICE["infection"],
                         "It's worth seeing a doctor soon. Products put on open, bleeding or oozing skin can sting and slow healing.")
        self.assertIn("stopping it suddenly can cause a flare", logic.RED_FLAG_ADVICE["prescription"])
        self.assertTrue(logic.RED_FLAG_ADVICE["fungal"].endswith("A doctor can check what the rash is."))
        self.assertTrue(logic.RED_FLAG_ADVICE["mole_or_sore"].startswith("A mole that is new, itching, bleeding or changing"))
        self.assertIn("3 to 4 weeks", logic.RED_FLAG_ADVICE["mole_or_sore"])
        self.assertTrue(logic.RED_FLAG_ADVICE["mole_or_sore"].endswith("and can make it harder for a doctor to judge."))
        self.assertEqual(logic.RED_FLAG_NEXT_GOAL, "It's worth seeing a dermatologist first. After that, redo the analysis to get "
                                                   "steps that fit their advice.")

    def test_no_commands_in_the_banner(self):
        for text in [*logic.RED_FLAG_ADVICE.values(), logic.RED_FLAG_NEXT_GOAL, logic.RED_FLAG_INTRO, logic.SWOLLEN_FACE_ADVICE]:
            self.assertEqual(problems(text), [], text)
            self.assertNotIn("don't", text.replace("’", "'").casefold(), text)

    def test_bangla_drafts_exist(self):
        with translation.override("bn"):
            for text in [logic.RED_FLAG_ADVICE[k] for k in ("infection", "prescription", "fungal", "mole_or_sore")] + [logic.RED_FLAG_NEXT_GOAL]:
                self.assertNotEqual(translation.gettext(text), text, text)


class ReviewMigrationTest(SeededTestCase):
    def test_the_migration_texts_match_the_seeds(self):
        migration = importlib.import_module(MIGRATION)
        seeded = {(row[2], row[3]) for row in safety_seed.BANNED} | {(row[1], row[2]) for row in safety_seed.restricted_rows()}
        # IC-9 (owner decision N-16, 12 Dec 2026): 0042 rewrites the steroid text this migration wrote; it is the old text there.
        superseded = {(row[1], row[2]) for row in importlib.import_module("skin.migrations.0042_ic9_steroid_content").SAFETY}
        for _level, _term, _old, _old_bn, new, new_bn in migration.SAFETY:
            self.assertIn((new, new_bn), seeded | superseded)
        rules = {row[0]: row for row in category_seed.CHILD_RULES}
        for code, fields in migration.CHILD.items():
            for field, (_old, new) in fields.items():
                index = {"terms": 1, "reason": 2, "reason_bn": 3, "source_name": 4, "source_date": 6}[field]
                value = rules[code][index]
                self.assertEqual(value if field != "terms" else list(value), new, (code, field))
        bsti = {reason_bn for _name, (_reason, reason_bn, _url, _day) in safety_seed.BSTI_PRODUCTS}
        self.assertIn(migration.BSTI_BN[1], bsti)

    def test_the_migration_rewrites_old_texts_keeps_edits_and_reverses(self):
        migration = importlib.import_module(MIGRATION)
        level, term, old, old_bn, new, new_bn = [row for row in migration.SAFETY if row[1] == "hydroquinone"][0]
        SafetySubstance.objects.filter(level=level, term="hydroquinone").update(reason=old, reason_bn=old_bn)
        mercury = [row for row in migration.SAFETY if row[4] == MERCURY][0]
        SafetySubstance.objects.filter(level="banned", term="calomel").update(reason=mercury[2], reason_bn=mercury[3])
        SafetySubstance.objects.filter(level="banned", term="mercury").update(reason="An admin's own text.")
        ChildSafetyRule.objects.filter(code="under3_ipbc").update(reason=migration.CHILD["under3_ipbc"]["reason"][0],
                                                                  source_date=migration.CHILD["under3_ipbc"]["source_date"][0])
        migration.forwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.filter(level=level, term="hydroquinone").values_list("reason", "reason_bn").get(),
                         (new, new_bn))
        self.assertEqual(SafetySubstance.objects.get(level="banned", term="calomel").reason, MERCURY)
        self.assertEqual(SafetySubstance.objects.get(level="banned", term="mercury").reason, "An admin's own text.")
        ipbc = ChildSafetyRule.objects.get(code="under3_ipbc")
        self.assertIn("body creams", ipbc.reason)
        self.assertEqual(ipbc.source_date.isoformat(), "2013-07-11")
        migration.backwards(django_apps, None)
        self.assertEqual(SafetySubstance.objects.get(level=level, term="hydroquinone").reason, old)
        self.assertEqual(SafetySubstance.objects.get(level="banned", term="calomel").reason, mercury[2])
        self.assertEqual(ChildSafetyRule.objects.get(code="under3_ipbc").reason, migration.CHILD["under3_ipbc"]["reason"][0])


class DjangoReviewTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.model_admin = admin.site._registry[ProductCategory]
        self.request = RequestFactory().get("/admin/")
        user = make_user(793)
        user.is_staff = user.is_superuser = True
        user.save()
        self.request.user = user

    def test_d1_key_is_read_only_on_existing_rows(self):
        self.assertIn("key", self.model_admin.get_readonly_fields(self.request, ProductCategory.objects.get(key="serum")))
        self.assertNotIn("key", self.model_admin.get_readonly_fields(self.request, None))

    def test_d1_other_cannot_be_deleted(self):
        self.assertFalse(self.model_admin.has_delete_permission(self.request, ProductCategory.objects.get(key="other")))
        self.assertTrue(self.model_admin.has_delete_permission(self.request, ProductCategory.objects.get(key="serum")))
        ProductCategory.objects.create(key="nail", name_en="Nail care", application="leave_on")
        self.model_admin.delete_queryset(self.request, ProductCategory.objects.filter(key__in=["other", "nail"]))
        self.assertTrue(ProductCategory.objects.filter(key="other").exists())
        self.assertFalse(ProductCategory.objects.filter(key="nail").exists())

    def test_d2_no_children_line_without_active_rules(self):
        profile = match_label("Aqua, Glycerin", service.knowledge(), product_facts("Fakeco Baby Cream", "baby"))
        self.assertTrue(service.check(profile, None)["under_3_note"])
        for rule in ChildSafetyRule.objects.all():
            rule.is_active = False
            rule.save()
        found = service.check(profile, None)
        self.assertEqual((found["under_3"], found["under_3_note"]), (False, ""))

    def test_d3_api_for_baby_accepts_only_bools_and_a_closed_set_of_strings(self):
        def post(value):
            return self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Propylparaben", "for_baby": value},
                                    content_type="application/json")
        for value in (True, " TRUE ", "yes", "On", "1"):
            response = post(value)
            self.assertEqual((response.status_code, response.json()["under_3"]), (200, True), value)
        for value in (False, "false", "no", "OFF", "0", None):
            response = post(value)
            self.assertEqual((response.status_code, response.json()["under_3"]), (200, False), value)
        for value in ("maybe", 1, 0, [], {}, "", "tru"):
            self.assertEqual(post(value).status_code, 400, value)

    def test_d4_a_research_group_may_not_shadow_another_row(self):
        for groups in (["serum"], ["face wash"], ["Face  Wash"], ["makeup base:*"], ["Makeup Base: *"]):
            row = ProductCategory(key="newcat", name_en="New", application="leave_on", research_groups=groups)
            with self.assertRaises(ValidationError, msg=groups):
                row.full_clean()
        ProductCategory(key="newcat", name_en="New", application="leave_on", research_groups=["nail polish", "newcat"]).full_clean()

    def test_d5_a_prefix_group_ends_with_a_separator(self):
        with self.assertRaises(ValidationError):
            ProductCategory(key="newcat", name_en="New", application="leave_on", research_groups=["nail*"]).full_clean()
        ProductCategory(key="newcat", name_en="New", application="leave_on", research_groups=["nail care:*"]).full_clean()

    def test_d4_d5_every_seed_row_is_valid(self):
        for row in ProductCategory.objects.all():
            row.full_clean()

    def test_rinse_off_words_must_be_a_list_of_names(self):
        with self.assertRaises(ValidationError):
            ProductCategory(key="newcat", name_en="New", application="leave_on", rinse_off_words="shampoo").full_clean()
