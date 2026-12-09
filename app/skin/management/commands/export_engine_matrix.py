"""
SA-1: export the engine's outcome matrix for a dermatologist to review.

Runs the engine on every combination of the single-choice answers (concerns
"none", no free text), plus a seeded random sample that adds 1-3 concerns and a
free-text phrase. Results are grouped by outcome signature: the routine a
person is given (mode, red flags, pregnancy swap, the morning and night steps
of every phase, and the routine notes).
Each row is one routine, with how many answer sets get it, the skin types,
states and top concerns that lead to it (most common first), and one example,
so the doctor can judge "is this routine right for these people?" once per
routine. (Grouping by the ordered top-3 concerns too gave 10,000+ rows.)

Writes engine_matrix.csv and engine_matrix.html with empty "doctor's verdict"
and "doctor's notes" columns.

    docker compose run --rm -v "<repo>/docs:/docs" app sh -c \\
        "python manage.py export_engine_matrix --out /docs/review"
"""

import csv
import html
import itertools
import random
from collections import Counter, OrderedDict
from pathlib import Path

from django.core.management.base import BaseCommand
from django.http import QueryDict

from skin.logic import run_skin_engine

SINGLE_CHOICE = OrderedDict([
    ("after_wash", ("tight", "normal", "oily")),
    ("after_hours", ("dry", "normal", "oily_tzone", "very_oily")),
    ("pores", ("not_visible", "visible", "very_visible")),
    ("flaky", ("no", "seasonal", "sometimes", "yes_often")),
    ("reaction", ("fine", "slight", "redness", "burning")),
    ("experience", ("none", "basic", "intermediate", "advanced")),
    ("age_group", ("teen", "adult_20_27", "adult_28_35", "adult_35_plus", "unknown")),
    ("sun_exposure", ("low_sun", "medium_sun", "high_sun")),
    ("mark_tendency", ("none", "fades", "lingers", "unsure")),
    ("pregnancy", ("no", "yes", "prefer_not")),
])
CONCERNS = ("acne", "pigmentation", "dullness", "dryness", "excess_oil", "sensitivity", "dark_circles", "comedones", "aging")
FREE_TEXT = (
    "",
    "My skin gets oily by lunch.",
    "I have dark marks from old pimples that won't fade.",
    "My under-eyes always look dark.",
    "My face itches and gets red after a new cream.",
    "Painful cystic acne on my jaw.",
    "A doctor gave me a steroid cream.",
    "Small itchy bumps on my forehead, maybe fungal acne.",
)
COLUMNS = (
    "id", "answer_sets", "share", "skin_types", "skin_states", "top_concerns", "mode", "red_flags", "pregnancy_safe",
    "phase1_morning", "phase1_night", "phase2_morning", "phase2_night", "phase3_morning", "phase3_night",
    "notes", "example_input", "doctors_verdict", "doctors_notes",
)


REVIEW_COLUMNS = ("doctors_verdict", "doctors_notes")
PHASE_COLUMNS = tuple(f"phase{n}_{time}" for n in (1, 2, 3) for time in ("morning", "night"))
WIDE_COLUMNS = PHASE_COLUMNS + ("notes",)


def _cell(value):
    """Keep spreadsheet apps from reading a cell as a formula (CSV injection)."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def _query(answers):
    q = QueryDict(mutable=True)
    for key, value in answers.items():
        if isinstance(value, (list, tuple)):
            q.setlist(key, list(value))
        elif value:
            q[key] = value
    return q


def _steps(steps):
    return " | ".join(f"{s.get('type', '')}: {s.get('instruction', '')}" for s in steps)


def _outcome(result):
    """(signature, display row) for one engine result."""
    rec = result.get("recommendation", {})
    # Standard routines fill the phase-1 columns; phased plans fill one pair per phase.
    phases = rec.get("phases") or [rec]
    mode = rec.get("mode", "")
    if result.get("phased_reason"):
        mode = f"{mode} ({result['phased_reason']}, {len(rec.get('phases') or [])} phases)"
    if rec.get("basics_only"):
        mode += " (basics only)"
    red_flags = ", ".join((result.get("red_flag") or {}).get("families", []))
    profile = {
        "skin_types": result.get("skin_type", ""),
        "skin_states": ", ".join(s["state"] for s in result.get("skin_states", [])) or "none",
        "top_concerns": ", ".join(result.get("top_concerns", [])) or "none",
    }
    row = {
        "mode": mode,
        "red_flags": red_flags,
        "pregnancy_safe": "yes" if result.get("pregnancy") == "yes" else "",
        "notes": " | ".join(rec.get("notes", [])),
    }
    for number in (1, 2, 3):
        phase = phases[number - 1] if number <= len(phases) else {}
        row[f"phase{number}_morning"] = _steps(phase.get("morning", []))
        row[f"phase{number}_night"] = _steps(phase.get("night", []))
    signature = (mode, red_flags, row["pregnancy_safe"]) + tuple(row[c] for c in PHASE_COLUMNS) + (row["notes"],)
    return signature, row, profile


def _tally(counter, limit=5):
    """'Oily (120), Combination (4)': the most common values first."""
    shown = [f"{value} ({count})" for value, count in counter.most_common(limit)]
    if len(counter) > limit:
        shown.append(f"+{len(counter) - limit} more")
    return "; ".join(shown)


def _example(answers):
    parts = [f"{k}={','.join(v) if isinstance(v, (list, tuple)) else v}" for k, v in answers.items() if v]
    return "; ".join(parts)


class Command(BaseCommand):
    help = "SA-1: export the engine outcome matrix (CSV and HTML) for dermatologist review."

    def add_arguments(self, parser):
        parser.add_argument("--out", default="docs/review", help="Output folder.")
        parser.add_argument("--samples", type=int, default=20000, help="Random answer sets with concerns and free text.")
        parser.add_argument("--seed", type=int, default=2026)
        parser.add_argument("--max-combos", type=int, default=0, help="Stop the exhaustive pass early (tests only).")

    def handle(self, *args, **options):
        groups = {}
        runs = errors = 0

        def record(answers):
            nonlocal runs, errors
            result = run_skin_engine(_query(answers))
            runs += 1
            if result.get("error"):
                errors += 1
                return
            signature, row, profile = _outcome(result)
            group = groups.get(signature)
            if group is None:
                group = groups[signature] = {"row": row, "count": 0, "example": _example(answers),
                                             "profiles": {key: Counter() for key in profile}}
            group["count"] += 1
            for key, value in profile.items():
                group["profiles"][key][value] += 1

        keys = list(SINGLE_CHOICE)
        for index, values in enumerate(itertools.product(*SINGLE_CHOICE.values())):
            if options["max_combos"] and index >= options["max_combos"]:
                break
            record(dict(zip(keys, values), concerns=["none"]))
        exhaustive = runs

        rng = random.Random(options["seed"])
        for _ in range(options["samples"]):
            answers = {key: rng.choice(values) for key, values in SINGLE_CHOICE.items()}
            answers["concerns"] = rng.sample(CONCERNS, rng.randint(1, 3))
            answers["plain_text_input"] = rng.choice(FREE_TEXT)
            record(answers)

        rows = []
        ordered = sorted(groups.values(), key=lambda g: (-g["count"], g["row"]["mode"], g["row"]["red_flags"], g["row"]["pregnancy_safe"],
                                                         *(g["row"][c] for c in PHASE_COLUMNS), g["row"]["notes"]))
        grouped = runs - errors
        phased = sum(g["count"] for g in groups.values() if g["row"]["mode"].startswith("phased"))
        phased_share = f"{100 * phased / grouped:.1f}%" if grouped else "0%"
        for number, group in enumerate(ordered, 1):
            tallies = {key: _tally(counter) for key, counter in group["profiles"].items()}
            rows.append(dict(group["row"], **tallies, id=f"M-{number:04d}", answer_sets=group["count"],
                             share=f"{100 * group['count'] / grouped:.2f}%", example_input=group["example"],
                             doctors_verdict="", doctors_notes=""))

        out = Path(options["out"])
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "engine_matrix.csv", "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows({key: _cell(value) for key, value in row.items()} for row in rows)
        (out / "engine_matrix.html").write_text(self._html(rows, exhaustive, runs - exhaustive, phased_share), encoding="utf-8")
        self.stdout.write(f"{runs} engine runs ({exhaustive} exhaustive, {runs - exhaustive} sampled, {errors} errors) "
                          f"-> {len(rows)} distinct routines, phased share {phased_share}, in {out.resolve()}")

    def _html(self, rows, exhaustive, sampled, phased_share="n/a"):
        head = "".join(f"<th>{html.escape(c.replace('_', ' '))}</th>" for c in COLUMNS)

        def td(column, value):
            css = ' class="review"' if column in REVIEW_COLUMNS else ' class="wide"' if column in WIDE_COLUMNS else ""
            return f"<td{css}>{html.escape(str(value))}</td>"

        body = "\n".join("<tr>" + "".join(td(c, row[c]) for c in COLUMNS) + "</tr>" for row in rows)
        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Skin engine outcome matrix</title>
<style>body{{font:13px system-ui,sans-serif;margin:16px}}table{{border-collapse:collapse}}
th,td{{border:1px solid #ccc;padding:4px 6px;vertical-align:top;text-align:left}}th{{background:#f3f3f3;position:sticky;top:0}}
td.wide{{min-width:320px}}td.review{{min-width:140px;background:#fffbe6}}</style>
</head><body>
<h1>Skin engine outcome matrix (SA-1)</h1>
<p>{exhaustive} answer sets cover every single-choice combination (no concerns, no free text), and {sampled} more add random
concerns and a free-text phrase. They lead to {len(rows)} distinct routines, most common first. Each row is one routine, with how many
answer sets get it, the skin types, states and top-3 concerns that lead to it (counts in brackets), and one example answer set.
Standard routines are in the phase-1 columns; phased plans show all three phases. {phased_share} of answer sets get a
phased plan. Please fill in the doctor's verdict (OK / change / unsafe) and notes, in the CSV or here.</p>
<table><thead><tr>{head}</tr></thead><tbody>
{body}
</tbody></table></body></html>
"""
