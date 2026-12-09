# Sprint 1 report: skin accuracy

**Branch:** `sprint-1/skin-accuracy`, cut from `main` and pushed, not merged. Each item has its own commit, with the ID in the message.
**Run:** unattended, from the Sprint 1 instructions. Decisions come from `docs/archive/sprint-1-decisions.md` (brief §13).

**Totals:**
- 21 commits on top of `main`: 19 item commits, plus the decisions doc and this report.
- Engine corpus: **206 → 258 cases**, all passing.
- **141 tests** pass.
- Every commit passed the Docker gate: flake8 (150), `check`, `makemigrations --check` and the full suite.

Every item was done; none was skipped. Clinical and owner calls that the decisions file doesn't cover were **recorded, not applied**. They are listed under "Open questions", with a combined list at the end.

Corpus expectation changes each have a one-line reason in `docs/archive/corpus-triage.md`. The new cases are S1-001 to S1-052.

---

## CI (Q4): `5c6f4bf`
- CI runs `makemigrations --check`, and `actions/checkout` and `setup-python` moved to v7.

## E-14: `81c08cb`
- **Changes:**
  - The salicylic cleanser has an ingredient key.
  - BHA and retinol are never on the same night.
  - The dead azelaic branch is removed.
  - The night cleanser is active-free when a salicylic toner is used that night.
- **Reviewers:**
  - healthcare: APPROVE WITH NOTES, with the note and wording applied.
  - django: APPROVE WITH NOTES, applied (strict key checkers, the cache cleanup).
- **Open:**
  - Peptides only, or offer alternate-night retinol? The note now offers it.
  - The salicylic cleanser is used AM+PM from day 1, but the seed row says "PM, phase 3".
  - A salicylic toner is still offered to dehydrated users even though `dehydrated_safe=False`.

## E-1: `b598643`
- **Changes:** `content_sync`, migration 0004 and `load_initial_data --update`, so reviewed content reaches existing databases.
- **Reviewers:**
  - django: APPROVE WITH NOTES, applied (on_commit cache clear, cache-key test, MigrationExecutor test).
  - healthcare: not run. The reviewed September content ships unchanged, with no new clinical content.

## E-4: `8226b9c`
- **Changes:**
  - Routines and phases expose ingredient keys, with SPF as `spf`.
  - Product matching uses keys, and the label reverse map is gone.
- **Tests:** a key-exists test across the whole corpus.
- **Corpus:** S1-006 and S1-007.
- **Open:** with the salicylic cleanser keyed, a salicylic product card may show a toner. Check this against real product data.

## E-5: `49d8487`
- **Changes:** phased hero ingredients are built from each phase's own steps and rendered on the result page.
- **Tests:** `test_phased_heroes.py` (6).
- **Open:** the result page renders both the engine phases and `routine.py`'s `three_phase_plan`, and they disagree on where Phase 1 centella goes.

## E-8: `c5c968d`
- **Changes:**
  - A skipped or invalid age becomes `unknown`.
  - The aging gate is an allowlist.
- **Bug found:** before this, a skipped age put "aging" in the top concerns.
- **Tests:** 5.
- **Corpus:** S1-009 to S1-011.
- **Open:** the `anti_aging` skin goal has no age gate. This needs an owner and healthcare call.

## E-10: `76a253f` + `662846e`
- **Changes:** Phase 1 morning and night no longer share step dicts. A failing test was written first.
- **django review:** approved. A follow-up commit removed a dead branch and added a plan-level test.

## E-11: `d342b7d`
- **Changes:**
  - `FaceMask.is_fallback` replaces the hard-coded mask name (migrations 0005 and 0006).
  - The fallback now respects avoid_if, sensitivity and skin type.
- **django review:** one HIGH fixed: `--update` would have overridden an admin's chosen fallback.
- **Tests:** 8.
- **Open:** the LocMem cache is per process.

## E-12: `fc6d214`
- **Changes:** `seed_demo_products` now names the real seed command.
- **Tests:** 1.

## E-13 + Q1: `47fc721`
- **Changes:**
  - Whole-word keyword matching (plural folding, longest phrase first, no match across clauses).
  - "old acne", "acne marks" and "scars" map to pigmentation.
  - A pitted-scar dermatologist note.
  - Migration 0007.
- **Reviewers:**
  - django: HIGH fixed (Bengali vowel signs split words).
  - healthcare: APPROVE after fixes. HIGH fixed: "19 years old. Acne" was read as "old acne".
- **Corpus:**
  - 7 fuzz expectations triaged.
  - S1-012 to S1-016.
- **Tests:** 17.
- **Open:**
  - Should "pustule" be a red flag?
  - Steroid-misuse and misspelling keywords are deferred.

## E-6 (D-1): `57bc2fb`
- **Changes:**
  - A Sensitized or Compromised Barrier state triggers phased mode, with concern pairs as a backup.
  - New `phased_reason` field.
- **django review:** MEDIUM fixed (neutral goal-blocking text).
- **Corpus:**
  - C-002 → phased (triaged).
  - S1-017 to S1-019.
- **Open:** `UserSkinProfile.conflict_detected` now means "phased", and old rows keep the old meaning until they are re-analysed. A migration could add `is_phased` and `phased_reason`.

## E-7 (D-5 + Q3): `a53db4c`
- **Changes:**
  - Dehydrated keeps dehydration in the top 3; sensitivity and barrier_damage_acne are protected.
  - Documented tie-break: user-selected first, then state-linked, then a fixed order.
- **Reviewers:**
  - django: HIGH fixed. The `excess_oil` form value never counted as selecting oiliness.
  - healthcare: APPROVE WITH CHANGES.
- **Corpus:** 59 expectations re-derived, each with a reason; C-084 restores dehydration.
- **Open (clinical):**
  - Should sensitivity and barrier_damage_acne beat user-selected concerns on a tie?
  - Should acne come after dryness in the fixed order?

## E-9 (D-4): `8198aee`
- **Changes:** fully balanced answers now give Normal skin type, with copy to match.
- **django review:** LOW items fixed.
- **Corpus:**
  - C-004, C-014 and F-130 → Normal.
  - S1-020 to S1-023.
- **Open:** products whose `compatible_skin_types` omit Normal won't match Normal users. Audit the catalogue.

## E-2 (D-2): `7cef760`
- **Changes:**
  - Red-flag keywords show a see-a-dermatologist banner with advice per family.
  - The routine is basics only.
  - There is no phased plan and no timeline.
  - The Book button appears only if its route resolves.
- **Reviewers:**
  - django: 2 HIGH fixed (Phase 2 and 3 plan and timeline were still rendered).
  - healthcare: APPROVE WITH CHANGES, copy applied.
- **Corpus:** S1-024 to S1-031.
- **Open:**
  - Steroid-cream tapering copy.
  - Drop the pregnancy words from red_flag now that E-3 has shipped.
  - A dashboard red-flag marker (needs a migration).

## E-3 (D-3): `a77169f`
- **Changes:**
  - Optional pregnancy question.
  - "Yes" swaps every pregnancy-unsafe ingredient in both modes, goals and next goal.
  - Caution text is shown to everyone.
- **Reviewers:**
  - django: 1 CRITICAL fixed. The form JS `stepMeta` had 11 entries for 12 steps, so the form could not be submitted. A static test now pins this.
  - django: 2 HIGH fixed (cache fail-open, alias leaks).
  - healthcare: APPROVE WITH CHANGES. The phase_min guard is applied, and the copy now says "generally considered safe".
- **Corpus:** S1-032 to S1-035.
- **Tests:** `test_pregnancy.py`.
- **Open:**
  - Keep excluding the wash-off salicylic cleanser?
  - Add "trying to conceive"?
  - A note for "prefer not to say"?
  - The pregnancy answer is stored in `raw_input`, which is health data.

## SA-3 (RS-11 questionnaire): `5287af8`
- **Changes:**
  - Reworded items, including the midday tissue-blotting check.
  - New optional `mark_tendency`. "Lingers" gives pigmentation +1 when acne or pigmentation is present, a low-strength BHA, and a sunscreen note.
  - Age gains "Prefer not to say" (`unknown`).
  - Sleep is dropped from the form and from `recommended_fields`, but still scored on legacy rows.
- **Reviewers:**
  - django: no CRITICAL or HIGH. MEDIUM fixed: the dullness "dehydration (not sleep)" cause would have disappeared. LOW fixed: a hidden aging checkbox stayed ticked.
  - healthcare: APPROVE WITH CHANGES, with note wording and corpus S1-048 applied.
- **Corpus:**
  - C-072 triaged.
  - S1-036 to S1-048.
- **Tests:** `test_questionnaire_sa3.py` (13).
- **Open (owner or L-3):**
  - Lactic-acid goal at 1x/week plus a patch test for "lingers".
  - "After sweat or sun" may pick up prickly heat and inflate phased mode, so monitor it.
  - The +1 weight is not clinically validated.
  - RS-11 Q4, Q5 and Q8 (goals on the result page, a conditional sleep follow-up, `questionnaire_version`) were not done, because they are not in the decisions file.

## SA-2 (confidence score): `9cb6c79`
- **Changes:**
  - `confidence` is 0–100: −10 per skipped recommended answer and −15 per contradiction, counted once per root cause.
  - Levels are high (80 or more), moderate and low (under 60).
  - The score card is on the confirm and result pages.
  - A low score shows "Improve accuracy: add a face scan." as text only, with no link.
- **django review:** HIGH fixed. The old banner and the new card could disagree, so `show_confidence_warning` is now `level != "high"` and the duplicate banner is gone.
- **Corpus:** S1-049 to S1-052.
- **Tests:** `test_confidence.py` (12).
- **Open:** the weights and thresholds are product choices for the owner to tune.

## SA-1 (engine matrix): `9bf7313`
- **New command:** `python manage.py export_engine_matrix [--out DIR] [--samples N] [--seed S]`.
  - It runs the engine on every single-choice combination: 414,720 runs, with concerns "none" and no free text.
  - It adds 20,000 seeded samples with 1–3 concerns and a free-text phrase.
  - Total: **434,720 runs, 0 errors.**
- **Output:** `docs/review/engine_matrix.csv` and `.html`, committed.
  - There are **1,114 distinct routines**, one row each, most common first.
  - Each row has the number of answer sets, their share, and tallies of the skin types, states and top-3 concerns that lead to it.
  - Each row also has the Phase 1 morning and night steps for phased plans, and one example answer set.
  - The `doctors_verdict` and `doctors_notes` columns are empty.
- **Why one row per routine:** grouping by the ordered top-3 concerns as well gave 10,301 rows, which is too many to review.
- **Signal in the matrix:** the single most common routine is the phased barrier-repair Phase 1, at 19.7% of answer sets. This is a direct result of E-6: any Sensitized state is phased. Worth a look from the dermatologist and the owner.
- **django review:** no CRITICAL or HIGH.
  - MEDIUM fixed: errors are now counted. The sort key is complete.
  - MEDIUM fixed: a determinism test. Also checked by hand: the output is byte-identical with `PYTHONHASHSEED` 1 and 99.
  - MEDIUM fixed: an escaping test.
  - LOW fixed: an explicit CSV formula guard. The CSS no longer depends on column positions.
- **Tests:** `test_export_engine_matrix.py` (3).
- **Open:** the dermatologist review itself (L-3).

---

## Final security review
security-reviewer, on `git diff main..sprint-1/skin-accuracy`: **nothing blocks merge, with no CRITICAL or HIGH findings.** It was a static read.

**Checked and clean:**
- No `|safe`, `mark_safe` or `autoescape off`.
- `unsafe_word_pattern` uses `re.escape` on alphabetic words. There is no ReDoS, and keyword matching is a linear word scan.
- No open redirects; `_optional_url` takes constant names only.
- The migrations and `content_sync` use the ORM only.
- Cache keys are static.
- The export HTML is escaped.

**Not fixed in this sprint.** These are pre-existing, outside the sprint's items, and belong with the Phase 3 security and privacy backlog:
- **MEDIUM:** no length cap on `plain_text_input` or the `raw_input` values, and no `DATA_UPLOAD_MAX_MEMORY_SIZE`.
  - Suggested fix: truncate the free text to about 1,000 characters, cap the stored values, and set the upload limit.
- **MEDIUM (privacy, owner call):** the pregnancy answer and red-flag free text are stored as plaintext in `UserSkinProfile.raw_input`. The alternative is to store only derived flags.
- **LOW:** confirm that `_persist_skin_profile` guards anonymous users. The analysis endpoints have no rate limit.
- **LOW:** optionally whitelist the keys persisted from the confirm page's hidden fields.
- **LOW:** `ci.yml` has no `permissions: contents: read`, and the actions are pinned to major tags only.
- **LOW:** the export `_cell` guard could also cover tab and carriage return.

## Open questions for the owner (combined)
1. **Clinical (L-3 / dermatologist):**
   - The E-7 tie order (sensitivity vs. selected, acne vs. dryness).
   - E-14 retinol vs. peptides, the cleanser schedule, and the salicylic toner for dehydrated skin.
   - E-2 steroid tapering copy.
   - E-3: the wash-off salicylic cleanser in pregnancy, "trying to conceive", and "prefer not to say".
   - SA-3: the lactic acid goal for "lingers", prickly heat, and the +1 weight.
   - E-13: "pustule".
   - Then the **review of `docs/review/engine_matrix.html`** (SA-1).
2. **Owner/product:**
   - E-8 `anti_aging` age gate.
   - E-2 dashboard red-flag marker and dropping the pregnancy red-flag words.
   - E-6 `is_phased`/`phased_reason` migration.
   - E-3 storing pregnancy in `raw_input`.
   - SA-2 weights.
   - Security: input-size caps, and storing health data in `raw_input`.
   - RS-11 Q4, Q5 and Q8.
3. **Data:**
   - E-9 Normal in product `compatible_skin_types`.
   - E-4 salicylic product cards.
   - E-5 `three_phase_plan` vs. engine phases.

---

## Follow-ups (before merge)

These were requested after the first report, on the same branch with one commit each. Every commit passed the same Docker gate.

### FU-1: pregnancy filter fails closed (`1b1ca42`)
- **Bug:** `pregnancy_unsafe_keys()` read only active DB rows. With the floor ingredients deactivated, or flipped to `pregnancy_safe=True`, a pregnancy=yes user still got the salicylic acid toner and tranexamic acid. An aging-only user also got retinol.
- **Failing test first:** `test_pregnancy_floor.py`.
- **Fix:**
  - `PREGNANCY_UNSAFE_FLOOR` = {retinol, salicylic_acid, alpha_arbutin, tranexamic_acid}, unioned with the DB set.
  - The floor words (the retinoid family, salicylic, arbutin, tranexamic) are always in the text-scrubbing pattern.
  - `goals.py` and the standard `ingredients_used` now match by that pattern instead of by DB labels.
- **healthcare-reviewer:** APPROVE WITH CHANGES, all applied:
  - more retinoid words;
  - readable names for inactive floor rows in the pregnancy note;
  - `ingredients_used` filtered by pattern;
  - a test that inactive alternatives (azelaic, peptides, niacinamide) drop the step.
  - It confirmed the floor is complete for the 18 ingredients the engine can recommend. Lactic acid 5% and azelaic acid stay allowed.
- **Tests:** 6.
- **Open (owner/L-3):**
  - Salicylic acid (especially the wash-off cleanser) and topical tranexamic acid are probably over-blocked.
  - A pregnant user with acne gets no acne active in Phase 2, because azelaic acid is phase_min 3.

### FU-2: SA-1 sheet shows every phase (`ce77b2e`)
- **Changes:**
  - The signature and output now carry phase 1, 2 and 3 morning and night columns. Standard routines fill the phase-1 columns.
  - The notes column holds the full text (` | `-joined), which is also part of the signature.
- **Regenerated:** 434,720 runs, 0 errors → **1,937 distinct routines** (was 1,114).
- **Phased share: 45.8% of all answer sets**, across 67 distinct phased rows. The top row is phased barrier_state at 10.1%.
- **Tests:** a phase-columns test, plus the existing determinism and escaping tests.

### FU-3: one plan on the result page (`937becb` + `d953747`)
- **Bug:** the page rendered the engine phases and routine.py's `three_phase_plan` step lists side by side. A phased page showed 36 step rows for 22 engine steps; a standard page showed 17 for 6.
- **Failing test first:** `test_result_single_plan.py`.
- **Fix:**
  - Routine steps now come only from `recommendation`.
  - For phased plans, the guide's Phase 1 and 2 cards are hidden. Their Phase 2 sequencing note and "what to expect" text moved onto the engine's phase cards.
  - For standard plans, the guide cards keep their text without step lists, with "Your steps are in Your Daily Routine above".
  - "Follow the phases in order" now shows only for phased plans.
- **django-reviewer:** no CRITICAL or HIGH. The MEDIUM (lost sequencing and safety text) and LOW items (warning on standard plans, test robustness) were fixed in `d953747`.

### FU-4: input limits (`2a074e2`)
- **Failing tests first:** `test_input_limits.py`, 5 tests.
- **Changes:**
  - `plain_text_input` is analysed only up to 1,000 characters (`PLAIN_TEXT_MAX_CHARS`), and the textarea has `maxlength="1000"`.
  - `raw_input` keeps only the questionnaire fields (plus legacy `sleep`). Each field holds at most 12 values, each at most 1,000 characters. Unknown keys, `csrfmiddlewaretoken` and `confirmed` are dropped.
  - `DATA_UPLOAD_MAX_MEMORY_SIZE = 65536` and `DATA_UPLOAD_MAX_NUMBER_FIELDS = 200`. An oversized POST returns 400, which is tested.
  - `ci.yml` has `permissions: contents: read`.

### FU-5: profile fields stop overloading conflict_detected (`f0eb4aa`)
- **Failing tests first:** `test_profile_phased_fields.py`.
- **Migration 0008:**
  - Adds `UserSkinProfile.is_phased`, `phased_reason` (barrier_state / concern_conflict / blank) and `questionnaire_version` ("2026-12" on new rows).
  - Backfills `is_phased = conflict_detected` on existing rows. Before E-6, a concern pair was the only phased trigger, and during Sprint 1 the view stored "is phased" in that field, so True always meant phased.
  - Reversing is a no-op.
- **Other changes:**
  - `conflict_detected` means the concern pair again, which is the engine's own key.
  - The dashboard line reads `is_phased`, and the admin shows the new fields.
  - The goal-roadmap parameter is renamed `phased`.
- **django-reviewer:** no CRITICAL or HIGH.
  - MEDIUM fixed: the backfill test now runs the real 0007 → 0008 migration on historical models (`TransactionTestCase`, because Postgres refuses ALTER TABLE with pending FK triggers). It also checks that the new fields stay blank on old rows.
  - LOW fixed: the parameter rename, and a model comment that old rows' `conflict_detected` is not a reliable pair marker.
  - Not done: batching the backfill. It's one UPDATE, which is fine at the current table size.

**After the follow-ups:**
- 7 more commits.
- **162 tests** pass. The corpus is unchanged at 258/258.
- New migration: 0008.

