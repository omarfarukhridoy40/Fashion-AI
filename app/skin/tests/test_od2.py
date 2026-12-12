"""
OD-2 (owner decision N-19a, 12 Dec 2026): a medicine brand pasted alone. When the whole paste, without its strength and
form words, is exactly one medicine brand name (a brand of skin/rx_only.py or a MedicineProduct brand by its full
normalised name), the checker shows what the medicine contains, the prescription note and its pregnancy note. Inside a longer
list a brand never matches (N-18c keeps its purpose). The brand-to-generic mapping comes only from a source: the
MedicineProduct entry (its MedEx page) or the rx_only notes (as printed on the packs); a brand with neither gets the general
prescription-medicine note only.
"""

from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation
from hypothesis import given
from hypothesis import strategies as st

from core import hypothesis_profiles  # noqa: F401  (loads the dev or ci profile, HYPOTHESIS_PROFILE)
from skin.ingredients import service
from skin.ingredients.medicine import brand_alone
from skin.rx_only import BRAND_GENERICS, RX_BRAND_TERMS

from .helpers import SeededTestCase
from .test_ic8c import problems

BRANDS = {"accutane": {"brand": "Accutane", "generics": ["isotretinoin"]},
          "retin a": {"brand": "Retin-A", "generics": ["tretinoin"]},
          "bet a": {"brand": "Bet-A", "generics": ["betamethasone valerate"]},
          "betnovate": {"brand": "Betnovate", "generics": []}}
SPELLINGS = {"accutane": ["Accutane", "ACCUTANE", "accutane"], "retin a": ["Retin-A", "Retin A", "retin-a", "RETIN - A"],
             "bet a": ["Bet-A", "Bet A", "bet.a"], "betnovate": ["Betnovate", "BETNOVATE"]}
STRENGTHS = ["", "20 mg", "20mg", "0.05%", "0.025 %", "0.01%+4%+0.05%", "1 g", "15 gm", "30ml", "0.1% w/w"]
FORMS = ["", "cream", "Cream", "gel", "ointment", "lotion", "tablet", "tablets", "capsule", "capsules", "ক্রিম"]
OTHER_NAMES = ["Aqua", "Glycerin", "Niacinamide", "Tretinoin", "Isotretinoin", "Parfum", "Cetearyl Alcohol", "Retinol", "Water"]


class BrandAloneRuleTest(SimpleTestCase):
    def test_a_brand_alone_matches_with_or_without_strength_and_form(self):
        for text, key in (("Accutane", "accutane"), ("Accutane 20 mg", "accutane"), ("ACCUTANE 20mg capsules", "accutane"),
                          ("Retin-A 0.05% cream", "retin a"), ("retin a", "retin a"), ("Bet-A Cream 0.1%", "bet a"),
                          ("  Betnovate  ", "betnovate"), ("Accutane®", "accutane")):
            self.assertEqual(brand_alone(text, BRANDS)["key"], key, text)

    def test_a_brand_in_a_list_or_with_other_words_never_matches(self):
        for text in ("Aqua, Retin-A, Glycerin", "Accutane, Retin-A", "Accutane Aqua", "my Accutane", "Accutane and glycerin",
                     "Isotretinoin 20 mg", "Accutane\nGlycerin", "Retin", "Accutanes", "Bet-A-Plus", ""):
            self.assertIsNone(brand_alone(text, BRANDS), text)

    @given(st.sampled_from(sorted(BRANDS)), st.integers(0, 3), st.sampled_from(STRENGTHS), st.sampled_from(FORMS))
    def test_a_whole_paste_that_is_a_brand_always_matches(self, key, spelling, strength, form):
        text = " ".join(part for part in (SPELLINGS[key][spelling % len(SPELLINGS[key])], strength, form) if part)
        self.assertEqual(brand_alone(text, BRANDS)["key"], key, text)

    @given(st.sampled_from(sorted(BRANDS)), st.lists(st.sampled_from(OTHER_NAMES), min_size=1, max_size=6), st.integers(0, 6),
           st.integers(0, 3), st.sampled_from([", ", "; ", "\n", " , ", " and "]))
    def test_a_list_of_two_or_more_names_with_a_brand_never_matches(self, key, others, where, spelling, separator):
        names = list(others)
        names.insert(where % (len(names) + 1), SPELLINGS[key][spelling % len(SPELLINGS[key])])
        self.assertIsNone(brand_alone(separator.join(names), BRANDS), names)

    def test_every_mapping_is_from_the_notes_and_names_a_brand(self):
        self.assertTrue(set(BRAND_GENERICS) <= RX_BRAND_TERMS)
        self.assertEqual(BRAND_GENERICS["accutane"], ("isotretinoin",))
        self.assertEqual(BRAND_GENERICS["retino a"], ("tretinoin",))
        self.assertEqual(set(BRAND_GENERICS["tri luma"]), {"hydroquinone", "tretinoin", "fluocinolone acetonide"})
        self.assertNotIn("betnovate", BRAND_GENERICS)       # no sourced mapping: the general note only


class BrandAloneCheckerTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def check(self, text, user=None):
        with translation.override("en"):
            return service.check(service.profile_for_text(text), user)

    def brand_finding(self, result):
        found = [f for f in result["safety"]["findings"] if f["code"] == "brand_medicine"]
        return found[0] if found else None

    def test_accutane_alone_shows_isotretinoin_and_its_pregnancy_note(self):
        result = self.check("Accutane 20 mg")
        self.assertIn("This looks like a medicine name. Accutane contains isotretinoin.", self.brand_finding(result)["text"])
        codes = [f["code"] for f in result["safety"]["findings"]]
        self.assertIn("restricted_rx", codes)
        self.assertIn("gtk_pregnancy", codes)
        self.assertEqual(result["safety"]["level_label"], "Caution: medicine")
        pregnant = self.check("Accutane 20 mg", {"pregnant": True, "concerns": []})
        self.assertEqual(pregnant["personal"]["verdict"], "not_for_you")
        self.assertTrue({"pregnancy", "medicine_only"} <= {r["code"] for r in pregnant["personal"]["reasons"]})

    def test_a_medex_entry_gives_its_own_generics(self):
        finding = self.brand_finding(self.check("Melacare cream"))
        for generic in ("hydroquinone", "tretinoin", "fluocinolone acetonide"):
            self.assertIn(generic, finding["text"])
        self.assertIn("medex", finding["source_url"])

    def test_a_brand_with_no_sourced_mapping_gets_the_general_note_only(self):
        result = self.check("Betnovate")
        finding = self.brand_finding(result)
        self.assertIn("This looks like a medicine name: Betnovate.", finding["text"])
        self.assertIn("prescription medicine in Bangladesh", finding["text"])
        # Changed with a reason (healthcare review H1, 13 Dec 2026): Betnovate is on the rx_only list as a steroid brand
        # (STEROID_BRAND_TERMS), so with no sourced generic it now also gets the steroid note (was: the general note only).
        self.assertEqual([f["code"] for f in result["safety"]["findings"]], ["brand_medicine", "restricted_rx"])
        self.assertEqual(result["safety"]["level_label"], "Caution: medicine")
        self.assertTrue(finding["source_name"] and finding["source_url"] and finding["source_date"])

    def test_a_steroid_brand_with_no_mapping_shows_the_steroid_text(self):     # healthcare review H1
        for text in ("Betnovate", "Diprosone cream"):
            with self.subTest(text=text):
                findings = self.check(text)["safety"]["findings"]
                steroid = [f for f in findings if f["code"] == "restricted_rx"]
                self.assertEqual(len(steroid), 1, findings)
                self.assertIn("thin the skin", str(steroid[0]))

    def test_isotretinoin_medicine_page_has_the_pregnancy_note(self):          # healthcare review L3
        from skin.ingredients.medicine import describe
        self.assertTrue(describe(["isotretinoin"])["pregnancy_note"])

    def test_inside_a_list_a_brand_still_finds_nothing(self):          # N-18c
        for text in ("Aqua, Retin-A, Glycerin", "Accutane, Retin-A", "Melacare cream with aloe vera"):
            result = self.check(text)
            self.assertIsNone(self.brand_finding(result), text)
            self.assertFalse([f for f in result["safety"]["findings"] if f["code"] == "restricted_rx"], text)

    def test_the_texts_are_calm(self):
        for text in ("Accutane", "Retino-A cream", "Melacare", "Betnovate", "Dermovate ointment"):
            for finding in self.check(text)["safety"]["findings"]:
                self.assertEqual(problems(finding["text"]), [], (text, finding["text"]))

    def test_bangla(self):
        with translation.override("bn"):
            result = service.check(service.profile_for_text("Accutane"), None)
        text = self.brand_finding(result)["text"]
        self.assertIn("Accutane", text)
        self.assertNotIn("This looks like", text)

    def test_the_paste_page_and_the_api(self):
        page = self.client.post(reverse("ingredient_paste"), {"inci": "Accutane 20 mg"})
        self.assertContains(page, "This looks like a medicine name. Accutane contains isotretinoin.")
        body = self.client.post("/api/v1/ingredients/check/", {"inci": "Accutane 20 mg"}, content_type="application/json").json()
        self.assertIn("brand_medicine", [f["code"] for f in body["safety"]["findings"]])
