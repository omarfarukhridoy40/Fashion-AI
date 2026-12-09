# Sprint 1 plan — Skin accuracy (engine v2)

Written 9 December 2026 by Claude Code (autonomous session). The owner pre-approved every item below and recorded the 12 decisions (D-1 … D-6, Q1 … Q6) on 9 December 2026; they are copied into `docs/PROJECT_BRIEF.md` §13 by the first commit.
Source of truth: `docs/PROJECT_BRIEF.md` §10, §12, §13 and `docs/MASTER_PLAN.md` §3 (Sprint 1).

## Order and approach

All work is on one branch, `sprint-1/skin-accuracy` (from `main` at `a5ed9f1`), one commit per item with the item ID in the message. The branch is pushed, not merged.

| # | Item | What I'll do | Verify with |
|---|---|---|---|
| 0 | Docs | Copy the decisions into brief §13 (dated 9 Dec 2026), mark E-2, E-3, E-6, E-7, E-9, E-13, E-14 decided in §10, rewrite SA-3 in MASTER_PLAN §3 (dark-mark question, not Fitzpatrick), move the decisions file to `docs/archive/`. | Docs only. |
| 1 | CI (Q4) | Add `makemigrations --check --dry-run` to the `django` job; bump `actions/checkout` and `actions/setup-python` to v7 (current majors, checked with `git ls-remote`). | YAML review; the real run happens on the PR. |
| 2 | E-14 a, b, c | (a) the oily-skin salicylic cleanser carries the `salicylic_acid` key; (b) a salicylic acid toner and retinol never share a night (peptides instead, plus a note; an active-free night cleanser when retinol is used); (c) remove the unreachable `has_barrier_dmg` → azelaic branch, with the reason in code. Standard routines start returning `ingredient_keys`, `morning_keys`, `night_keys`. | Failing tests first; new corpus checkers and cases; `healthcare-reviewer`, `django-reviewer`. |
| 3 | E-1 | `skin/content_sync.py` (create / update / retire by key, works with historical models), `load_initial_data --update [--dry-run]`, and data migration `0004` that applies the September review to an already-seeded DB (no-op on an empty DB). Frozen content snapshot for the migration. | Test: a DB seeded from the **pre-September** seed (recovered from `e487762`) plus the migration equals a fresh DB, row for row and in engine output for every corpus input. |
| 4 | E-4 | Every routine and phase returns `ingredient_keys`; SPF counts as `spf`; product matching uses keys; delete `_ingredient_keys_from_result`. | Tests: phased mode gets Centella and Panthenol products, every routine can show SPF products. |
| 5 | E-5 | Phased hero ingredients built from each phase's keys. | Test: two phased users with different routines see different heroes. |
| 6 | E-8 | Default `age_group` becomes `unknown`; unknown or invalid ages keep the aging gate closed and add no age boosts. | Corpus cases for missing and unknown age. |
| 7 | E-10 | Copy step dicts in `build_phase1_routine` before renumbering. | Failing test first. |
| 8 | E-11 | `FaceMask.is_fallback` (schema + data migration + seed); `masks.py` picks the flagged mask, then the first `safe_level=all` mask the user may use. | Tests. |
| 9 | E-12 | Fix the `seed_demo_products` help text. | — |
| 10 | E-13 + Q1 | Whole-word matching with plural folding and longest-phrase-first matching in `extract_plain_text_signals`; "old acne", "acne mark(s)", "acne scar(s)" map to pigmentation; prefix keywords (`irritat`, `dehydrat`) become whole words. Content via migration + seed. `healthcare-reviewer` decides the pitted-scar note. | Corpus cases for each fix; triage in `docs/archive/corpus-triage.md`. |
| 11 | E-6 (D-1) | Phased mode triggers on a Sensitized or Compromised Barrier state; the two sensitivity pairs stay as a backup. New `phased_reason` output. | Corpus E-category cases, triaged in writing. |
| 12 | E-7 (D-5 + Q3) | Dehydrated keeps `dehydration` in the top 3. Tie-break: user-selected, then state-linked, then a fixed order written in code and brief §7. | C-084, F-105, F-179 triaged. |
| 13 | E-9 (D-4) | Normal skin type for fully balanced answers; copy and masks updated. | New B-category cases; changed cases triaged. |
| 14 | E-2 (D-2) | Red-flag keywords → "see a dermatologist" banner and a basics-only routine (cleanser, moisturiser, SPF). The **Book a dermatologist** button renders only if its URL name resolves (it doesn't until Sprint 4). No masks or goal actives for red-flag results. | A corpus case per red-flag keyword. |
| 15 | E-3 (D-3) | Optional pregnancy question. **Yes** swaps every `pregnancy_safe=False` ingredient for a safe alternative in both modes, in goals and in the next-goal text; `caution` shows next to each ingredient for everyone. | Tests prove no unsafe key (salicylic cleanser included) for "yes" in standard and phased mode. |
| 16 | SA-3 | RS-11 questionnaire: reworded items, midday blotting check, `mark_tendency` (new), age `unknown`, sleep dropped from the form and from `recommended_fields`. | Corpus cases per RS-11 §7. |
| 17 | SA-2 | Confidence score 0–100 (missing answers, contradictions), shown on confirm and result pages; "Improve accuracy: add a face scan" text when low (no link: the route doesn't exist). | Tests. |
| 18 | SA-1 | `export_engine_matrix` command: every single-choice combination plus sampled concerns and free text, grouped by outcome signature; writes `docs/review/engine_matrix.csv` and `docs/review/engine_matrix.html` with a "doctor's verdict" column. | Run it; commit the output. |

Before every commit, in Docker: `flake8 .`, `check`, `makemigrations --check`, full test suite. Bugs get a failing test first. Every clinical content change is a data migration plus a `load_initial_data` update, reviewed by `healthcare-reviewer`. `django-reviewer` on each engine commit; `security-reviewer` on the final diff.

## Out of scope (skipped and reported)

- S-5 / S-10 (D-6): recorded now, built in Sprint 5.
- Moving skin goals to the result page and storing `questionnaire_version` (RS-11 open questions 4, 5 and 8): not in the decisions file.
- Any RS-2 content change not named in an item (BPO/adapalene, azelaic wording, SPF caution, purge text, phase lengths): dermatologist calls.
- OPS-0 / staging: needs a login.

## Stop rules

Skip and report an item if it needs a decision not in the decisions file, a login or a paid service; if it fails twice; if a `healthcare-reviewer` finding needs a clinical call; or if the classifier blocks an action. Then carry on with the next item.

## Finish

`docs/reports/sprint-1.md`, brief §2 and §10 updated, `/ecc:save-session`, push, open the PR (or give the compare link).
