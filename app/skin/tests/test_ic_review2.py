"""Sprint 9 healthcare review 2 (after the addendum): claims are not ingredients, Bangla spellings, leave-on wording."""

from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.match import match_label

from .helpers import SeededTestCase
from .test_ic_addendum import product_facts


def check(text, product=None, user=None):
    return engine.check(match_label(text, service.knowledge(), product), user or {"concerns": []}, service.tables())


class ReviewTwoTest(SeededTestCase):
    def test_free_claims_are_not_ingredients(self):
        for text in ("Aqua, Glycerin. Mercury-Free, Hydroquinone Free, Paraben-free", "No mercury. Aqua, Glycerin",
                     "Aqua, Glycerin (পারদমুক্ত)"):
            self.assertNotIn(check(text)["safety"]["level"], ("banned", "restricted"), text)
        for name in ("Mercury-Free Whitening Cream", "Hydroquinone Free Glow Cream"):
            found = check("Aqua, Glycerin", product_facts(name, "whitening_cream"))
            self.assertNotIn("name_mentions", [f["code"] for f in found["safety"]["findings"]], name)

    def test_a_real_hit_next_to_a_claim_is_still_found(self):
        self.assertEqual(check("Aqua, Hydroquinone 2.0%, Fragrance Free")["safety"]["level"], "restricted")
        self.assertEqual(check("Aqua, Mercury, Paraben-free")["safety"]["level"], "banned")

    def test_bangla_spellings_with_ya_phala(self):
        for name in ("স্যালিসিলিক অ্যাসিড", "অ্যাডাপ্যালিন"):
            found = check(f"পানি, {name}", user={"concerns": [], "pregnant": True})
            self.assertEqual(found["personal"]["verdict"], "not_for_you", name)

    def test_mi_note_for_other_and_mask(self):
        for category in ("other", "mask", ""):
            found = check("Aqua, Methylisothiazolinone", product_facts("Fakeco Thing", category))
            self.assertIn("leave_on", [f["code"] for f in found["safety"]["findings"]], category)
        found = check("Aqua, Methylisothiazolinone", product_facts("Fakeco Wash", "cleanser"))
        self.assertNotIn("leave_on", [f["code"] for f in found["safety"]["findings"]])

    def test_leave_on_on_a_retailer_list_says_where_it_came_from(self):
        product = product_facts("Fakeco Sun Gel", "sunscreen", "retailer", "2026-12-11", "https://www.example.com/x")
        finding = [f for f in check("Aqua, Methylisothiazolinone", product)["safety"]["findings"] if f["code"] == "leave_on"][0]
        self.assertIn("pack", finding["text"])
        self.assertEqual(finding["args"]["source"], "example.com")

    def test_a_pasted_list_has_no_pack_line(self):
        reason = [r for r in check("Aqua, Butylphenyl Methylpropional")["personal"]["reasons"] if r["code"] == "banned"][0]
        # Owner decision N-15 (12 Dec 2026): "you may prefer another product" (was "We'd choose another product").
        self.assertIn("may prefer another product", reason["text"])
        self.assertNotIn("pack", reason["text"])

    def test_mercury_on_a_retailer_list_is_not_softened(self):
        product = product_facts("Fakeco Cream", "moisturiser", "retailer", "2026-12-11", "https://example.com/x")
        found = check("Aqua, Mercury", product)
        self.assertFalse(any("newer packs" in f["text"] for f in found["safety"]["findings"]))
        # Owner decision N-15 (12 Dec 2026): no "Don't use it"; a full ban (not EU-only) still gets its own reason and the key.
        # Healthcare-reviewer H1 (12 Dec 2026): a known substance is named: "It contains mercury (see the safety notes). You may
        # prefer another product." (was "It includes something on a regulator's list").
        # R-104 (13 Dec 2026): the names are passed as a list so each is shown in the reader's language (পারদ in Bangla);
        # was the joined string "mercury". The English text is unchanged (test_od3.BanglaNameTest).
        reason = [r for r in found["personal"]["reasons"] if r["code"] == "banned"][0]
        self.assertEqual((reason["text"], reason["args"]),
                         ("It contains %(name)s (see the safety notes). You may prefer another product.", {"name": ["mercury"]}))
        self.assertEqual(found["personal"]["verdict"], "not_for_you")
