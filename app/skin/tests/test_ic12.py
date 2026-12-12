"""
IC-12 (docs/design/ingredient-checker.md, "Batch 2, 12 Dec 2026"): personal-care data batch 2 (574 products in 10 groups).
New ProductCategory rows (data); a category's name words route a product to it (baby powders); an empty brand imports as
"Unbranded" with a warning; Product.medicated_claim and its good-to-know note (N-15 wording); the talc under-3 rule.
"""

from django.core.cache import cache
from django.test import SimpleTestCase

from skin.ingredients import service
from skin.ingredients.importer import category_for, category_lookup, medicated_claim, validate_checker_row
from skin.models import ChildSafetyRule, ProductCategory

from .helpers import SeededTestCase
from .test_ic7 import make_product
from .test_ic8c import problems

POWDERS = [{"key": "powder", "research_groups": ["talc/prickly heat powder"], "name_words": []},
           {"key": "baby_powder", "research_groups": ["talc/prickly heat powder"], "name_words": ["baby", "kids", "infant"]},
           {"key": "other", "research_groups": ["other"]}]
ROW = {"brand": "Testbrand", "product_name": "Testbrand Prickly Heat Soap", "variant_or_size": "75gm", "category": "soap",
       "sold_at": "Arogga", "notes": ""}
# Expectation changed with a reason: Sprint 11 healthcare review #8 (the claim is the listing's; no prescription assumed).
MEDICATED = ("The listing sells this as medicated (%(claim)s). Medicines follow different rules from cosmetics; the pack, or a doctor "
             "if one prescribed it, gives the directions.")
TALC = "In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'."


class NameWordsTest(SimpleTestCase):
    def test_a_name_word_routes_a_powder_to_the_baby_category(self):
        lookup = category_lookup(POWDERS)
        group = "talc/prickly heat powder"
        self.assertEqual(category_for(group, lookup, "Meril Baby Powder"), "baby_powder")
        self.assertEqual(category_for(group, lookup, "Tibet Kids Talc"), "baby_powder")
        self.assertEqual(category_for(group, lookup, "Infant Soft Powder"), "baby_powder")
        self.assertEqual(category_for(group, lookup, "Navaratna Cool Talc"), "powder")
        self.assertEqual(category_for(group, lookup, "Babylon Cool Powder"), "powder")      # whole words only
        self.assertEqual(category_for(group, lookup), "powder")                              # no name: the plain category

    def test_other_groups_are_unchanged(self):
        self.assertEqual(category_for("other", category_lookup(POWDERS), "Baby Oil"), "other")


class ImportRowTest(SimpleTestCase):
    def lookup(self):
        return category_lookup([{"key": "soap", "research_groups": ["soap"]}, {"key": "shampoo", "research_groups": ["shampoo"]}])

    def test_an_empty_brand_imports_as_unbranded_with_a_warning(self):
        clean, errors, warnings = validate_checker_row(dict(ROW, brand=""), self.lookup())
        self.assertEqual(errors, [])
        self.assertEqual(clean["brand"], "Unbranded")
        self.assertTrue(any("brand" in w for w in warnings), warnings)
        clean, errors, _ = validate_checker_row(dict(ROW, brand="  "), self.lookup())
        self.assertEqual((clean["brand"], errors), ("Unbranded", []))

    def test_a_name_is_still_required(self):
        _, errors, _ = validate_checker_row(dict(ROW, product_name=""), self.lookup())
        self.assertIn("name: required", errors)

    def test_the_medicated_claim(self):
        self.assertEqual(medicated_claim("medicated claim: anti-dandruff."), "anti-dandruff")
        self.assertEqual(medicated_claim("Square page; medicated claim: anti-dandruff, antifungal. Price from Arogga."),
                         "anti-dandruff, antifungal")
        self.assertEqual(medicated_claim("Medicated claim: lice treatment; checked 2026-12-12"), "lice treatment")
        self.assertEqual(medicated_claim("no claim here"), "")
        self.assertEqual(len(medicated_claim("medicated claim: " + "x" * 300)), 120)
        clean, _, _ = validate_checker_row(dict(ROW, category="shampoo", notes="medicated claim: anti-dandruff."), self.lookup())
        self.assertEqual(clean["medicated_claim"], "anti-dandruff")


class CategoriesTest(SeededTestCase):
    def test_the_new_categories(self):
        expected = {  # key: (application, personal verdict, under 3)
            "shampoo": ("rinse_off", False, False), "conditioner": ("rinse_off", False, False),
            "body_wash": ("rinse_off", False, False), "hand_wash": ("rinse_off", False, False),
            "deodorant": ("leave_on", False, False), "powder": ("leave_on", False, False),
            "baby_powder": ("leave_on", False, True), "baby_wash": ("rinse_off", False, True),
            "nappy_cream": ("leave_on", False, True), "shaving": ("either", False, False)}
        for key, (application, personal, under_3) in expected.items():
            row = ProductCategory.objects.get(key=key)
            self.assertEqual((row.application, row.personal_verdict, row.under_3), (application, personal, under_3), key)
        self.assertEqual(ProductCategory.objects.get(key="baby_powder").name_words, ["baby", "kids", "infant"])
        groups = {g for row in ProductCategory.objects.all() for g in row.research_groups}
        for group in ("shampoo", "conditioner", "soap", "body wash", "hand wash", "deodorant", "talc/prickly heat powder",
                      "baby wash/shampoo", "nappy cream", "shaving"):
            self.assertIn(group, groups)

    def test_the_talc_rule_is_seeded_for_baby_powders_only(self):
        rule = ChildSafetyRule.objects.get(code="under3_talc")
        self.assertEqual(rule.terms, ["talc", "sterilized talc", "sterilised talc", "purified talc", "talcum"])
        self.assertEqual(rule.categories, ["baby_powder"])
        self.assertIn("eur-lex.europa.eu", rule.source_url)
        self.assertEqual(problems(TALC), [])


class CheckerTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def result(self, **fields):
        return service.check(service.profile_for_product(make_product(**fields)), None)

    def codes(self, result):
        return [f["code"] for f in result["safety"]["findings"]]

    def test_the_talc_note_on_a_baby_powder(self):
        # Meril Baby Powder 100 gm, the batch's real case (squaretoiletries.com, checked 2026-12-12).
        found = self.result(name="Meril Baby Powder", variant="100 gm", category_id="baby_powder",
                            inci_raw="Sterilized Talc, Allantoin, Zinc Stearate: Zinc Oxide, Perfume")
        talc = [f for f in found["safety"]["findings"] if f["code"] == "under3_talc"]
        self.assertEqual(len(talc), 1)
        self.assertEqual(talc[0]["level"], "good_to_know")
        self.assertIn(TALC, talc[0]["text"])
        adult = self.result(name="Testbrand Cool Talc", category_id="powder", inci_raw="Talc, Menthol")
        self.assertNotIn("under3_talc", self.codes(adult))
        wash = self.result(name="Testbrand Baby Wash", category_id="baby_wash", inci_raw="Aqua, Talc, Sodium Laureth Sulfate")
        self.assertNotIn("under3_talc", self.codes(wash))

    def test_the_under_3_exceptions_on_rinse_off_baby_products(self):
        wash = self.result(name="Testbrand Baby Shampoo", category_id="baby_wash",
                           inci_raw="Aqua, Iodopropynyl Butylcarbamate, Propylparaben")
        self.assertNotIn("under3_ipbc", self.codes(wash))          # bath products, shower gels and shampoo are the exception
        self.assertNotIn("under3_parabens", self.codes(wash))      # the nappy-area rule is about leave-on products
        cream = self.result(name="Testbrand Nappy Cream", category_id="nappy_cream", inci_raw="Zinc Oxide, Propylparaben")
        self.assertIn("under3_parabens", self.codes(cream))

    def test_a_medicated_product_gets_the_note(self):
        found = self.result(name="Testbrand Anti-Dandruff Shampoo", category_id="shampoo", medicated_claim="anti-dandruff",
                            inci_raw="Aqua, Ketoconazole, Sodium Laureth Sulfate")
        notes = [f for f in found["safety"]["findings"] if f["code"] == "medicated"]
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["level"], "good_to_know")
        self.assertEqual(notes[0]["text"], MEDICATED % {"claim": "anti-dandruff"})
        self.assertEqual(problems(notes[0]["text"]), [])
        self.assertEqual(found["safety"]["level_label"], "Good to know")
        plain = self.result(name="Testbrand Shampoo", category_id="shampoo", inci_raw="Aqua, Sodium Laureth Sulfate")
        self.assertNotIn("medicated", self.codes(plain))

    def test_a_medicated_product_with_a_cosmetic_finding_keeps_both(self):
        # Zelso and Platina: ketoconazole 2 % + zinc pyrithione 1 %, named on the pack.
        found = self.result(name="Testbrand Zelso-like Shampoo", category_id="shampoo", medicated_claim="anti-dandruff, antifungal",
                            inci_raw="Ketoconazole 2%, Zinc Pyrithione 1%", source_kind="label_photo")
        codes = self.codes(found)
        self.assertIn("medicated", codes)
        self.assertIn("banned_substance", codes)
        self.assertEqual(found["safety"]["level_label"], "Caution")
        self.assertFalse(any("named this product" in f["text"] for f in found["safety"]["findings"]))
