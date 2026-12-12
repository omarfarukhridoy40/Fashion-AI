"""
Sprint 9 addendum (docs/plans/run-sprint-9-addendum.md): the research CSV format, checker bugs B1-B5 found on the real
lists, the new safety seeds (EU parabens, 4-MBC split by a comma, MI / MCI in leave-on products) and the wording of
banned findings (the jurisdiction, and where a retailer's list came from). Fixtures use fictional brands on example.com.
"""

import datetime
import os
import tempfile

from django.core.management import CommandError, call_command
from hypothesis import given, settings
from hypothesis import strategies as st

from core.hypothesis_profiles import db_examples
from skin.ingredient_data.safety import BANNED
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.importer import is_checker_file, validate_checker_row
from skin.ingredients.match import match_label
from skin.ingredients.parse import norm, split_label
from skin.models import Product

from .helpers import SeededPropertyTestCase, SeededTestCase, seed_categories

HERE = os.path.join(os.path.dirname(__file__), "fixtures", "ic_addendum")


def product_facts(name, category="", source_kind="", checked_on="", source_url=""):
    return {"name_norm": norm(name), "category": category, "aliases": [norm(name)], "source_kind": source_kind,
            "checked_on": checked_on, "source_url": source_url}


def safety(text, product=None):
    return engine.safety_check(match_label(text, service.knowledge(), product), service.tables())


class BugTest(SeededTestCase):
    def test_b1_every_banned_seed_term_is_found_in_a_label(self):
        missing = []
        for term, *_ in BANNED:
            found = safety(f"Aqua, {term.title()}, Glycerin")
            if not any(f["code"].startswith("banned") for f in found["findings"]):
                missing.append(term)
        self.assertEqual(missing, [])

    def test_b1_lyral(self):
        self.assertEqual(safety("Aqua, Hydroxyisohexyl 3-Cyclohexene Carboxaldehyde, Glycerin")["level"], "banned")

    def test_b2_a_fuzzy_match_to_a_banned_ingredient_is_a_possible_hit(self):
        found = safety("Aqua, Glycerin, Butylphenylmethylpropional, Parfum")
        hit = [f for f in found["findings"] if f["code"] == "banned_substance"]
        self.assertTrue(hit)
        self.assertEqual(found["level"], "banned")

    def test_b3_zero_width_characters_are_removed(self):
        self.assertEqual(norm("DMDM ​​Hydantoin﻿"), "dmdm hydantoin")

    def test_b4_the_product_name_is_checked(self):
        found = safety("", product_facts("Cos De BAHA 2% Hydroquinone Brightening Serum", "serum"))
        codes = [f["code"] for f in found["findings"]]
        self.assertIn("name_mentions", codes)
        self.assertEqual(found["level"], "restricted")

    def test_b5_blends_are_split(self):
        profile = match_label("Aqua, Benzyl Alcohol (and) Ethylhexylglycerin (and) Tocopherol, Propyl Paraben and Methyl Paraben, "
                              "Methylchloroisothiazolinone & Methylisothiazolinone", service.knowledge())
        self.assertEqual(profile["unknown"], [])
        for key in ("benzyl_alcohol", "ethylhexylglycerin", "tocopherol", "propylparaben", "methylparaben",
                    "methylchloroisothiazolinone", "methylisothiazolinone"):
            self.assertIn(key, [item["key"] for item in profile["items"]], key)
        positions = [i["position"] for i in profile["items"] if i["key"] in ("benzyl_alcohol", "ethylhexylglycerin")]
        self.assertEqual(len(set(positions)), 1)

    def test_b5_a_known_name_with_and_is_not_split(self):
        items = split_label("Aqua, Sodium Lauroyl Sarcosinate and Glycerin")["items"]
        self.assertEqual(items[1]["parts"], ["Sodium Lauroyl Sarcosinate", "Glycerin"])

    def test_b5_a_blend_with_a_colour_or_a_family_active_keeps_every_name(self):
        # QA-3 (the B5 property test found it): a CI number or a family word (retin, arbutin, salicyl) in one name of a blend
        # made the whole blend that one name, and the other names were lost.
        for text, keys in (("4-Methylbenzylidene Camphor (and) CI 12085", {"methylbenzylidene_camphor_4", "ci_12085"}),
                           ("Mica (and) Titanium Dioxide (and) CI 77491", {"mica", "titanium_dioxide", "ci_77491"}),
                           ("Salicylic Acid & CI 77891", {"salicylic_acid", "titanium_dioxide"}),     # CI 77891 is titanium dioxide
                           ("Isononyl Isononanoate & Retinal", {"isononyl_isononanoate", "retinal"}),
                           ("Glycerin and Alpha-Arbutin", {"glycerin", "alpha_arbutin"})):
            profile = match_label(f"Aqua, {text}, Parfum", service.knowledge())
            read = {item["key"] for item in profile["items"] if item["position"] == 2}
            self.assertEqual(read, keys, text)
            self.assertEqual(profile["unknown"], [], text)

    def test_b5_formula_codes_are_not_unknown(self):
        profile = match_label("Aqua, Glycerin, [PR-017060], FIL B162919/3, (Code F.I.L. D213768/2), CI 77891",
                              service.knowledge())
        self.assertEqual(profile["unknown"], [])
        self.assertIn("ci 77891", [f for i in profile["items"] for f in [i["raw"].lower()]])


class B5PropertyTest(SeededPropertyTestCase):
    """QA-3, ledger B5 (priority): for any two known names joined by "(and)", "[and]", "&" or " and ", the parse yields both."""

    @classmethod
    def known_names(cls):
        # Every recognised entry's INCI name that reads as one plain name (a name with brackets, a slash, "&" or " and "
        # in it is a blend or a list of its own: test_b5_a_known_name_with_and_is_not_split keeps those whole).
        if not hasattr(cls, "_names"):
            kb = service.knowledge()
            names = sorted({row["inci"] for row in kb["rows"].values() if row["inci"]})
            cls._names = [n for n in names if not any(c in n for c in "()[]/&,;") and " and " not in f" {n.lower()} "
                          and norm(n) in kb["names"]]
        return cls._names

    def key_of(self, name):
        item = match_label(name, service.knowledge())["items"][0]
        return item["key"] or item["family"]

    @settings(max_examples=db_examples())
    @given(st.integers(min_value=0), st.integers(min_value=0), st.sampled_from(["(and)", " (and) ", "[and]", " & ", "&", " and ", " AND "]))
    def test_b5_any_two_known_names_in_a_blend_are_both_read(self, i, j, joiner):
        names = self.known_names()
        first, second = names[i % len(names)], names[j % len(names)]
        profile = match_label(f"Aqua, {first}{joiner}{second}, Glycerin", service.knowledge())
        read = {(item["key"] or item["family"], item["position"]) for item in profile["items"]}
        self.assertIn((self.key_of(first), 2), read, (first, joiner, second))
        self.assertIn((self.key_of(second), 2), read, (first, joiner, second))


class SeedTest(SeededTestCase):
    def test_eu_parabens_are_banned(self):
        for name in ("Isopropylparaben", "Isobutylparaben", "Phenylparaben", "Benzylparaben", "Pentylparaben"):
            self.assertEqual(safety(f"Aqua, Glycerin, {name}")["level"], "banned", name)

    def test_4mbc_split_by_a_comma(self):
        self.assertEqual(safety("Aqua, 4-Methylbenzylidene, Camphor, Glycerin")["level"], "banned")

    def test_mi_in_a_leave_on_product(self):
        text = "Aqua, Glycerin, Methylisothiazolinone"
        self.assertEqual(safety(text, product_facts("Fakeco Sun Gel", "sunscreen"))["level"], "banned")
        self.assertIn("leave_on", [f["code"] for f in safety(text)["findings"]])
        self.assertNotIn("banned", safety(text)["level"])
        self.assertNotEqual(safety(text, product_facts("Fakeco Wash", "cleanser"))["level"], "banned")


class WordingTest(SeededTestCase):
    def test_a_banned_finding_names_the_jurisdiction(self):
        finding = [f for f in safety("Aqua, Butylphenyl Methylpropional")["findings"] if f["code"] == "banned_substance"][0]
        self.assertEqual(finding["args"]["where"], "the EU")
        self.assertTrue(finding["args"]["since"])

    def test_a_retailer_list_says_where_it_came_from(self):
        product = product_facts("Testbrand Cream", "moisturiser", "retailer", "2026-12-11", "https://example.com/x")
        finding = [f for f in safety("Aqua, Butylphenyl Methylpropional", product)["findings"]
                   if f["code"] == "banned_substance"][0]
        self.assertEqual(finding["args"]["source"], "example.com")
        self.assertIn("pack", finding["text"])

    def test_an_eu_only_ban_says_choose_another(self):
        found = engine.check(match_label("Aqua, Butylphenyl Methylpropional", service.knowledge()), {"concerns": []},
                             service.tables())
        reason = [r for r in found["personal"]["reasons"] if r["code"] == "banned"][0]
        # Owner decision N-15 (12 Dec 2026): "you may prefer another product", not "we'd choose another"; key unchanged.
        self.assertIn("you may prefer another product", reason["text"].casefold())
        self.assertEqual(found["personal"]["verdict"], "not_for_you")


class ResearchImportTest(SeededTestCase):
    def test_the_research_header_is_a_checker_file(self):
        with open(os.path.join(HERE, "research_madeup.csv"), encoding="utf-8") as handle:
            self.assertTrue(is_checker_file(handle.readline().strip().split(",")))

    def test_a_research_row_maps_to_product_fields(self):
        clean, errors, _ = validate_checker_row({
            "brand": "Testbrand", "product_name": "Testbrand Gel", "variant_or_size": "50ml", "category": "face wash",
            "made_in": "Testland", "sold_at": "Shopone; Shoptwo", "price_bdt_range": "699-950",
            "popularity_signal": "bestseller; Shajgoj weekly sales 227", "ingredients_exact": "Aqua, Glycerin",
            "ingredients_source_url": "https://example.com/gel", "source_type": "retailer", "bangladesh_version": "unknown",
            "date_collected": "2026-12-11", "confidence": "high", "notes": "n"}, seed_categories())
        self.assertEqual(errors, [])
        self.assertEqual((clean["category"], clean["variant"], clean["inci_raw"]), ("cleanser", "50ml", "Aqua, Glycerin"))
        self.assertEqual((clean["price_min_bdt"], clean["price_max_bdt"], clean["weekly_sales"]), (699, 950, 227))
        self.assertEqual(clean["sold_at"], ["Shopone", "Shoptwo"])
        self.assertEqual((clean["made_in"], clean["import_notes"], clean["bd_version"]), ("Testland", "n", "unknown"))

    def test_the_research_file_imports(self):
        with tempfile.TemporaryDirectory() as folder:
            report = os.path.join(folder, "unknown.md")
            call_command("import_products", os.path.join(HERE, "research_madeup.csv"), report=report, verbosity=0)
            with open(report, encoding="utf-8") as handle:
                self.assertIn("Fakeco Glow Fairness Cream", handle.read())
        self.assertEqual(Product.objects.filter(brand__in=["Testbrand", "Fakeco"]).count(), 4)
        wash = Product.objects.get(name="Testbrand Gentle Foam Wash")
        self.assertEqual((wash.category_id, wash.price_min_bdt, wash.weekly_sales, wash.is_recommendable), ("cleanser", 699, 227, False))
        lotion = Product.objects.get(name="Testbrand Body Milk")
        self.assertEqual((lotion.category_id, lotion.price_min_bdt, lotion.price_max_bdt, lotion.bd_version), ("moisturiser", 350, 350, "bd"))
        cream = Product.objects.get(name="Fakeco Glow Fairness Cream")
        self.assertEqual((cream.has_inci, cream.source_url, cream.checked_on), (False, "", datetime.date(2026, 12, 11)))

    def test_bad_research_rows_stop_the_import(self):
        with self.assertRaises(CommandError):
            call_command("import_products", os.path.join(HERE, "research_bad.csv"), verbosity=0)
        self.assertFalse(Product.objects.filter(brand="Fakeco").exists())

    def test_flagged_no_list_rows_are_reported(self):
        clean, _, warnings = validate_checker_row({"brand": "Fakeco", "product_name": "Fakeco Plain Cream", "category": "moisturiser",
                                                   "sold_at": "Shopone", "notes": "FLAG: sold with a beauty claim"}, seed_categories())
        self.assertTrue(any("whitening/beauty" in w for w in warnings))
