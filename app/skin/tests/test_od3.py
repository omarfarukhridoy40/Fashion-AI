"""
OD-3 (Sprint 12, owner decision N-19b): a product a BSTI notice names for mercury reads "Not suggested", like any mercury
finding (N-18b), as the safety label and as the personal label, signed in or out. BannedProduct.substance links the substance
the notice names (admin-editable). Other BSTI-named products stay "Caution". The exact full-name match rule stays.

Each notice's own text, checked 12 Dec 2026: 13 July 2022 (TBS News: 17 products, all for mercury, two also for hydroquinone)
and 4 August 2026 (UNB: 8 creams, all for mercury above the BDS 1382 limit). So all 25 seeded rows are linked to mercury.
"""

import datetime
import importlib

from django.apps import apps as django_apps
from django.contrib import admin
from django.core.cache import cache
from django.test import RequestFactory
from django.urls import reverse
from django.utils import translation

from doctor.tests.helpers import make_user
from skin.ingredient_data import safety as safety_seed
from skin.ingredients import service
from skin.ingredients.parse import norm
from skin.models import BannedProduct, SafetySubstance

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_red_flag import BASE

NOTICE_2022 = datetime.date(2022, 7, 13)
NOTICE_2026 = datetime.date(2026, 8, 4)


def paste(text, lang="en"):
    with translation.override(lang):
        return service.check(service.profile_for_text(text), None)


def other_product(name, substance=None):
    return BannedProduct.objects.create(name=name, regulator="BSTI", reason="Named by a regulator (test row).",
                                        source_url="https://example.com/notice", source_date=datetime.date(2026, 1, 1),
                                        substance=substance)


class DataTest(SeededTestCase):
    def test_every_seeded_notice_names_mercury(self):
        self.assertEqual(safety_seed.BSTI_SUBSTANCE, {NOTICE_2022: "mercury", NOTICE_2026: "mercury"})
        self.assertEqual({notice[3] for _, notice in safety_seed.BSTI_PRODUCTS}, set(safety_seed.BSTI_SUBSTANCE))
        self.assertEqual(BannedProduct.objects.count(), 25)
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        self.assertTrue(mercury.not_suggested)
        self.assertEqual(BannedProduct.objects.filter(substance=mercury).count(), 25)

    def test_the_seed_keeps_an_admin_change(self):
        row = BannedProduct.objects.get(name="Goree Whitening Cream")
        row.substance = None
        row.save()
        from skin.models import Ingredient
        safety_seed.load_safety(SafetySubstance, BannedProduct, Ingredient)
        self.assertIsNone(BannedProduct.objects.get(pk=row.pk).substance)

    def test_the_admin_can_edit_the_link(self):
        request = RequestFactory().get("/")
        request.user = make_user(1901)
        request.user.is_staff = request.user.is_superuser = True
        model_admin = admin.site._registry[BannedProduct]
        self.assertIn("substance", model_admin.get_form(request).base_fields)
        self.assertIn("substance", model_admin.list_display)


class LabelTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_a_pasted_mercury_product_reads_not_suggested(self):
        for name in ("Goree Whitening Cream", "Navia Beauty Cream", "  chandni whitening cream. "):
            result = paste(name)
            self.assertIn("banned_product", [f["code"] for f in result["safety"]["findings"]], name)
            self.assertEqual(result["safety"]["level_label"], "Not suggested", name)
            self.assertIsNone(result["personal"])
        self.assertEqual(paste("Goree Whitening Cream", "bn")["safety"]["level_label"], paste("Aqua, Mercury", "bn")["safety"]["level_label"])

    def test_the_full_name_rule_stays(self):
        for text in ("Goree", "Aqua, Goree Whitening Cream, Glycerin", "Goree Whitening Cream and Navia Beauty Cream"):
            result = paste(text)
            self.assertNotIn("banned_product", [f["code"] for f in result["safety"]["findings"]], text)
            self.assertNotEqual(result["safety"]["level_label"], "Not suggested", text)

    def test_a_product_named_for_something_else_stays_caution(self):
        other_product("Testbrand Old Cream")
        hydroquinone = SafetySubstance.objects.filter(not_suggested=False, level="restricted", term="hydroquinone").first()
        self.assertIsNotNone(hydroquinone)
        other_product("Testbrand Spot Cream", substance=hydroquinone)
        cache.clear()
        for name in ("Testbrand Old Cream", "Testbrand Spot Cream"):
            result = paste(name)
            self.assertIn("banned_product", [f["code"] for f in result["safety"]["findings"]], name)
            self.assertEqual(result["safety"]["level_label"], "Caution", name)

    def test_an_inactive_substance_row_does_not_count(self):
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        mercury.is_active = False
        mercury.save()
        cache.clear()
        self.assertEqual(paste("Goree Whitening Cream")["safety"]["level_label"], "Caution")

    def test_the_product_page_signed_out_and_in(self):
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="Aqua, Glycerin", source_kind="manufacturer")
        url = reverse("product_check", args=[product.pk])
        self.assertContains(self.client.get(url), 'data-testid="ic-level">Not suggested<')
        self.client.force_login(make_user(1902))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(url)
        self.assertContains(page, 'data-testid="ic-level">Not suggested<')
        self.assertContains(page, '<span class="chip">Not suggested</span>', html=True)
        self.assertNotContains(page, '<span class="chip">Use with care</span>', html=True)
        body = self.client.get(f"/api/v1/products/{product.pk}/check/").json()
        self.assertEqual(body["safety"]["level_label"], "Not suggested")

    def test_signed_in_a_product_named_for_something_else_reads_use_with_care(self):
        other_product("Testbrand Old Cream")
        product = make_product(brand="Testbrand", name="Old Cream", variant="", inci_raw="Aqua, Glycerin", source_kind="manufacturer")
        self.client.force_login(make_user(1903))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(reverse("product_check", args=[product.pk]))
        self.assertContains(page, 'data-testid="ic-level">Caution<')
        self.assertContains(page, '<span class="chip">Use with care</span>', html=True)


# OD-3 follow-up (the healthcare-reviewer question, 13 Dec 2026). The 13 July 2022 notice, as TBS News reported it, gives a
# mercury figure for all 17 products and a hydroquinone figure (over the 5 ppm limit) for two only: Aneeza Gold Whitening
# Cream (30.25 ppm) and Gold Whitening Cream (8.20 ppm). The reason said "mercury and hydroquinone" on all 17. Each row's
# reason now names only what its own notice names.
REASON_MIGRATION = "skin.migrations.0053_od3_bsti_2022_reasons"
HYDROQUINONE_2022 = {"Aneeza Gold Whitening Cream", "Gold Whitening Cream"}
ADMIN_EN, ADMIN_BN = "An admin's own text.", "অ্যাডমিনের নিজের লেখা।"


def says_hydroquinone(reason, reason_bn):
    return "hydroquinone" in reason.casefold(), "হাইড্রোকুইনোন" in reason_bn


def banned_finding(name, lang="en"):
    return [f for f in paste(name, lang)["safety"]["findings"] if f["code"] == "banned_product"][0]


class ReasonTest(SeededTestCase):
    def assert_each_names_only_its_notice(self, rows):
        rows = list(rows)
        self.assertEqual(len(rows), 17)
        self.assertTrue(HYDROQUINONE_2022 <= {name for name, *_ in rows})
        for name, reason, reason_bn in rows:
            self.assertIn("mercury", reason.casefold(), name)
            self.assertIn("পারদ", reason_bn, name)
            named = name in HYDROQUINONE_2022
            self.assertEqual(says_hydroquinone(reason, reason_bn), (named, named), name)

    def test_each_2022_seed_row_names_only_what_its_notice_names(self):
        self.assert_each_names_only_its_notice((name, notice[0], notice[1]) for name, notice in safety_seed.BSTI_PRODUCTS
                                               if notice[3] == NOTICE_2022)

    def test_each_loaded_2022_row_names_only_what_its_notice_names(self):
        self.assert_each_names_only_its_notice(BannedProduct.objects.filter(source_date=NOTICE_2022)
                                               .values_list("name", "reason", "reason_bn"))

    def test_the_finding_says_hydroquinone_only_for_the_two(self):
        cache.clear()
        for name in ("Goree Whitening Cream", "Due Cream", "Chinese Dr Rashel Night Cream", *sorted(HYDROQUINONE_2022)):
            named = name in HYDROQUINONE_2022
            english, bangla = banned_finding(name)["text"], banned_finding(name, "bn")["text"]
            self.assertIn("mercury", english, name)
            self.assertIn("পারদ", bangla, name)
            self.assertEqual(says_hydroquinone(english, bangla), (named, named), name)

    def test_the_2026_notice_is_unchanged(self):
        reasons = set(BannedProduct.objects.filter(source_date=NOTICE_2026).values_list("reason", "reason_bn"))
        self.assertEqual(reasons, {("Named by BSTI on 4 August 2026 for mercury above the BDS 1382 limit.",
                                    "বিএসটিআই ৪ আগস্ট ২০২৬ তারিখে বিডিএস ১৩৮২ সীমার বেশি পারদ পাওয়ায় সতর্ক করেছে।")})


class ReasonMigrationTest(SeededTestCase):
    def texts(self):
        return {name: (reason, reason_bn) for name, reason, reason_bn
                in BannedProduct.objects.filter(source_date=NOTICE_2022).values_list("name", "reason", "reason_bn")}

    def test_the_migration_matches_the_seed(self):
        migration = importlib.import_module(REASON_MIGRATION)
        notices = [(name, notice) for name, notice in safety_seed.BSTI_PRODUCTS if notice[3] == NOTICE_2022]
        # The old text was right for the two hydroquinone rows, so it stays there; the other fifteen get the mercury text.
        self.assertEqual({(notice[0], notice[1]) for name, notice in notices if name in HYDROQUINONE_2022}, {migration.OLD})
        self.assertEqual({(notice[0], notice[1]) for name, notice in notices if name not in HYDROQUINONE_2022}, {migration.MERCURY_ONLY})
        self.assertEqual(set(migration.MERCURY_ONLY_NORMS), {norm(f" {name}") for name, _ in notices if name not in HYDROQUINONE_2022})
        self.assertEqual(migration.DAY, NOTICE_2022)

    def test_the_migration_rewrites_the_old_text_keeps_edits_and_reverses(self):
        migration = importlib.import_module(REASON_MIGRATION)
        rows = BannedProduct.objects.filter(source_date=NOTICE_2022)
        rows.update(reason=migration.OLD[0], reason_bn=migration.OLD[1])          # a database seeded before this fix
        rows.filter(name="Due Cream").update(reason=ADMIN_EN)
        rows.filter(name="Faiza Cream").update(reason_bn=ADMIN_BN)
        later = set(BannedProduct.objects.filter(source_date=NOTICE_2026).values_list("pk", "reason", "reason_bn"))

        migration.forwards(django_apps, None)
        texts = self.texts()
        for name in HYDROQUINONE_2022:
            self.assertEqual(texts[name], migration.OLD, name)
        self.assertEqual(texts["Goree Whitening Cream"], migration.MERCURY_ONLY)
        self.assertEqual(texts["Due Cream"], (ADMIN_EN, migration.MERCURY_ONLY[1]))
        self.assertEqual(texts["Faiza Cream"], (migration.MERCURY_ONLY[0], ADMIN_BN))
        self.assertEqual(sum(text == migration.MERCURY_ONLY for text in texts.values()), 13)
        self.assertEqual(set(BannedProduct.objects.filter(source_date=NOTICE_2026).values_list("pk", "reason", "reason_bn")), later)

        migration.backwards(django_apps, None)
        texts = self.texts()
        self.assertEqual(sum(text == migration.OLD for text in texts.values()), 15)
        self.assertEqual(texts["Due Cream"], (ADMIN_EN, migration.OLD[1]))
        self.assertEqual(texts["Faiza Cream"], (migration.OLD[0], ADMIN_BN))

        migration.forwards(django_apps, None)
        self.assertEqual(sum(text == migration.MERCURY_ONLY for text in self.texts().values()), 13)


# OD-3 follow-up, bug found by the healthcare review (13 Dec 2026, bug ledger R-103): a pasted BSTI product named for
# mercury gave no pregnancy note, signed in or out, while pasting "Aqua, Mercury" gives both the "good to know" note and the
# personal pregnancy reason. The pregnancy checks read only ingredient hits; a product name adds none. The substance the
# notice names (BannedProduct.substance) now counts when it is active and unsafe in pregnancy.
PREGNANT = {"pregnant": True, "concerns": []}


def pregnancy_texts_of(result):
    note = [f["text"] for f in result["safety"]["findings"] if f["code"] == "gtk_pregnancy"]
    reason = [r["text"] for r in (result["personal"] or {}).get("reasons", []) if r["code"] == "pregnancy"]
    return note, reason


def pregnancy_texts(text, user=None, lang="en"):
    with translation.override(lang):
        return pregnancy_texts_of(service.check(service.profile_for_text(text), user))


def mercury_named():
    """Seeded product names a notice names for mercury: one from each notice and one also named for hydroquinone."""
    names = set(BannedProduct.objects.filter(substance__term="mercury").values_list("name", flat=True))
    picked = {min(names & set(BannedProduct.objects.filter(source_date=day).values_list("name", flat=True)))
              for day in (NOTICE_2022, NOTICE_2026)}
    return sorted(picked | (names & HYDROQUINONE_2022))


class PregnancyTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_signed_out_a_mercury_product_gets_the_pregnancy_note(self):
        self.assertEqual(len(mercury_named()), 4)
        for lang, word in (("en", "pregnancy"), ("bn", "গর্ভাবস্থা")):
            expected, _ = pregnancy_texts("Aqua, Mercury", lang=lang)
            self.assertEqual(len(expected), 1, lang)
            self.assertIn(word, expected[0], lang)            # translated, so a missing Bangla text fails here
            for name in mercury_named():
                self.assertEqual(pregnancy_texts(name, lang=lang), (expected, []), (lang, name))

    def test_signed_in_and_pregnant_a_mercury_product_gets_the_pregnancy_reason(self):
        for lang in ("en", "bn"):
            expected = pregnancy_texts("Aqua, Mercury", PREGNANT, lang)
            self.assertTrue(expected[0] and expected[1], lang)
            for name in mercury_named():
                self.assertEqual(pregnancy_texts(name, PREGNANT, lang), expected, (lang, name))

    def test_the_product_page_check_has_the_pregnancy_note(self):
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="Aqua, Glycerin", source_kind="manufacturer")
        body = self.client.get(f"/api/v1/products/{product.pk}/check/").json()
        self.assertIn("gtk_pregnancy", [f["code"] for f in body["safety"]["findings"]])

    def test_a_named_product_whose_list_also_has_mercury_names_it_once(self):
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="Aqua, Mercury", source_kind="manufacturer")
        result = service.check(service.profile_for_product(product), PREGNANT)
        self.assertIn("banned_product", [f["code"] for f in result["safety"]["findings"]])
        self.assertEqual(pregnancy_texts_of(result), pregnancy_texts("Aqua, Mercury", PREGNANT))

    def test_no_note_when_the_link_is_gone(self):
        name, other = mercury_named()[:2]
        BannedProduct.objects.filter(name=name).update(substance=None)
        cache.clear()
        self.assertEqual(pregnancy_texts(name, PREGNANT), ([], []))
        self.assertTrue(pregnancy_texts(other, PREGNANT)[1])

    def test_no_note_when_the_substance_row_is_inactive(self):
        SafetySubstance.objects.filter(level="banned", term="mercury").update(is_active=False)
        cache.clear()
        for name in mercury_named():
            self.assertEqual(pregnancy_texts(name, PREGNANT), ([], []), name)

    def test_a_substance_safe_in_pregnancy_adds_no_note(self):
        SafetySubstance.objects.filter(level="banned", term="mercury").update(pregnancy_unsafe=False)
        cache.clear()
        for name in mercury_named():
            self.assertEqual(pregnancy_texts(name, PREGNANT), ([], []), name)

    def test_a_product_for_a_baby_gets_no_pregnancy_note(self):          # L13 still holds for a named product
        with translation.override("en"):
            result = service.check(service.profile_for_text(mercury_named()[0]), None, for_baby=True)
        self.assertEqual(pregnancy_texts_of(result)[0], [])

    def test_a_product_named_for_another_substance_unsafe_in_pregnancy_gets_the_note(self):
        hydroquinone = SafetySubstance.objects.get(level="restricted", term="hydroquinone", is_active=True)
        self.assertTrue(hydroquinone.pregnancy_unsafe)
        other_product("Testbrand Spot Cream", substance=hydroquinone)
        cache.clear()
        self.assertEqual(pregnancy_texts("Testbrand Spot Cream", PREGNANT), pregnancy_texts("Aqua, Hydroquinone", PREGNANT))
        self.assertTrue(all(pregnancy_texts("Testbrand Spot Cream", PREGNANT)))


# Owner, 13 Dec 2026 (healthcare review points M1 and M3 of R-103). R-104: in Bangla a safety term with a Bangla name shows
# that name (পারদ, never "mercury") in the findings and reasons. R-105: the product-name path shows the linked substance's
# "what to know" text with that substance's own source, the same text a pasted "Aqua, Mercury" shows (N-16).
def all_texts(text, user=None, lang="en"):
    with translation.override(lang):
        result = service.check(service.profile_for_text(text), user)
    return [f["text"] for f in result["safety"]["findings"]] + [r["text"] for r in (result["personal"] or {}).get("reasons", [])]


def substance_note(text, lang="en"):
    with translation.override(lang):
        found = [f for f in service.check(service.profile_for_text(text), None)["safety"]["findings"]
                 if f["code"] == "banned_product_substance"]
    return found[0] if found else None


class BanglaNameTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_bangla_names_mercury_parod(self):
        for text in ("Aqua, Mercury", "পানি, পারদ", *mercury_named()):
            texts = [t for t in all_texts(text, PREGNANT, "bn") if t]
            self.assertTrue(texts, text)
            self.assertFalse([t for t in texts if "mercury" in t.casefold()], text)
            note, reason = pregnancy_texts(text, PREGNANT, "bn")
            self.assertTrue(note[0].startswith("পারদ:"), text)
            self.assertIn("এতে পারদ আছে", reason[0], text)

    def test_english_still_says_mercury(self):
        note, reason = pregnancy_texts("Goree Whitening Cream", PREGNANT)
        self.assertTrue(note[0].startswith("mercury:"))
        self.assertIn("It has mercury,", reason[0])
        # Code review L1: a reason naming two substances reads as before the names were passed as a list.
        self.assertIn("It has mercury, hydroquinone, which this app doesn't suggest during pregnancy or breastfeeding. Ask your "
                      "doctor before using it.", all_texts("Aqua, Hydroquinone, Mercury", PREGNANT))
        self.assertTrue(any("It contains mercury (see the safety notes)." in t for t in all_texts("Aqua, Mercury", PREGNANT)))


class SubstanceNoteTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_a_named_product_shows_mercurys_what_to_know_text_with_its_source(self):
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        pasted = [t for t in all_texts("Aqua, Mercury") if mercury.reason in t]
        self.assertEqual(len(pasted), 1)                     # the same text a pasted "Aqua, Mercury" shows
        with translation.override("en"):
            findings = service.check(service.profile_for_text("Aqua, Mercury"), None)["safety"]["findings"]
        pasted_source = [f["source_url"] for f in findings if f["code"] == "banned_substance"][0]
        self.assertTrue(pasted_source)
        for name in mercury_named():
            note = substance_note(name)
            self.assertIsNotNone(note, name)
            self.assertEqual(note["text"], mercury.reason, name)
            self.assertEqual((note["source_name"], note["source_date"]), (mercury.source_name, mercury.source_date.isoformat()))
            self.assertEqual(note["source_url"], pasted_source)
            self.assertEqual(substance_note(name, "bn")["text"], mercury.reason_bn, name)
        codes = [f["code"] for f in service.check(service.profile_for_text(mercury_named()[0]), None)["safety"]["findings"]]
        self.assertEqual(codes[:2], ["banned_product", "banned_product_substance"])

    def test_a_named_product_whose_list_prints_mercury_shows_the_text_once(self):
        # Code review L2: the list's own mercury finding already carries the text, so the product-name note is not added.
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="Aqua, Mercury", source_kind="manufacturer")
        for lang, text in (("en", mercury.reason), ("bn", mercury.reason_bn)):
            with translation.override(lang):
                findings = service.check(service.profile_for_product(product), None)["safety"]["findings"]
            codes = [f["code"] for f in findings]
            self.assertIn("banned_product", codes)
            self.assertNotIn("banned_product_substance", codes)
            self.assertEqual(sum(text in f["text"] for f in findings), 1, lang)

    def test_the_label_stays_not_suggested(self):
        with translation.override("en"):
            self.assertEqual(service.check(service.profile_for_text(mercury_named()[0]), None)["safety"]["level_label"], "Not suggested")

    def test_a_catalogue_product_with_no_list_gets_the_note(self):
        mercury = SafetySubstance.objects.get(level="banned", term="mercury")
        product = make_product(brand="Goree", name="Beauty Cream", variant="", inci_raw="", source_kind="manufacturer")
        with translation.override("en"):
            findings = service.check(service.profile_for_product(product), None)["safety"]["findings"]
        self.assertEqual([f["text"] for f in findings if f["code"] == "banned_product_substance"], [mercury.reason])

    def test_no_note_for_a_prescription_or_steroid_link(self):
        # Healthcare review M1 (13 Dec 2026): the note is a banned substance's "what to know" text only. A medicine's text
        # ("A prescription medicine in Bangladesh: if a doctor prescribed it ...", a steroid's "it calms itch and redness")
        # next to a product a regulator named would read as an endorsement.
        name = mercury_named()[0]
        for term in ("hydroquinone", "clobetasol"):
            substance = SafetySubstance.objects.get(term=term)
            self.assertTrue(substance.rx_only, term)
            BannedProduct.objects.filter(name=name).update(substance=substance)
            cache.clear()
            self.assertIsNone(substance_note(name), term)
            texts = " ".join(all_texts(name, PREGNANT))
            self.assertNotIn(substance.reason, texts, term)
            self.assertNotIn("prescribed", texts, term)

    def test_no_note_for_a_substance_with_no_reason(self):
        SafetySubstance.objects.filter(level="banned", term="mercury").update(reason="", reason_bn="")
        cache.clear()
        self.assertIsNone(substance_note(mercury_named()[0]))

    def test_no_note_without_an_active_linked_substance(self):
        name, other = mercury_named()[:2]
        BannedProduct.objects.filter(name=name).update(substance=None)
        cache.clear()
        self.assertIsNone(substance_note(name))
        self.assertIsNotNone(substance_note(other))
        SafetySubstance.objects.filter(level="banned", term="mercury").update(is_active=False)
        cache.clear()
        self.assertIsNone(substance_note(other))
