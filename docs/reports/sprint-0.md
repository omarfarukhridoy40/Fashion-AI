# Sprint 0 report — Reconcile and green build

**Date:** 9 December 2026 · **Run by:** Claude Code, unattended, with the owner's pre-approval for R-1, R-2, T-1, T-2, T-3, O-4, T-4, T-5 · **Plan:** `docs/plans/sprint-0.md`

## Result in one paragraph

All eight approved items are done. The local work is on GitHub `main` (R-2). Every green-build fix is on `sprint-0/green-build`, one commit per item, pushed and **not merged**. On that branch, Docker (Python 3.11 + Postgres 16) and a local copy of the CI job both pass `check`, flake8 and the full test suite (**206/206**). The one thing not yet proven is the real GitHub Actions run, which needs a PR (see "What you need to do"). GitHub `main` is **red** until the branch is merged, because the R-2 push ran the old CI.

## What was done

| Item | Where | Commit | Outcome |
|---|---|---|---|
| R-1 | — | — | Brief §2/§2.1 confirmed against the files and re-run in Docker on Postgres 16: identical results (204/206, 4 × W292, test ImportError). Only difference: Docker ran Python 3.10.16. Recorded in brief §2.1. |
| R-2 | `chore/reconcile-local-work` → `main` | `1f48038` skin work, `c2ddc25` docs, merge `4807392` | `logic.py`, `models.py`, migration 0003, `load_initial_data.py`, `skin/tests/` committed. `REPORT.md` and `test_output.txt` moved to `docs/archive/`. Brief, master plan, Sprint 0 plan and `CLAUDE.md` added. `db.sqlite3` and `__pycache__` untracked. Merged with `--no-ff` and pushed (`415939a..4807392`). No PR, per your git rules for this session. |
| T-1 | `sprint-0/green-build` | `adc891a` | Deleted `app/skin/tests.py`. `manage.py test` now discovers the corpus. |
| T-2 | same | `8a46ea2` | Final newline added to the 4 W292 files. Nothing else reformatted. |
| T-3 | same | `5502393` | `postgres:16` service (health-checked) and `DB_*` env vars in the `django` CI job. The password is a throwaway CI-only value. |
| O-4 | same | `0b238eb` | Dockerfile now `python:3.11-alpine` (resolves to 3.11.18). |
| T-4 | same | `a154a72` | **Kept** `app/.flake8` (the brief's fallback). Reason: CI would work without it (flake8 7 finds the root `.flake8` from `app/`), but `docker compose` mounts only `./app`, so inside the container flake8 would lose its config and report about 695 errors. That would break the standard lint command in `CLAUDE.md`. Added a comment to the file explaining this. |
| T-5 | same | `f82a8e9` | C-003 → `standard`, F-099 → `['pigmentation','acne','sensitivity']`, both as the brief prescribes, with the reason written into each case's `notes`. The other 15 June rewrites were re-checked; one-line verdicts in `docs/archive/corpus-triage.md`. **206/206.** |

Sprint 0 docs (this report, the brief update and the research files) are in one extra `docs:` commit on the same branch, so they merge together with it.

## Test, lint and CI results

| Check | `main` before (R-1) | `sprint-0/green-build`, Docker (Py 3.11.18, PG 16) | `sprint-0/green-build`, local CI simulation |
|---|---|---|---|
| `manage.py check` | ✅ | ✅ | ✅ |
| `makemigrations --check` | ✅ | ✅ | — |
| `flake8 .` | ❌ 4 × W292 | ✅ | ✅ |
| `manage.py test` | ❌ ImportError | ✅ 206/206 | ✅ 206/206 |
| GitHub Actions | ❌ run for `4807392` failed at flake8 (docker job passed) | not triggered (CI runs only on `main` pushes and PRs into `main`) | |

*Local CI simulation:* a `python:3.11` container and a `postgres:16` container on one Docker network, running the same steps as `ci.yml` (pip install, `check`, `flake8 .`, `test` from `app/`). It's close to the GitHub runner but not identical (Debian image rather than `ubuntu-latest`).

## Skipped, and why

| What | Why |
|---|---|
| **OPS-0** (staging on Render) | It's part of Sprint 0 in the master plan, but it needs your Render account and DNS login, and it wasn't on the approved list. |
| **Opening a PR** for `sprint-0/green-build` | You said push the branch and don't merge it. Opening a PR is a public action you didn't ask for. It's needed to finish T-3's "done when". |
| **C-084** | Waits for D-5, as the brief says. It currently passes on its June-rewritten expectation; the verdict in the triage file says it's a real defect. |

Nothing failed twice, and no action was blocked by the classifier. The project's own PreToolUse hook ("Fact-Forcing Gate") asked for a justification before many edits and commands; each time I gave it and continued.

## Findings you should know about

1. **New engine defect: keyword matching is substring-based** (`skin/logic.py`, `extract_plain_text_signals`). "tired" matches `red` (adds a sensitivity signal), and singular and plural forms both count. Proposed as **E-13** in brief §10 (not built).
2. **"dark spots from old acne" still adds acne score** through the bare `acne` keyword, even though the user is describing marks. Clinical-content question, folded into E-13.
3. **Dehydration crowded out of the top 3** shows up in C-084, F-105 and F-179, not only C-084. This strengthens the case for D-5.
4. **Ties in `get_top_concerns` are broken by dict order** (F-140 has a four-way tie at 4). Deterministic but undocumented.
5. Existing developer databases still hold pre-September content (`get_or_create` never updates). That's E-1, unchanged.

## Research (after Sprint 0)

Both research tasks ran after Sprint 0 was finished. They are files only, with no code changes. Each was written by a research agent; I spot-checked the code claims myself. They're ready for your "review RS-x" step.

**RS-11, `docs/research/RS-11-questions.md`** (proposed questionnaire):
- Current-form problems, confirmed in `skin_form.html` and `logic.py`:
  - the `reaction` option "redness, bumps or breakouts" labels acne-prone users as sensitive, which removes acids from their routine;
  - the age labels "28–35" and "35 or older" overlap at 35;
  - the default `adult_25_35` is invalid (E-8);
  - there is no pregnancy item and no dark-mark item.
- Proposes 12 items. It keeps the existing field names, so stored `raw_input` and the corpus still work. It adds `mark_tendency` ("do marks linger after a pimple?"), an optional `pregnancy` item and an `unknown` age value.
- **Recommends a dark-mark question instead of the Fitzpatrick-style question SA-3 names.** Fitzpatrick measures burning and tanning, which handles South Asian skin poorly. 🟨 your call.
- Drops `sleep`, which must also come out of `recommended_fields`, or every user takes a +5 confidence penalty.
- Proposes about 20 new corpus cases and a `questionnaire_version` field.
- Caveats:
  - no study validates the blotting-paper test (marked UNVERIFIED);
  - Baumann and SS-10 wording isn't copied because of licensing;
  - about 4,500 words, longer than asked.

**RS-2, `docs/research/RS-2-clinical-evidence.md`** (30 disagreements with the seed). These three are engine problems, not seed-data problems, and I confirmed each in `skin/logic.py`:
1. **`logic.py:925`:** oily, non-dehydrated, non-sensitive users get a "Gel cleanser with Salicylic Acid 0.5–1%" from day one, morning and night. It's plain text, not the `salicylic_acid` key, so the E-3 pregnancy filter as planned won't catch it.
2. **`logic.py:987` + `:1045`:** a non-beginner with acne and aging in the top 3 can get salicylic acid toner **and** retinol on the same night. Irritation risk, which on darker skin often leaves dark marks.
3. **`logic.py:991`:** the "barrier damage acne → azelaic acid" branch is dead code (it sits in the `else` of `if has_sensitivity or has_barrier_dmg`).

Other key points:
- The acne purge popup says "Do not stop" even though most acne routines contain no retinoid.
- First-line acne treatments (benzoyl peroxide, adapalene) are absent; benzoyl peroxide is listed only to avoid.
- The dark-circles timeline text contradicts the caffeine row.
- The SPF advice should point darker skin towards tinted, iron-oxide sunscreen.
- Azelaic acid 10% and tranexamic acid wording overstate the evidence.
- The turmeric mask is offered for pigmentation, but turmeric is an allergen and can stain or darken skin.

Most `pregnancy_safe` values hold up. Gaps: the ACOG page was cited secondhand, no Bangladesh DGDA position was found, and some items are marked UNVERIFIED. All of it is input for the dermatologist (SA-1/L-3), not a final clinical decision, and nothing was changed in the seed.

## What you need to do

1. **Open a PR** from `sprint-0/green-build` into `main` on GitHub. That triggers the real CI run that T-3 needs. If it's green, merge it; `main` goes green with it.
2. Decide whether **E-13** (keyword matching) joins the Sprint 1 backlog.
3. OPS-0 (staging deploy) when you're at the machine with Render access.

## Open questions

- **Q1:** Should "old acne", "acne marks" and "acne scars" map to pigmentation instead of acne? (Clinical content, needs healthcare review.)
- **Q2:** OK to add E-13 (word-boundary keyword matching) to Sprint 1?
- **Q3:** What tie-break rule for equal concern scores: user-selected first, then state-linked?
- **Q5 (RS-2, safety):** Fix the three engine issues above (salicylic cleanser outside the ingredient keys, salicylic acid + retinol on the same night, the dead azelaic branch) early in Sprint 1, alongside E-4? I've logged them as proposed **E-14** in brief §10.
- **Q6 (RS-11):** Replace the Fitzpatrick-style item in SA-3 with the dark-mark tendency question?
- **Q4:** Should CI also run `makemigrations --check`? The brief lists it as a done-check but CI doesn't run it. I didn't add it, because it's outside T-3's scope.
