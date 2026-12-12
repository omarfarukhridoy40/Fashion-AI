"""
IC-8 (docs/design/ingredient-checker.md, "Data refresh, 12 Dec 2026"): the 1,005-product file. Bugs B6 (a list that
starts with "*"), B7 (the US drug-facts layout) and W1 ("lightening" / "lightener"); product categories as data
(ProductCategory); the children's (under 3) rules. Real lists are quoted from docs/data/skincare-products-2026-12-11.csv.
"""

from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation
from hypothesis import given
from hypothesis import strategies as st

from doctor.tests.helpers import make_user
from skin.checker_views import for_baby_value
from skin.db_access import get_product_categories
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.importer import category_for, category_lookup, validate_checker_row
from skin.ingredients.match import match_label
from skin.ingredients.parse import norm, split_label
from skin.models import ChildSafetyRule, ProductCategory

from .helpers import SeededTestCase, with_consent
from .test_ic7 import make_product
from .test_ic_addendum import product_facts
from .test_red_flag import BASE

COS_DE_BAHA_TONER = ("*Aloe Barbadensis Leaf Extract, Propanediol, Niacinamide, 1,2-Hexanediol, Glycerin, Panthenol, Sodium "
                     "Hyaluronte, Glycyrrhiza Glabra (Licorice) Root Extract, Allantoin,*Camellia Sinensis Leaf Extract,*Momordica "
                     "Charantia Fruit Extract,*Sambucus Nigra Flower Extract, *Leontopodium Alpinum Extract.")
PORCELANA_DAY = ("Active Ingredients ... Purpose.Hydroquinone U.S.P. 2% ... Skin Lightener.Octyl Methoxycinnamate 2.5% ... Sun "
                 "Screen.Inactive Ingredients:Water, Mineral Oil, Glyceryl Stearate, Cetyl Alcohol, Isopropyl Palmitate, PEG-100 "
                 "Stearate, Propylene Glycol Emulsifying Wax NF, Stearic Acid, Hydroxyethylcellulose, Disodium EDTA, Sodium "
                 "Metabisulfite, Fragrance, Diazolidinyl Urea, Methylparaben, Propylparaben, BHT, Tocopheryl (Vitamin E) Acetate, "
                 "Beta-Carotene, Magnesium Ascorbyl Phosphate, Citric Acid.")
PORCELANA_NIGHT = ("Active Ingredients ... Purpose.Hydroquinone U.S.P. 2% ... Skin Lightener.Inactive Ingredients: Water, Mineral "
                   "Oil, Glyceryl Stearate, Cetyl Alcohol, Isopropyl Palmitate, PEG-100 Stearate, Propylene Glycol, Emulsifying Wax "
                   "NF, Stearic Acid, Hydroxyethylcellulose, Disodium Edta, Sodium Metabisulfite, Fragrance, Diazolidinyl Urea, "
                   "Persea Gratissima (Avocado) Oil, Methylparaben, Propylparaben, BHT, Magnesium Ascorbyl Phosphate, Tocopheryl "
                   "(Vitamin E) Acetate, Retinyl (Vitamin A) Palmitate, Citric Acid.")
NEUTROGENA_SPF45 = ("Active Ingredients:Avobenzone 3% (sunscreen)Homosalate 10% (sunscreen)Octisalate 5% (sunscreen)Octocrylene 2.8% "
                    "(sunscreen)Oxybenzone 6% (sunscreen)Inactive Ingredients: Behenyl alcohol, BHT, butyloctyl salicylate, caprylyl "
                    "methicone, diethylhexyl 2,6-naphthalate, dimethicone, disodium EDTA, ethylhexyl stearate, ethylhexylglycerin, "
                    "ethylparaben, fragrance, glyceryl stearate, iodopropynyl butylcarbamate, methylparaben, PEG-100 stearate, "
                    "phenoxyethanol, propylparaben, silica, sodium polyacrylate, styrene/acrylates copolymer, trideceth-6, "
                    "trimethylsiloxysilicate, VP/hexadecene copolymer, water, xanthan gum.")


# QA-3 (B7 property): drug-facts actives (no digits, no purpose words), purposes as printed, and plain inactive names.
DRUG_ACTIVES = ["Hydroquinone", "Avobenzone", "Homosalate", "Octisalate", "Octocrylene", "Oxybenzone", "Zinc Oxide",
                "Titanium Dioxide", "Octinoxate", "Octyl Methoxycinnamate", "Ensulizole", "Benzoyl Peroxide", "Salicylic Acid",
                "Colloidal Oatmeal", "Dimethicone", "Allantoin"]
DRUG_PURPOSES = ["(sunscreen)", "(Sun Screen)", "Sunscreen", "Sun Screen", "Skin Lightener", "Skin Protectant", "Purpose"]
DRUG_INACTIVES = ["Water", "Mineral Oil", "Glyceryl Stearate", "Cetyl Alcohol", "Propylene Glycol", "Stearic Acid", "Disodium EDTA",
                  "Fragrance", "Methylparaben", "Propylparaben", "BHT", "Citric Acid", "Xanthan Gum", "Phenoxyethanol"]


def raws(text):
    return [item["raw"] for item in split_label(text)["items"]]


class B6StarListTest(SimpleTestCase):
    def test_b6_a_list_that_starts_with_a_star_is_read(self):
        items = split_label(COS_DE_BAHA_TONER)["items"]
        self.assertEqual(len(items), 13)
        self.assertEqual(items[0]["forms"][0], "aloe barbadensis leaf extract")

    def test_b6_a_footnote_line_is_still_dropped(self):
        self.assertEqual(raws("Water, Glycerin\n*organic"), ["Water", "Glycerin"])
        self.assertEqual(raws("Aqua, Glycerin, Aloe Barbadensis Leaf Juice*\n† Certified organic ingredient"),
                         ["Aqua", "Glycerin", "Aloe Barbadensis Leaf Juice*"])


class B7DrugFactsTest(SimpleTestCase):
    def test_b7_porcelana_day_reads_the_actives_with_their_strength(self):
        items = split_label(PORCELANA_DAY)["items"]
        self.assertEqual([(i["forms"][0], i["strength"]) for i in items[:3]],
                         [("hydroquinone", "2%"), ("octyl methoxycinnamate", "2.5%"), ("water", "")])

    def test_b7_porcelana_night(self):
        items = split_label(PORCELANA_NIGHT)["items"]
        self.assertEqual([(i["forms"][0], i["strength"]) for i in items[:2]], [("hydroquinone", "2%"), ("water", "")])

    def test_b7_neutrogena_reads_five_uv_filters(self):
        items = split_label(NEUTROGENA_SPF45)["items"]
        self.assertEqual([(i["forms"][0], i["strength"]) for i in items[:6]],
                         [("avobenzone", "3%"), ("homosalate", "10%"), ("octisalate", "5%"), ("octocrylene", "2.8%"),
                          ("oxybenzone", "6%"), ("behenyl alcohol", "")])

    def test_b7_a_plain_list_is_unchanged(self):
        self.assertEqual(raws("Aqua, Niacinamide 5%, Glycerin"), ["Aqua", "Niacinamide 5%", "Glycerin"])

    @given(st.lists(st.tuples(st.sampled_from(DRUG_ACTIVES), st.sampled_from(["", " USP", " U.S.P."]),
                              st.from_regex(r"\d{1,3}(\.\d{1,3})?%", fullmatch=True), st.sampled_from([" ... ", " ", ""]),
                              st.sampled_from(DRUG_PURPOSES), st.sampled_from([".", " ", ""])),
                    min_size=1, max_size=5, unique_by=lambda active: active[0]),
           st.sampled_from(["Active Ingredients ... Purpose.", "Active Ingredients:", "Active ingredients Purpose ", "ACTIVE INGREDIENTS: "]),
           st.sampled_from(["Inactive Ingredients:", "Inactive ingredients: ", "INACTIVE INGREDIENTS "]),
           st.lists(st.sampled_from(DRUG_INACTIVES), min_size=1, max_size=8, unique=True))
    def test_b7_any_drug_facts_text_reads_each_active_with_its_strength(self, actives, heading, inactive_heading, inactives):
        # QA-3, ledger B7 (priority): every active with its strength, in order, then the inactive list.
        text = heading
        for name, usp, strength, gap, purpose, end in actives:
            # A purpose word needs a break before the next name ("Sunscreen.Octisalate"); "(sunscreen)" needs none.
            end = end or ("" if purpose.startswith("(") else ".")
            text += f"{name}{usp} {strength}{gap}{purpose}{end}"
        text += f"{inactive_heading}{', '.join(inactives)}."
        items = split_label(text)["items"]
        self.assertEqual([(i["forms"][0], i["strength"]) for i in items[:len(actives)]],
                         [(norm(name), strength) for name, _, strength, *_ in actives], text)
        self.assertEqual([i["raw"] for i in items[len(actives):]], inactives, text)


class B7MatchTest(SeededTestCase):
    def test_b7_porcelana_day_hydroquinone_is_found_in_the_list_and_the_uv_filter_is_read(self):
        profile = match_label(PORCELANA_DAY, service.knowledge(), product_facts("Porcelana Skin Lightening Cream Day Time", "whitening_cream"))
        first, second, third = profile["items"][:3]
        self.assertEqual((first["raw"], first["strength"]), ("Hydroquinone 2%", "2%"))
        self.assertEqual((second["family"], second["strength"]), ("spf", "2.5%"))
        self.assertEqual(third["key"], "aqua")
        self.assertIn("hydroquinone", [h["term"] for h in profile["safety"] if not h.get("in_name")])
        found = engine.safety_check(profile, service.tables())
        self.assertEqual(found["level"], "restricted")

    def test_b7_neutrogena_reads_uv_filters(self):
        profile = match_label(NEUTROGENA_SPF45, service.knowledge())
        self.assertEqual([(i["family"], i["strength"]) for i in profile["items"][:5]],
                         [("spf", "3%"), ("spf", "10%"), ("spf", "5%"), ("spf", "2.8%"), ("spf", "6%")])


class W1WhiteningWordsTest(SimpleTestCase):
    def test_w1_lightening_and_lightener_are_whitening_words(self):
        self.assertIn("lightening", engine.WHITENING_WORDS)
        self.assertIn("lightener", engine.WHITENING_WORDS)
        for name in ("Kozicare Skin Lightening Cream", "Lilac 3X Spot Lightener"):
            profile = {"product": {"name_norm": name.lower(), "category": "moisturiser"}, "has_list": False}
            self.assertTrue(engine._whitening(profile, {}), name)


def lookup():
    return category_lookup(list(get_product_categories()["categories"].values()))


def check(text, category, user=None, for_baby=False):
    return engine.check(match_label(text, service.knowledge(), product_facts("Fakeco Thing", category) if category else None),
                        user, service.tables(), for_baby=for_baby)


def codes(found):
    return [f["code"] for f in found["safety"]["findings"]]


class CategoryTableTest(SeededTestCase):
    def test_every_group_in_the_research_file_has_a_category(self):
        groups = {"moisturiser": "moisturiser", "baby skincare": "baby", "sunscreen": "sunscreen", "face wash": "cleanser",
                  "body lotion": "moisturiser", "serum": "serum", "hair oil": "hair", "fairness/whitening/beauty cream": "whitening_cream",
                  "face mask": "mask", "lip care": "lip_care", "toner": "toner", "cleanser": "cleanser",
                  "makeup base: foundation": "makeup", "makeup base: compact": "makeup", "night cream": "moisturiser",
                  "hair serum": "hair", "makeup base: primer": "makeup", "makeup base: BB/CC cream": "makeup",
                  "Moisturizer": "moisturiser", "beauty_cream": "beauty_cream", "": "other"}
        table = lookup()
        self.assertEqual({group: category_for(group, table) for group in groups}, groups)

    def test_the_seed_rows(self):
        # Expectation changed by IC-12 (Sprint 11, batch 2 spec section 2): ten personal-care categories added; the IC-8
        # rows are unchanged (each set below is the IC-8 set plus the new rows that belong in it).
        rows = get_product_categories()["categories"]
        self.assertEqual({k for k, r in rows.items() if not r["personal_verdict"]}, {"lip_care", "baby", "hair", "makeup", "shampoo", "conditioner", "body_wash", "hand_wash", "deodorant", "powder", "baby_powder", "baby_wash", "nappy_cream", "shaving"})
        self.assertEqual({k for k, r in rows.items() if r["under_3"]}, {"baby", "baby_powder", "baby_wash", "nappy_cream"})
        self.assertEqual({k for k, r in rows.items() if r["whitening"]}, {"whitening_cream", "beauty_cream"})
        self.assertEqual({k for k, r in rows.items() if r["application"] == "rinse_off"},
                         {"cleanser", "soap", "shampoo", "conditioner", "body_wash", "hand_wash", "baby_wash"})
        self.assertEqual({k for k, r in rows.items() if r["application"] == "either"}, {"mask", "other", "shaving"})

    def test_a_new_research_group_is_a_row_not_a_code_change(self):
        row = {"brand": "Fakeco", "product_name": "Fakeco Nail Shine", "category": "nail polish", "sold_at": "Shopone"}
        _, errors, _ = validate_checker_row(row, lookup())
        self.assertTrue(any(e.startswith("category") for e in errors))
        ProductCategory.objects.create(key="nail", name_en="Nail care", application="leave_on", research_groups=["nail polish"])
        clean, errors, _ = validate_checker_row(row, lookup())
        self.assertEqual((errors, clean["category"]), ([], "nail"))

    def test_the_leave_on_rules_read_the_table(self):
        for category in ("baby", "hair", "makeup", "lip_care", "whitening_cream", "moisturiser"):
            found = check("Aqua, Methylisothiazolinone", category)
            self.assertEqual(found["safety"]["level"], "banned", category)
        self.assertNotIn("leave_on", codes(check("Aqua, Methylisothiazolinone", "cleanser")))
        hair = ProductCategory.objects.get(key="hair")
        hair.application = "rinse_off"
        hair.save()             # an admin edit: the content version moves on, so the next check reads it
        self.assertNotIn("leave_on", codes(check("Aqua, Methylisothiazolinone", "hair")))

    def test_a_whitening_category_comes_from_the_table(self):
        found = check("", "whitening_cream", user={"concerns": []})
        self.assertIn("no_list_whitening", [r["code"] for r in found["personal"]["reasons"]])
        self.assertEqual(check("", "serum")["safety"]["headline"], engine.LEVEL_TEXT[engine.NO_LIST])


class PersonalScopeTest(SeededTestCase):
    def test_no_personal_verdict_outside_face_skincare(self):
        for category in ("lip_care", "baby", "hair", "makeup"):
            found = check("Aqua, Glycerin", category, user={"concerns": ["dryness"]})
            self.assertIsNone(found["personal"], category)
            self.assertTrue(found["face_only"], category)
        found = check("Aqua, Glycerin", "moisturiser", user={"concerns": ["dryness"]})
        self.assertIsNotNone(found["personal"])
        self.assertFalse(found["face_only"])

    def test_the_lines_in_english_and_bangla(self):
        profile = match_label("Aqua, Glycerin", service.knowledge(), product_facts("Fakeco Baby Cream", "baby"))
        found = service.check(profile, None)
        self.assertEqual(found["face_only_note"], "Personal fit is worked out for face skincare only.")
        self.assertEqual(found["under_3_note"], "Checked against the EU rules for children under 3.")
        with translation.override("bn"):
            found = service.check(profile, None)
        self.assertNotIn("Personal fit", found["face_only_note"])
        self.assertNotIn("Checked against", found["under_3_note"])
        self.assertTrue(found["face_only_note"] and found["under_3_note"])
        lip = service.check(match_label("Aqua, Glycerin", service.knowledge(), product_facts("Fakeco Lip Balm", "lip_care")), None)
        self.assertEqual((lip["face_only"], lip["under_3"], lip["under_3_note"]), (True, False, ""))


class ChildRulesTest(SeededTestCase):
    def test_the_rules_have_a_source_and_a_date_and_no_triclosan(self):
        rules = ChildSafetyRule.objects.all()
        # IC-12 (Sprint 11): the talc rule (EU Annex III 59) is added; the IC-8 rules are unchanged.
        self.assertEqual({r.code for r in rules}, {"under3_parabens", "under3_salicylic_acid", "under3_ipbc", "under3_talc"})
        for rule in rules:
            self.assertTrue(rule.source_url.startswith("https://eur-lex.europa.eu/") and rule.source_date and rule.source_name, rule.code)
        self.assertFalse(any("triclosan" in t for r in rules for t in r.terms))

    def test_parabens_note_on_a_baby_product(self):
        found = check("Aqua, Paraffinum Liquidum, Propylparaben, Methylparaben", "baby")
        note = [f for f in found["safety"]["findings"] if f["code"] == "under3_parabens"]
        self.assertEqual(len(note), 1)
        self.assertEqual((note[0]["level"], note[0]["source_name"], note[0]["source_date"]),
                         ("good_to_know", "EU Regulation 1004/2014 (Annex V entry 12a)", "2015-04-16"))   # M5: date it applies
        # Owner decision N-15 (12 Dec 2026): the rule is stated, not quoted as a command (was "Do not use on the nappy area").
        self.assertIn("not for the nappy area", note[0]["args"]["reason"])
        self.assertIn("under3_parabens", codes(check("Aqua, Sodium Butylparaben", "baby")))
        self.assertNotIn("under3_parabens", codes(check("Aqua, Propylparaben", "moisturiser")))
        self.assertNotIn("under3_parabens", codes(check("Aqua, Propylparaben", "")))

    def test_salicylic_acid_fixture(self):
        found = check("Aqua, Glycerin, Salicylic Acid, Phenoxyethanol", "baby")
        self.assertIn("under3_salicylic_acid", codes(found))
        self.assertIn("under3_salicylic_acid", codes(check("Aqua, Sodium Salicylate", "baby")))
        # An ester of salicylic acid (a UV filter or emollient) is not salicylic acid or one of its salts.
        self.assertNotIn("under3_salicylic_acid", codes(check("Aqua, Butyloctyl Salicylate, Ethylhexyl Salicylate", "baby")))
        self.assertNotIn("under3_salicylic_acid", codes(check("Aqua, Madeup Salicylate Ester", "baby")))     # a family match only
        self.assertNotIn("under3_salicylic_acid", codes(check("Aqua, Salicylic Acid", "serum")))

    def test_ipbc_fixture(self):
        found = check("Aqua, Glycerin, Iodopropynyl Butylcarbamate", "baby")
        note = [f for f in found["safety"]["findings"] if f["code"] == "under3_ipbc"][0]
        self.assertIn("except bath products, shower gels and shampoo", note["args"]["reason"])
        self.assertNotIn("under3_ipbc", codes(check("Aqua, Iodopropynyl Butylcarbamate", "sunscreen")))

    def test_a_paste_marked_for_a_baby(self):
        found = check("Aqua, Propylparaben", None, user={"concerns": []}, for_baby=True)
        self.assertIn("under3_parabens", codes(found))
        self.assertIsNone(found["personal"])
        self.assertEqual((found["face_only"], found["under_3"]), (True, True))
        self.assertNotIn("under3_parabens", codes(check("Aqua, Propylparaben", None, user={"concerns": []})))

    def test_bangla_reason(self):
        profile = match_label("Aqua, Propylparaben", service.knowledge(), product_facts("Fakeco Baby Cream", "baby"))
        with translation.override("bn"):
            text = [f["text"] for f in service.check(profile, None)["safety"]["findings"] if f["code"] == "under3_parabens"][0]
        self.assertIn("ন্যাপির", text)


class PagesTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def test_for_baby_value(self):
        self.assertEqual([for_baby_value(v) for v in (True, "1", "on", "true", False, "", "0", None, 1, "no")],
                         [True, True, True, True, False, False, False, False, False, False])

    def test_paste_page_has_the_box_and_uses_it(self):
        page = self.client.get(reverse("ingredient_paste"))
        self.assertContains(page, 'name="for_baby"')
        page = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Propylparaben", "for_baby": "1"})
        self.assertContains(page, 'data-code="under3_parabens"')
        self.assertContains(page, 'data-testid="ic-under-3"')
        self.assertContains(page, 'data-testid="ic-face-only"')
        plain = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Propylparaben"})
        self.assertNotContains(plain, 'data-code="under3_parabens"')
        self.assertNotContains(plain, 'data-testid="ic-face-only"')

    def test_paste_api_accepts_for_baby(self):
        body = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Iodopropynyl Butylcarbamate", "for_baby": True},
                                content_type="application/json").json()
        self.assertIn("under3_ipbc", [f["code"] for f in body["safety"]["findings"]])
        self.assertEqual((body["face_only"], body["under_3"]), (True, True))
        body = self.client.post("/api/v1/ingredients/check/", {"inci": "Aqua, Iodopropynyl Butylcarbamate"},
                                content_type="application/json").json()
        self.assertEqual((body["face_only"], body["under_3"]), (False, False))

    def test_a_baby_product_page_with_a_profile(self):
        product = make_product(name="Testbrand Baby Cream", category_id="baby", inci_raw="Aqua, Glycerin, Propylparaben")
        self.client.force_login(make_user(781))
        self.client.post(reverse("confirm_result"), with_consent(dict(BASE, plain_text_input="")))
        page = self.client.get(reverse("product_check", args=[product.pk]))
        self.assertContains(page, "Personal fit is worked out for face skincare only.")
        self.assertContains(page, "Checked against the EU rules for children under 3.")
        self.assertContains(page, "Baby skincare")
        self.assertNotContains(page, 'data-testid="ic-verdict"')
        self.assertContains(page, 'data-code="under3_parabens"')
