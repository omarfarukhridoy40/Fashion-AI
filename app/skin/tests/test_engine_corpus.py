"""
Engine corpus harness — runs a JSON test corpus through the real skin engine.

DIAGNOSTIC, NOT A SPEC: a failing case means the engine and the corpus DISAGREE.
It does NOT by itself mean the engine is wrong — the expected value in the corpus
may be the thing that is wrong. Triage every failure; do not blindly "fix" the
engine to make a case pass.

This module does not modify engine logic. It only loads cases, builds a QueryDict
per case (so the engine's getlist-based multi-value fields work), runs
run_skin_engine, and checks ONLY the assertion keys present in each case's
"expected" block.

DATABASE NOTE: run_skin_engine is NOT pure — it READS content tables (ingredients,
conflict pairs, masks, goals) via skin/db_access.py. So this is a TestCase (not a
SimpleTestCase) and seeds that content into its OWN transactional test database in
setUpTestData via call_command("load_initial_data"). The seed is rolled back at class
teardown; the developer's dev database is never read, mutated, or wiped.

Run:
    docker compose run --rm app sh -c \
        "python manage.py test skin.tests.test_engine_corpus -v 2"

Focus a single category or id (optional) via env vars:
    CORPUS_ONLY_ID=C-040 python manage.py test skin.tests.test_engine_corpus -v 2
    CORPUS_ONLY_CATEGORY="D. CONCERN" python manage.py test skin.tests.test_engine_corpus -v 2
"""

import os
import json

from django.core.management import call_command
from django.http import QueryDict
from django.test import TestCase

from skin.logic import run_skin_engine


# Corpus path is resolved relative to THIS file — never hardcode an absolute path.
CORPUS_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "engine_corpus.json")

# Optional focused-run filters (empty = run everything).
ONLY_ID = os.environ.get("CORPUS_ONLY_ID", "").strip()
ONLY_CATEGORY = os.environ.get("CORPUS_ONLY_CATEGORY", "").strip()

# Sentinel marking "case crashed the engine" so every checker can fail uniformly
# instead of each re-deriving the situation.
_CRASH = object()


# =============================================================================
# QueryDict construction (multi-value safety)
# =============================================================================

def build_query_dict(case_input):
    """
    Build a QueryDict from a case's "input" dict so the engine's getlist() works.

    Coercion rules (mirror the brief):
      list  -> setlist of str(v)   — preserves multi-value fields (concerns, etc.)
      None  -> ""                  — JSON null behaves like a missing/blank field
      other -> str(value)          — ints and strings become strings

    Adversarial cases deliberately feed ints, null, or a string-where-a-list is
    expected; coercing here means the HARNESS never dies building input — the
    point of those cases is that the ENGINE must not crash, so we have to reach it.
    """
    qd = QueryDict("", mutable=True)
    if not case_input:
        return qd  # empty {} -> empty QueryDict

    for key, value in case_input.items():
        if isinstance(value, list):
            qd.setlist(key, [str(v) for v in value])
        elif value is None:
            qd[key] = ""
        else:
            qd[key] = str(value)
    return qd


# =============================================================================
# Assertion checkers
#
# Each checker has signature (result, expected) -> (ok: bool, detail: str).
# `result` is either the engine's dict or the _CRASH sentinel. detail is a short
# "expected X | actual Y" string used to build the greppable failure message.
# Checkers must NEVER raise — a bad read becomes (False, "<clear reason>").
# =============================================================================

def _names_of_states(result):
    """skin_states is a list of {state, ...} dicts; pull the state-name strings."""
    states = result.get("skin_states", []) if isinstance(result, dict) else []
    names = []
    for s in states:
        if isinstance(s, dict) and "state" in s:
            names.append(s["state"])
    return names


def _check_error(result, expected):
    actual = result.get("error", False)
    return actual == expected, f"expected error={expected} | actual error={actual}"


def _check_skin_type(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("skin_type")
    return actual == expected, f"expected skin_type={expected!r} | actual {actual!r}"


def _check_recommendation_mode(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    rec = result.get("recommendation")
    if not isinstance(rec, dict):
        return False, f"expected recommendation.mode={expected!r} | actual no recommendation dict"
    actual = rec.get("mode")
    return actual == expected, f"expected recommendation.mode={expected!r} | actual {actual!r}"


def _check_phased_reason(result, expected):
    """E-6 (D-1): why the routine is phased: "barrier_state", "concern_conflict" or null."""
    actual = result.get("phased_reason")
    return actual == expected, f"expected phased_reason={expected!r} | actual {actual!r}"


def _check_red_flag_families(result, expected):
    """E-2 (D-2): red-flag families matched, in order; [] means no red flag."""
    red_flag = result.get("red_flag")
    actual = red_flag["families"] if red_flag else []
    return actual == expected, f"expected red_flag_families={expected!r} | actual {actual!r}"


def _check_basics_only(result, expected):
    """E-2 (D-2): the routine is limited to cleanser, moisturiser and SPF."""
    rec = result.get("recommendation", {})
    actual = bool(rec.get("basics_only"))
    if actual and expected:
        types = {step["type"] for slot in ("morning", "night") for step in rec.get(slot, [])}
        if not types <= {"Cleanser", "Moisturizer", "SPF"}:
            return False, f"basics_only routine has other steps: {sorted(types)}"
    return actual == expected, f"expected basics_only={expected!r} | actual {actual!r}"


def _check_pregnancy_safe(result, expected):
    """E-3 (D-3): True when no pregnancy_safe=False ingredient is in the routine."""
    from skin.logic import pregnancy_unsafe_keys
    found = sorted(pregnancy_unsafe_keys() & set(result.get("recommendation", {}).get("ingredient_keys", [])))
    return (not found) == expected, f"expected pregnancy_safe={expected!r} | unsafe keys {found}"


def _check_pregnancy_filter(result, expected):
    """E-15: the pregnancy filter is on (question "yes" or pregnancy words in the text)."""
    actual = bool(result.get("pregnancy_filter"))
    return actual == expected, f"expected pregnancy_filter={expected!r} | actual {actual!r}"


def _check_pregnancy_awareness(result, expected):
    """E-15: the one-line awareness text is shown."""
    actual = bool(result.get("pregnancy_awareness"))
    return actual == expected, f"expected pregnancy_awareness={expected!r} | actual {actual!r}"


def _check_camera_used(result, expected):
    """FC-4: at least one valid camera band reached the engine."""
    actual = bool((result.get("camera") or {}).get("used"))
    return actual == expected, f"expected camera_used={expected!r} | actual {actual!r}"


def _check_camera_after_hours(result, expected):
    """FC-4: the photo's shine stood in for the after-hours answer."""
    actual = bool((result.get("camera") or {}).get("after_hours_from_camera"))
    return actual == expected, f"expected camera_after_hours={expected!r} | actual {actual!r}"


def _check_camera_disagreements(result, expected):
    """FC-4: the signals where the photo and the answers disagree, in order."""
    actual = [d["signal"] for d in (result.get("camera") or {}).get("disagreements", [])]
    return actual == expected, f"expected camera_disagreements={expected!r} | actual {actual!r}"


def _check_confidence_score(result, expected):
    """SA-2 / FC-4: the exact 0-100 confidence score."""
    actual = (result.get("confidence") or {}).get("score")
    return actual == expected, f"expected confidence_score={expected!r} | actual {actual!r} ({result.get('confidence')})"


def _check_confidence_penalty(result, expected):
    """SA-3: sleep left recommended_fields, so a missing sleep answer costs nothing."""
    actual = result.get("confidence_penalty")
    return actual == expected, f"expected confidence_penalty={expected!r} | actual {actual!r}"


def _check_mark_tendency(result, expected):
    """SA-3 (RS-11 Q6): the normalized dark-mark tendency."""
    actual = result.get("mark_tendency")
    return actual == expected, f"expected mark_tendency={expected!r} | actual {actual!r}"


def _notes(result):
    return result.get("recommendation", {}).get("notes", [])


def _check_notes_include(result, expected):
    """Each expected substring appears in some recommendation note."""
    missing = [e for e in expected if not any(e in note for note in _notes(result))]
    return not missing, f"expected notes to mention {expected} | MISSING {missing} | notes {_notes(result)}"


def _check_notes_exclude(result, expected):
    found = [e for e in expected if any(e in note for note in _notes(result))]
    return not found, f"expected notes not to mention {expected} | FOUND {found}"


def _check_morning_keys_include(result, expected):
    """E-16: keys in the (standard) morning routine, e.g. the cleanser's active."""
    actual = (result.get("recommendation") or {}).get("morning_keys") or []
    missing = [k for k in expected if k not in actual]
    return not missing, f"expected morning_keys to include {expected} | MISSING {missing} | actual {actual}"


def _check_suggest_face_scan(result, expected):
    """CAM-1: the confidence card suggests the camera ("Not sure" answers or low confidence)."""
    actual = (result.get("confidence") or {}).get("suggest_face_scan")
    return actual == expected, f"expected suggest_face_scan={expected} | actual {actual} ({result.get('confidence')})"


def _check_next_goal_exclude(result, expected):
    """E-16: substrings (case-insensitive) that must not appear in the next goal."""
    goal = (result.get("next_goal") or "").lower()
    found = [e for e in expected if e.lower() in goal]
    return not found, f"expected next_goal not to mention {expected} | FOUND {found} | next_goal {result.get('next_goal')!r}"


def _check_confidence_level(result, expected):
    """SA-2: high (80+), moderate (60-79) or low (under 60)."""
    actual = (result.get("confidence") or {}).get("level")
    return actual == expected, f"expected confidence_level={expected!r} | actual {actual!r} ({result.get('confidence')})"


def _check_conflict_detected(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("conflict_detected")
    return actual == expected, f"expected conflict_detected={expected} | actual {actual}"


def _check_show_confidence_warning(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("show_confidence_warning")
    return actual == expected, f"expected show_confidence_warning={expected} | actual {actual}"


def _check_primary_concern(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    top = result.get("top_concerns", [])
    if not top:
        return False, f"expected primary_concern={expected!r} | actual top_concerns was empty"
    actual = top[0]
    return actual == expected, f"expected primary_concern={expected!r} | actual {actual!r} (top={top})"


def _check_top_concerns(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("top_concerns", [])
    return actual == expected, f"expected top_concerns=={expected} | actual {actual}"


def _check_top_concerns_include(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("top_concerns", [])
    missing = [c for c in expected if c not in actual]
    ok = not missing
    return ok, f"expected ⊆ {expected} | actual {actual} | MISSING {missing}"


def _check_top_concerns_exclude(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("top_concerns", [])
    present = [c for c in expected if c in actual]
    ok = not present
    return ok, f"expected none of {expected} | actual {actual} | PRESENT {present}"


def _check_top_concerns_include_in_order(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = result.get("top_concerns", [])
    # Every expected item must be present AND appear in the given relative order.
    missing = [c for c in expected if c not in actual]
    if missing:
        return False, f"expected in-order {expected} | actual {actual} | MISSING {missing}"
    positions = [actual.index(c) for c in expected]
    ok = positions == sorted(positions)
    return ok, f"expected in-order {expected} | actual {actual} | positions {positions}"


def _check_skin_states_include(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    names = _names_of_states(result)
    missing = [s for s in expected if s not in names]
    ok = not missing
    return ok, f"expected states ⊆ {expected} | actual {names} | MISSING {missing}"


def _check_skin_states_exclude(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    names = _names_of_states(result)
    present = [s for s in expected if s in names]
    ok = not present
    return ok, f"expected none of {expected} | actual states {names} | PRESENT {present}"


def _check_missing_fields_include(result, expected):
    # missing_fields only exists on the error dict; absence -> empty list.
    actual = result.get("missing_fields", []) if isinstance(result, dict) else []
    missing = [f for f in expected if f not in actual]
    ok = not missing
    return ok, f"expected missing_fields ⊇ {expected} | actual {actual} | MISSING {missing}"


def _check_issues_include(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    issues = result.get("issues", []) or []
    issues_lower = [str(i).lower() for i in issues]
    not_found = []
    for substring in expected:
        needle = str(substring).lower()
        if not any(needle in issue for issue in issues_lower):
            not_found.append(substring)
    ok = not not_found
    return ok, f"expected substrings {expected} | NOT FOUND {not_found} | actual issues {issues}"


def _check_plain_text_signals_detected(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    actual = bool(result.get("plain_text_signals"))
    return actual == expected, f"expected plain_text_signals_detected={expected} | actual {actual}"


def _routine_key_lists(result):
    """(all_keys, nights): every ingredient key in the routine, and each single night's keys."""
    rec = result.get("recommendation") or {}
    keys = list(rec.get("ingredient_keys", []))
    nights = []
    if rec.get("mode") == "phased":
        for phase in rec.get("phases", []):
            keys += [k for k in phase.get("ingredient_keys", []) if k not in keys]
            nights.append(phase.get("night_keys", []))
    else:
        nights.append(rec.get("night_keys", []))
    return keys, nights


def _keys_missing(result):
    """A routine without key lists would make the key checkers pass vacuously."""
    rec = result.get("recommendation") or {}
    routines = rec.get("phases", []) if rec.get("mode") == "phased" else [rec]
    if not routines or any("night_keys" not in r or "ingredient_keys" not in r for r in routines):
        return f"recommendation (mode {rec.get('mode')!r}) exposes no ingredient key lists"
    return None


def _check_routine_keys_include(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    if _keys_missing(result):
        return False, _keys_missing(result)
    keys, _ = _routine_key_lists(result)
    missing = [k for k in expected if k not in keys]
    return not missing, f"expected routine keys ⊇ {expected} | actual {keys} | MISSING {missing}"


def _check_routine_keys_exclude(result, expected):
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    if _keys_missing(result):
        return False, _keys_missing(result)
    keys, _ = _routine_key_lists(result)
    present = [k for k in expected if k in keys]
    return not present, f"expected none of {expected} in routine keys | actual {keys} | PRESENT {present}"


def _check_same_night_exclude(result, expected):
    """The listed keys must never ALL appear on one night (standard night or any phase night)."""
    if result.get("error"):
        return False, f"engine returned error: {result.get('message', '')}"
    if _keys_missing(result):
        return False, _keys_missing(result)
    _, nights = _routine_key_lists(result)
    clashes = [night for night in nights if all(k in night for k in expected)]
    return not clashes, f"expected {expected} never on one night | clashing nights {clashes}"


def _check_no_crash(result, expected):
    # Satisfied as long as the engine returned a dict (did not raise). The crash
    # case is represented by the _CRASH sentinel, handled before checkers run, so
    # if we reach here with a dict the engine did not crash.
    ok = isinstance(result, dict)
    return ok, "engine returned a result (no crash)" if ok else "engine did not return a dict"


# Dispatch table: assertion key -> checker. Any "expected" key NOT here is
# reported as an unhandled assertion (loud, but does not fail the case).
CHECKERS = {
    "error":                         _check_error,
    "skin_type":                     _check_skin_type,
    "recommendation_mode":           _check_recommendation_mode,
    "phased_reason":                 _check_phased_reason,
    "red_flag_families":             _check_red_flag_families,
    "basics_only":                   _check_basics_only,
    "pregnancy_safe":                _check_pregnancy_safe,
    "pregnancy_filter":              _check_pregnancy_filter,
    "pregnancy_awareness":           _check_pregnancy_awareness,
    "confidence_penalty":            _check_confidence_penalty,
    "confidence_level":              _check_confidence_level,
    "confidence_score":              _check_confidence_score,
    "camera_used":                   _check_camera_used,
    "camera_after_hours":            _check_camera_after_hours,
    "camera_disagreements":          _check_camera_disagreements,
    "mark_tendency":                 _check_mark_tendency,
    "notes_include":                 _check_notes_include,
    "notes_exclude":                 _check_notes_exclude,
    "morning_keys_include":          _check_morning_keys_include,
    "next_goal_exclude":             _check_next_goal_exclude,
    "suggest_face_scan":             _check_suggest_face_scan,
    "conflict_detected":             _check_conflict_detected,
    "show_confidence_warning":       _check_show_confidence_warning,
    "primary_concern":               _check_primary_concern,
    "top_concerns":                  _check_top_concerns,
    "top_concerns_include":          _check_top_concerns_include,
    "top_concerns_exclude":          _check_top_concerns_exclude,
    "top_concerns_include_in_order": _check_top_concerns_include_in_order,
    "skin_states_include":           _check_skin_states_include,
    "skin_states_exclude":           _check_skin_states_exclude,
    "missing_fields_include":        _check_missing_fields_include,
    "issues_include":                _check_issues_include,
    "plain_text_signals_detected":   _check_plain_text_signals_detected,
    "no_crash":                      _check_no_crash,
    "routine_keys_include":          _check_routine_keys_include,
    "routine_keys_exclude":          _check_routine_keys_exclude,
    "same_night_exclude":            _check_same_night_exclude,
}


# =============================================================================
# The TestCase
# =============================================================================

class EngineCorpusTest(TestCase):
    """
    Runs every corpus case as a subTest so ALL failures report in one pass.

    TestCase (not SimpleTestCase): run_skin_engine READS content tables via
    db_access, and SimpleTestCase forbids all DB access (DatabaseOperationForbidden).
    TestCase gives us a transactional test database — separate from the dev DB — and
    we SEED the engine's content into it once in setUpTestData. Because TestCase
    wraps the class in a transaction that is rolled back at teardown (and does NOT
    truncate between test methods), the dev database is never read, mutated, or
    wiped, and the seeded content is visible to every case.
    """

    corpus = []
    load_error = None

    # Accumulators for the end-of-run summary.
    summary = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "per_category_fail": {},
        "unhandled_keys": [],   # list of "key in CASE-ID"
        "skipped_null": 0,      # assertions skipped because expected value was null
    }

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Load the corpus once (file IO only, no DB). A missing/malformed corpus
        # is a single, clear failure (in test_corpus_loaded) rather than 200
        # confusing errors.
        try:
            with open(CORPUS_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            # Accept either a top-level list or {"cases": [...]}.
            cls.corpus = data["cases"] if isinstance(data, dict) and "cases" in data else data
        except Exception as exc:  # noqa: BLE001 - report any load failure verbatim
            cls.load_error = f"{type(exc).__name__}: {exc}"
            cls.corpus = []

    @classmethod
    def setUpTestData(cls):
        """
        Seed the engine's content into the transactional test database ONCE.

        setUpTestData runs inside the class-level transaction TestCase opens, so
        these rows are visible to every test method and rolled back at class
        teardown — the dev DB is untouched. load_initial_data only writes rows
        (idempotent get_or_create), so it is safe to run in the test DB.

        Demo products are intentionally NOT seeded: the engine's logic does not
        read the Product table (products are surfaced later in the view layer), so
        the corpus cases need no products.
        """
        # verbosity=0 keeps the seeder's per-table chatter out of the test output.
        call_command("load_initial_data", verbosity=0)

        # db_access caches content in a module-level dict. Clear it after seeding
        # so the first engine call reads the freshly seeded rows rather than any
        # cache warmed (empty) earlier in the process. Best-effort: if the helper
        # is absent or renamed, seeding still happened, so we ignore failure.
        try:
            from skin.db_access import clear_all_caches
            clear_all_caches()
        except Exception:  # noqa: BLE001 - cache clear is a safety net, not required
            pass

    def _selected_cases(self):
        """Apply optional ONLY_ID / ONLY_CATEGORY focus filters."""
        cases = self.corpus
        if ONLY_ID:
            cases = [c for c in cases if c.get("id") == ONLY_ID]
        if ONLY_CATEGORY:
            cases = [c for c in cases if str(c.get("category", "")).startswith(ONLY_CATEGORY)]
        return cases

    def test_corpus_loaded(self):
        """Fail loudly (once) if the corpus file is missing or unreadable."""
        if self.load_error is not None:
            self.fail(
                f"Could not load corpus at {CORPUS_PATH}: {self.load_error}. "
                "Place the JSON corpus there (operator step)."
            )
        self.assertTrue(self.corpus, f"Corpus at {CORPUS_PATH} is empty.")

    def test_engine_corpus(self):
        """Run every (selected) case; assert only the keys present in 'expected'."""
        if self.load_error is not None:
            self.skipTest(f"corpus did not load: {self.load_error}")

        cases = self._selected_cases()

        for case in cases:
            case_id = case.get("id", "<no-id>")
            category = case.get("category", "<no-category>")
            intent = case.get("intent", "")
            expected = case.get("expected", {}) or {}

            with self.subTest(id=case_id, category=category):
                self.summary["total"] += 1

                # Run the engine crash-safely. A raised exception is ALWAYS a
                # reported failure — the contract is a clean {error:True} dict,
                # never an exception, even for adversarial input.
                qd = build_query_dict(case.get("input", {}))
                try:
                    result = run_skin_engine(qd)
                except Exception as exc:  # noqa: BLE001 - report, never propagate
                    result = _CRASH
                    crash_repr = f"{type(exc).__name__}: {exc}"
                else:
                    crash_repr = None

                failures = []

                for key, exp_value in expected.items():
                    # Unknown assertion key: record it loudly, do not fail on it.
                    if key not in CHECKERS:
                        self.summary["unhandled_keys"].append(f"{key} in {case_id}")
                        continue

                    # null expected value = "unknown, don't assert" -> skip.
                    if exp_value is None:
                        self.summary["skipped_null"] += 1
                        continue

                    # If the engine crashed, every assertion for this case fails
                    # with the crash detail (no_crash included).
                    if result is _CRASH:
                        failures.append(f"{key} | ENGINE CRASHED: {crash_repr}")
                        continue

                    ok, detail = CHECKERS[key](result, exp_value)
                    if not ok:
                        failures.append(f"{key} | {detail}")

                if failures:
                    self.summary["failed"] += 1
                    self.summary["per_category_fail"][category] = (
                        self.summary["per_category_fail"].get(category, 0) + 1
                    )
                    # Greppable, multi-line message: id + category + intent header,
                    # then one line per failed assertion key.
                    header = f"[{case_id}] {category} | intent: {intent}"
                    body = "\n    ".join(failures)
                    self.fail(f"{header}\n    {body}")
                else:
                    self.summary["passed"] += 1

    @classmethod
    def tearDownClass(cls):
        # Print the bug-surface summary once, after all subTests have run.
        s = cls.summary
        lines = [
            "",
            "=" * 70,
            "ENGINE CORPUS SUMMARY  (a failure = engine/corpus DISAGREEMENT; triage)",
            "=" * 70,
            f"  total cases run : {s['total']}",
            f"  passed          : {s['passed']}",
            f"  failed          : {s['failed']}",
            f"  null assertions skipped : {s['skipped_null']}",
        ]

        if s["per_category_fail"]:
            lines.append("  failures by category:")
            for category in sorted(s["per_category_fail"]):
                lines.append(f"    {category}: {s['per_category_fail'][category]}")
        else:
            lines.append("  failures by category: none")

        if s["unhandled_keys"]:
            lines.append(f"  UNHANDLED assertion keys ({len(s['unhandled_keys'])}):")
            for entry in s["unhandled_keys"]:
                lines.append(f"    unhandled assertion key: {entry}")
        else:
            lines.append("  unhandled assertion keys: none")

        lines.append("=" * 70)
        # Use plain print so the summary shows regardless of the test runner's
        # buffering of self.stdout; flush to keep it adjacent to the results.
        print("\n".join(lines), flush=True)

        super().tearDownClass()
