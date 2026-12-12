"""
IC-4: the checker corpus (skin/tests/fixtures/checker_corpus.json, 100+ cases): tricky labels, pregnancy, reactive skin,
duplicates, clashes, banned and restricted. Never change an expectation without a reason in its "note" and in
docs/archive/corpus-triage.md.
"""

import json
import os
import time

from skin.ingredients import service
from skin.ingredients import verdict as engine
from skin.ingredients.match import match_label
from skin.ingredients.parse import norm

from .helpers import SeededTestCase

CORPUS = os.path.join(os.path.dirname(__file__), "fixtures", "checker_corpus.json")
BASE = {"skin_type": "Combination", "concerns": ["acne"], "routine_keys": [], "am": [], "pm": []}
USERS = {
    "none": None,
    "plain": {},
    "dry": {"skin_type": "Dry", "concerns": ["dryness"]},
    "oily_acne": {"skin_type": "Oily", "concerns": ["acne", "excess_oil"]},
    "pregnant": {"pregnant": True, "concerns": ["pigmentation"]},
    "reactive": {"reactive": True, "sensitive": True, "concerns": ["sensitivity"]},
    "sensitive": {"sensitive": True, "concerns": ["dryness"]},
    "red_flag": {"red_flag": True},
    "barrier": {"phased": "barrier_state"},
    "conflict": {"phased": "concern_conflict"},
    "retinol_pm": {"concerns": ["aging"], "pm": ["retinol"], "routine_keys": ["retinol"]},
    "niacin_am": {"am": ["niacinamide"], "routine_keys": ["niacinamide"]},
    "vitc_am": {"concerns": ["dullness"], "am": ["vitamin_c"], "routine_keys": ["vitamin_c"]},
    "aha_pm": {"concerns": ["dullness"], "pm": ["lactic_acid"], "routine_keys": ["lactic_acid"]},
    "acne_bha_pm": {"concerns": ["acne"], "pm": ["salicylic_acid"], "routine_keys": ["salicylic_acid"]},
}


def case_product(case):
    """A case may name a product (its name and category; IC-12: its medicated claim) to check the product rules."""
    product = case.get("product")
    if not product:
        return None
    return {"name_norm": norm(product["name"]), "category": product.get("category", ""), "aliases": [norm(product["name"])],
            "medicated_claim": product.get("medicated_claim", "")}


def load_cases():
    with open(CORPUS, encoding="utf-8") as handle:
        return json.load(handle)


class CheckerCorpusTest(SeededTestCase):
    def test_ic4_corpus_has_100_cases(self):
        self.assertGreaterEqual(len(load_cases()), 100)

    def test_ic4_corpus(self):
        tables = service.tables()
        failures = []
        for case in load_cases():
            user = USERS[case["user"]]
            user = None if user is None else dict(BASE, **user)
            found = engine.check(service.profile_for_text(case["inci"], product=case_product(case)), user, tables)
            got_verdict = found["personal"]["verdict"] if found["personal"] else None
            codes = {r["code"] for r in found["personal"]["reasons"]} if found["personal"] else set()
            # IC-12: a case may also list safety finding codes it must have ("safety_codes"; optional, older cases have none).
            safety_codes = {f["code"] for f in found["safety"]["findings"]}
            codes_ok = set(case["codes"]) <= codes and set(case.get("safety_codes", ())) <= safety_codes
            if found["safety"]["level"] != case["safety"] or got_verdict != case["verdict"] or not codes_ok:
                failures.append(f'{case["id"]} {case["label"]}/{case["user"]}: safety {found["safety"]["level"]} '
                                f'(want {case["safety"]}), verdict {got_verdict} (want {case["verdict"]}), codes {sorted(codes)}, '
                                f'safety codes {sorted(safety_codes)}')
        self.assertEqual(failures, [], "\n" + "\n".join(failures))

    def test_ic4_never_the_word_safe(self):
        tables = service.tables()
        for case in load_cases():
            user = USERS[case["user"]]
            found = engine.check(service.profile_for_text(case["inci"]), None if user is None else dict(BASE, **user), tables)
            texts = [f["text"] for f in found["safety"]["findings"]] + [found["safety"]["headline"] or ""]
            if found["personal"]:
                texts += [r["text"] for r in found["personal"]["reasons"]] + [g["text"] for g in found["personal"]["good"]]
            for text in texts:
                self.assertNotRegex(text.lower(), r"\b(safe|toxic|non-toxic|chemical-free)\b", case["id"])

    def test_ic4_a_verdict_takes_under_50_ms(self):
        tables = service.tables()
        text = load_cases()[0]["inci"] + ", " + ", ".join(c["inci"] for c in load_cases()[:30] if c["inci"])
        kb = service.knowledge()
        profile = match_label(text, kb)
        start = time.perf_counter()
        for _ in range(20):        # parse + match + verdict, no cache: the design note's < 50 ms per product
            engine.check(match_label(text, kb), dict(BASE, pregnant=True, reactive=True), tables)
        per_check = (time.perf_counter() - start) / 20
        self.assertLess(per_check, 0.05, f"{per_check * 1000:.1f} ms per product")
        self.assertTrue(profile["count"] > 50)
