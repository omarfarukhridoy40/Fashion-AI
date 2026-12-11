"""
FA-12 fashion corpus harness: runs fixtures/fashion_corpus.json through the real fashion rules.

DIAGNOSTIC, NOT A SPEC (same discipline as skin/tests/test_engine_corpus.py): a failing
case means the rules and the corpus disagree. Triage it; never change an expectation
without a written reason in docs/archive/corpus-triage.md (Fashion section).

Engines: shape (logic.body_shape), undertone (logic.undertone), planner (logic.plan),
suit (suit.recommend), suit_fix (suit.fix_constraints and constraint_errors),
suit_cloth (suit.fabric_metres) and shoes (shoes.guide and first_buys). Content comes
from the data migrations through fashion/db_access.py, in the test database only.
Each case checks only the keys in its "expected" block.

Run:
    docker compose run --rm app sh -c "python manage.py test fashion.tests.test_fashion_corpus -v 2"
    FASHION_CORPUS_ONLY_ID=F-030 python manage.py test fashion.tests.test_fashion_corpus
"""

import json
import os

from django.core.cache import cache
from django.test import TestCase

from fashion import db_access, logic, shoes, suit
from skin.content_cache import clear_local_content

CORPUS_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "fashion_corpus.json")
ONLY_ID = os.environ.get("FASHION_CORPUS_ONLY_ID", "").strip()
ENGINES = ("shape", "undertone", "planner", "suit", "suit_fix", "suit_cloth", "shoes")


def load_cases():
    with open(CORPUS_PATH, encoding="utf-8") as handle:
        return json.load(handle)["cases"]


# ---------------------------------------------------------------------------
# Engine runners: case input -> a result dict the checkers read.
# ---------------------------------------------------------------------------

def run_shape(inp):
    return {"shape": logic.body_shape(inp["gender"], inp["measurements"])}


def run_undertone(inp):
    return {"undertone": logic.undertone(inp["cloth"], inp["metal"])}


def run_planner(inp):
    items = db_access.get_capsule_items()
    owned = inp.get("owned") or {}
    if owned == "__all_this_season__":
        owned = {item["key"]: item["qty"] for item in items if inp["season"] in item["seasons"]}
    capsule, next_items = logic.plan(items, owned, inp["persona"], inp["gender"], inp["modesty"], inp["budget"], inp["season"])
    return {"capsule": capsule, "next": next_items}


def run_suit(inp):
    content = db_access.get_suit_content()
    design, _notes = suit.recommend(content["rules"], shape=inp.get("shape"), height_cm=inp.get("height_cm"), occasion=inp.get("occasion"),
                                    depth=inp.get("depth"), undertone=inp.get("undertone"), budget=inp.get("budget"),
                                    fabrics=content["fabrics"])
    return {"design": design}


def run_suit_fix(inp):
    fixed = suit.fix_constraints(inp["design"], inp.get("occasion"))
    return {"errors_before": suit.constraint_errors(inp["design"]), "design": fixed, "errors_after": suit.constraint_errors(fixed)}


def run_suit_cloth(inp):
    metres, yards = suit.fabric_metres(inp["pieces"], inp.get("chest_cm"), inp.get("height_cm"))
    return {"metres": metres, "yards": yards}


def run_shoes(inp):
    data = db_access.get_shoe_content()
    rows = shoes.guide(data["types"], data["pairings"], inp["gender"], inp["budget"], inp["season"], inp.get("kind"),
                       inp.get("modesty", "regular"), shoes.UNDERTONE_SHOE_COLOURS.get(inp.get("undertone"), ()))
    first, _row = shoes.first_buys(data["first_buys"], data["types"], inp["gender"], inp["budget"])
    return {"rows": rows, "first_buys": first}


RUNNERS = {"shape": run_shape, "undertone": run_undertone, "planner": run_planner, "suit": run_suit, "suit_fix": run_suit_fix,
           "suit_cloth": run_suit_cloth, "shoes": run_shoes}


# ---------------------------------------------------------------------------
# Checkers: (result, expected value) -> error message or None.
# ---------------------------------------------------------------------------

def _equal(name):
    def check(result, value):
        if result[name] != value:
            return f"{name}: expected {value!r}, got {result[name]!r}"
    return check


def _subset(name):
    def check(result, value):
        wrong = {key: result[name].get(key) for key, want in value.items() if result[name].get(key) != want}
        if wrong:
            return f"{name}: expected {value!r}, differing {wrong!r}"
    return check


def _keys(entries):
    return [entry["key"] for entry in entries]


def _include(field):
    def check(result, value):
        missing = [key for key in value if key not in _keys(result[field])]
        if missing:
            return f"{field} missing {missing}; got {_keys(result[field])}"
    return check


def _exclude(field):
    def check(result, value):
        present = [key for key in value if key in _keys(result[field])]
        if present:
            return f"{field} should not contain {present}"
    return check


def _rows(result):
    return {row["key"]: row for row in result["rows"]}


def _check_next_keys(result, value):
    if sorted(_keys(result["next"])) != sorted(value):
        return f"next: expected {sorted(value)}, got {_keys(result['next'])}"


def _check_next_count(result, value):
    if len(result["next"]) != value:
        return f"next: expected {value} items, got {len(result['next'])}"


def _check_categories_distinct(result, value):
    categories = [entry["category"] for entry in result["next"]]
    if (len(set(categories)) == len(categories)) != value:
        return f"next categories distinct != {value}: {categories}"


def _check_all_modest(result, value):
    loose = [entry["key"] for entry in result["capsule"] + result["next"] if not entry["modest"]]
    if (not loose) != value:
        return f"all modest-friendly != {value}; not modest-friendly: {loose}"


def _check_next_all_for_next_season(result, value):
    this_season = [entry["key"] for entry in result["next"] if not entry["for_next_season"]]
    if (bool(result["next"]) and not this_season) != value:
        return f"expected next-season items only, got this season {this_season} (or none at all)"


def _check_first_row(result, value):
    got = result["rows"][0]["key"] if result["rows"] else None
    if got != value:
        return f"first row: expected {value}, got {got}"


def _check_row_order_start(result, value):
    got = _keys(result["rows"])[:len(value)]
    if got != value:
        return f"rows start: expected {value}, got {got}"


def _check_all_kind(result, value):
    other = [row["key"] for row in result["rows"] if row["kind"] != value and row["key"] != shoes.RAIN_ROW]
    if other:
        return f"rows not {value}: {other}"


def _check_shoes_exclude(result, value):
    seen = {shoe["key"] for row in result["rows"] for shoe in row["shoes"]} | {key for row in result["rows"] for key in row["avoid_shoes"]}
    present = sorted(seen & set(value))
    if present:
        return f"shoes should not appear: {present}"


def _per_row(field, compare):
    def check(result, value):
        rows = _rows(result)
        for key, want in value.items():
            if key not in rows:
                return f"row {key} missing"
            problem = compare(rows[key], field, want)
            if problem:
                return f"row {key}: {problem}"
    return check


def _same_list(row, field, want):
    got = _keys(row[field]) if field == "shoes" else row[field]
    if got != want:
        return f"{field} expected {want}, got {got}"


def _contains(row, field, want):
    missing = [key for key in want if key not in row[field]]
    if missing:
        return f"{field} missing {missing}; got {row[field]}"


def _starts(row, field, want):
    if row[field][:len(want)] != want:
        return f"{field} should start {want}, got {row[field]}"


def _check_price(result, value):
    for key, want in value.items():
        prices = [shoe["price"] for row in result["rows"] for shoe in row["shoes"] if shoe["key"] == key]
        if not prices or any(list(price) != want for price in prices):
            return f"price of {key}: expected {want}, got {prices}"


def _check_rain_warning(result, value):
    rows = _rows(result)
    for row_key, wanted in value.items():
        shoes_by_key = {shoe["key"]: shoe for shoe in rows.get(row_key, {}).get("shoes", [])}
        for shoe_key, want in wanted.items():
            if shoe_key not in shoes_by_key or shoes_by_key[shoe_key]["rain_warning"] != want:
                return f"{row_key}/{shoe_key}: rain_warning expected {want}"


CHECKS = {
    "shape": _equal("shape"), "undertone": _equal("undertone"), "metres": _equal("metres"), "yards": _equal("yards"),
    "first_buys": _equal("first_buys"), "design": _subset("design"), "errors_before": _equal("errors_before"), "errors_after": _equal("errors_after"),
    "next_keys": _check_next_keys, "next_count": _check_next_count, "next_include": _include("next"), "next_exclude": _exclude("next"),
    "capsule_include": _include("capsule"), "capsule_exclude": _exclude("capsule"), "categories_distinct": _check_categories_distinct,
    "all_modest": _check_all_modest, "next_all_for_next_season": _check_next_all_for_next_season,
    "first_row": _check_first_row, "row_order_start": _check_row_order_start, "rows_include": _include("rows"),
    "rows_exclude": _exclude("rows"), "all_kind": _check_all_kind, "shoes_exclude": _check_shoes_exclude,
    "row_shoes": _per_row("shoes", _same_list), "row_avoid": _per_row("avoid_shoes", _contains),
    "row_avoid_colours": _per_row("avoid_colours", _contains), "row_colours_start": _per_row("colours", _starts),
    "price": _check_price, "rain_warning": _check_rain_warning,
}


class FashionCorpusTest(TestCase):
    def setUp(self):
        # Read content from this test database, never a cached copy (FA-12 review M2).
        cache.clear()
        clear_local_content()
        self.addCleanup(clear_local_content)
        self.addCleanup(cache.clear)

    def test_corpus_is_well_formed(self):
        cases = load_cases()
        ids = [case["id"] for case in cases]
        self.assertEqual(len(ids), len(set(ids)), "duplicate case ids")
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertIn(case["engine"], ENGINES)
                self.assertTrue(case["intent"] and case["expected"])
                self.assertTrue(set(case["expected"]) <= set(CHECKS), sorted(set(case["expected"]) - set(CHECKS)))

    def test_every_engine_has_cases(self):
        self.assertEqual({case["engine"] for case in load_cases()}, set(ENGINES))

    def test_corpus(self):
        cases = load_cases()
        if ONLY_ID:   # a mistyped or stale id must not pass by running nothing (FA-12 review M1)
            self.assertIn(ONLY_ID, [case["id"] for case in cases], f"FASHION_CORPUS_ONLY_ID={ONLY_ID} matches no case")
        ran = 0
        for case in cases:
            if ONLY_ID and case["id"] != ONLY_ID:
                continue
            with self.subTest(case=case["id"], intent=case["intent"]):
                try:
                    result = RUNNERS[case["engine"]](case["input"])
                except Exception as error:  # a crash is a failing case, not a broken harness
                    self.fail(f"{case['id']} crashed: {error!r}")
                problems = [problem for key, value in case["expected"].items() for problem in [CHECKS[key](result, value)] if problem]
                self.assertFalse(problems, f"{case['id']} ({case['intent']}): {problems}")
            ran += 1
        self.assertEqual(ran, 1 if ONLY_ID else len(cases))
