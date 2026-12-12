"""
QA-1: property tests for the bug ledger's priority rows (docs/review/bug-ledger.md). Each test names its ledger row.
Profiles (examples, deadline, derandomize) come from core.hypothesis_profiles (HYPOTHESIS_PROFILE=dev|ci).
"""

import time

from django.core.management import call_command
from django.test import SimpleTestCase
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.django import TestCase as HypothesisTestCase

from core.hypothesis_profiles import db_examples
from skin.ingredient_data.safety import BANNED
from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.importer import UNBRANDED, dedupe_key, medicated_claim, validate_checker_row
from skin.ingredients.match import _FREE_CLAIM, match_label
from skin.ingredients.parse import MAX_INCI_CHARS, MAX_TOKENS, norm, split_label
from skin.rx_only import RX_BRAND_TERMS, RX_GENERIC_TERMS, rx_terms_in, term_key

ZERO_WIDTH = "​‌‍‎‏﻿"
NAMES = ["Aqua", "Glycerin", "Niacinamide", "Cetearyl Alcohol", "Sodium Hyaluronate", "Tocopherol", "Parfum", "Zinc Oxide",
         "Salicylic Acid", "Butylene Glycol", "Panthenol", "Allantoin", "Dimethicone", "Xanthan Gum", "Citric Acid"]
TEXT = st.text(alphabet=st.characters(codec="utf-8", exclude_categories=("Cs",)), max_size=300)
ADVERSARIAL = st.lists(st.sampled_from(["-", " ", "- ", "a-", "ক", "a", "free", "মুক্ত", ",", "(and)", "&", "*", "%", "1,2", "+/-"]),
                       max_size=1200).map("".join)
LIST = st.lists(st.sampled_from(NAMES), min_size=1, max_size=12, unique=True)


def names_of(text):
    return [item["raw"] for item in split_label(text)["items"]]


class NormTest(SimpleTestCase):
    @given(TEXT)
    def test_norm_is_idempotent(self, text):                  # B1, B3: one comparable form for stored and looked-up names
        self.assertEqual(norm(norm(text)), norm(text))

    def test_norm_is_idempotent_on_crosshairs_counterexample(self):
        # QA-2 (CrossHair): "ῢ".upper() case-folds to a sequence that is not in NFKC form, so norm(norm(x)) != norm(x)
        # and dedupe_key("ῼῢ".upper(), ...) != dedupe_key("ῼῢ", ...). Ledger Q3.
        for text in ("ῢ".upper(), "ῼῢ".upper(), "ΐ".upper()):
            self.assertEqual(norm(norm(text)), norm(text), repr(text))
        self.assertEqual(dedupe_key("ῼῢ".upper(), "x", ""), dedupe_key("ῼῢ".casefold(), "x", ""))

    @given(TEXT)
    def test_norm_has_no_format_characters_or_edge_spaces(self, text):     # B3
        out = norm(text)
        self.assertFalse(any(ch in out for ch in ZERO_WIDTH))
        self.assertEqual(out, out.strip())
        self.assertNotIn("  ", out)

    @given(st.integers(min_value=0, max_value=10 ** 6))
    def test_bangla_digits_read_as_ascii(self, number):       # bad input / Unicode digits
        bangla = str(number).translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))
        self.assertEqual(norm(bangla), str(number))


class SplitLabelTest(SimpleTestCase):
    @given(TEXT)
    def test_any_text_parses_within_the_limits(self, text):   # R-78
        result = split_label(text)
        self.assertLessEqual(len(result["items"]), MAX_TOKENS)
        self.assertEqual([item["position"] for item in result["items"]], list(range(1, len(result["items"]) + 1)))

    @given(LIST, st.lists(st.tuples(st.integers(min_value=0, max_value=400), st.sampled_from(ZERO_WIDTH)), max_size=8))
    def test_zero_width_characters_never_change_the_parse(self, names, inserts):     # B3 (priority)
        # Zero-width characters anywhere; a non-breaking space only where the list has a space (it is a space).
        text = ", ".join(names)
        dirty = text.replace(" ", "\u00a0")
        for at, ch in inserts:
            at = at % (len(dirty) + 1)
            dirty = dirty[:at] + ch + dirty[at:]
        self.assertEqual([norm(n) for n in names_of(dirty)], [norm(n) for n in names_of(text)])

    @given(LIST, st.sampled_from(["*", "†", "‡"]))
    def test_a_leading_marker_never_loses_a_name(self, names, marker):     # B6 (priority)
        self.assertEqual([norm(n) for n in names_of(marker + ", ".join(names))], [norm(n) for n in names])
        marked = ", ".join(names[:1] + [marker + n for n in names[1:]])
        self.assertEqual([norm(n) for n in names_of(marked)], [norm(n) for n in names])

    @given(ADVERSARIAL)
    def test_adversarial_runs_stay_fast(self, text):          # R-82 (priority): the deadline also guards this
        started = time.perf_counter()
        split_label(text)
        _FREE_CLAIM.sub(" ", text)
        self.assertLess(time.perf_counter() - started, 0.5)


class RxTermsTest(SimpleTestCase):
    @given(st.sampled_from(sorted(RX_GENERIC_TERMS | RX_BRAND_TERMS)), st.lists(st.sampled_from([" ", "-", "  ", " - "]), min_size=8, max_size=8),
           st.booleans())
    def test_any_separator_and_case_finds_the_same_term(self, term, separators, upper):    # B1 (priority), django M3
        words = term.split(" ")
        spelled = words[0] + "".join(sep + word for sep, word in zip(separators, words[1:]))
        spelled = spelled.upper() if upper else spelled.title()
        self.assertIn(term, rx_terms_in(f"Aqua, {spelled}, Glycerin"))

    @given(TEXT)
    def test_generic_names_only_never_reports_a_brand(self, text):     # N-18c
        found = rx_terms_in(text, brands=False)
        self.assertFalse(set(found) & RX_BRAND_TERMS)
        self.assertEqual(found, list(dict.fromkeys(found)))

    @given(st.text(max_size=40))
    def test_term_key_is_idempotent(self, term):
        self.assertEqual(term_key(term_key(term)), term_key(term))


class ImporterTest(SimpleTestCase):
    LOOKUP = {"names": {"soap": "soap", "other": "other"}, "prefixes": [], "whitening": set(), "keys": ["other", "soap"]}
    FIELD = st.text(alphabet=st.characters(codec="utf-8", exclude_categories=("Cs",)), max_size=80)

    @given(FIELD, FIELD, FIELD)
    def test_dedupe_key_ignores_case_and_spacing(self, brand, name, variant):    # R-85 (priority): one product, one row
        key = dedupe_key(brand, name, variant)
        self.assertEqual(dedupe_key(f"  {brand.upper()} ", name.upper() + "  ", variant), dedupe_key(brand.upper(), name.upper(), variant))
        self.assertLessEqual(len(key), 400)

    @given(st.dictionaries(st.sampled_from(["brand", "product_name", "variant_or_size", "category", "sold_at", "notes",
                                            "price_bdt_range", "ingredients_exact", "ingredients_source_url", "date_collected"]),
                           FIELD))
    def test_any_row_validates_without_crashing(self, row):  # bad input: errors are reported, never raised
        clean, errors, warnings = validate_checker_row(row, self.LOOKUP)
        if not errors:
            self.assertTrue(clean["brand"])
            self.assertTrue(clean["name"])
        if not str(row.get("brand") or "").strip():
            self.assertEqual(clean["brand"], UNBRANDED)

    @given(TEXT)
    def test_medicated_claim_is_short_and_one_sentence(self, notes):    # IC-12
        claim = medicated_claim(notes)
        self.assertLessEqual(len(claim), 120)
        self.assertNotIn(";", claim)
        self.assertNotIn(".", claim)


class MatcherTest(HypothesisTestCase):
    """The matcher and the safety check need the seeded knowledge base; fewer examples (core.hypothesis_profiles)."""

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    @settings(max_examples=db_examples())
    @given(st.sampled_from([term for term, *_ in BANNED if len(term.split()) > 1 and term.isascii()]),
           st.lists(st.sampled_from([" ", "-", " - "]), min_size=8, max_size=8), st.booleans(), LIST)
    def test_a_banned_term_is_found_whatever_its_separators(self, term, separators, upper, names):   # B1 (priority)
        words = term.split(" ")
        spelled = words[0] + "".join(sep + word for sep, word in zip(separators, words[1:]))
        spelled = spelled.upper() if upper else spelled.title()
        label = ", ".join(names[:1] + [spelled] + names[1:])
        found = engine.safety_check(match_label(label, service.knowledge()), service.tables())
        self.assertTrue(any(f["code"].startswith("banned") for f in found["findings"]), (term, spelled))

    @settings(max_examples=db_examples())
    @given(st.text(max_size=MAX_INCI_CHARS + 500) | ADVERSARIAL)
    def test_the_check_reads_at_most_the_limit_and_is_quick(self, text):     # R-78, R-82 (priority)
        started = time.perf_counter()
        profile = match_label(text, service.knowledge())
        engine.safety_check(profile, service.tables())
        self.assertLess(time.perf_counter() - started, 1.0)
        if len(text) > MAX_INCI_CHARS:
            self.assertTrue(profile["truncated"])
