# Sprint 11 report: speed, proof and data

**Branch:** `sprint-11/speed-proof-data`, cut from `main` after PR #11 was merged. PR: see the PR for this branch. **Not merged.**
**Run:** 12 December 2026, following `docs/plans/run-sprint-11.md` with the speed rules (N-17). Owner decisions N-18a to N-18d approved; N-18e: the default.

**Done:** SP-1, OD-1, IC-12, QA-1, QA-2, IC-11, LOW. **Left out (whole, as the run file allows):** F1+F2 (shelf, reactions, avoid list) and DF-3 (district): listed for Sprint 12.

## Totals

| Check | At Sprint 10 end | At Sprint 11 end |
|---|---|---|
| Django tests | 1,590 | **1,675** (3 skipped, locally only: `docs/` and `render.yaml` are outside the app container's mount, so CI runs those two; the 1.28-million-run invariant pass runs only with `INVARIANTS_EXHAUSTIVE=1`, and ran once, green), all green (`--parallel`) |
| JS tests (node) | 36 | 36, all green |
| End-to-end tests (Playwright) | 25 | **26**, all green (`--parallel`) |
| Checker corpus (`test_ic4_corpus`) | 141 cases | **151 cases** (IC4-142 … 151), all green |
| New migrations | | skin 0046 … 0050 |
| Dependencies | | dev only: `hypothesis`, `tblib` (dev and e2e) |

## Speed (SP-1)

| Run | Before (Sprint 10, serial) | After |
|---|---|---|
| e2e, 26 tests | 487 s (459.6 s running tests) | at SP-1: **125 s** fresh (106 s), 163 s with `--keepdb` (133 s), 26–33 % of before. At the final gate: 231 s (181 s), 47 %, after the Django review's fix (each class now ends with one flush) |
| All Django tests | 866 s (842 s running tests), serial, 1,590 tests | **300 s** (287 s running tests), `--parallel --keepdb`, 1,675 tests: 35 % of before |

The run file's target was a third of the old time. The Django suite is just over a third (35 %). The e2e suite met the target at SP-1 (26–33 %) but not at the final gate (47 %), once the review's per-class flush was added. Making that flush cheaper (a TRUNCATE in place of `flush`) is listed for Sprint 12.

How: the seed content is loaded once per worker into a snapshot schema and copied back before each test (one TRUNCATE), the per-test flush is skipped, and `SkinFlowTest` is split into three classes so `--parallel` can run them at once. Unit tests: `core.test_runner.FreshClonesRunner` re-clones the worker databases on every run (with `--keepdb` Django had reused clones that missed new migrations) and gives each worker its own file folders. CI runs both jobs with `--parallel`.

## Items, and the test that failed first

| Item | Commit | Test that failed first |
|---|---|---|
| SP-1 fast e2e | `aaa6c36` | `e2e.test_seed_snapshot` (no `restore_seed_content` yet) |
| OD-1 owner decisions N-18b, c, d | `6f852f5` | `skin.tests.test_od1` (no `not_suggested` field) |
| IC-12 personal-care batch 2 | `530c4e6` | `skin.tests.test_ic12`: written before the code, but its first run was after the code, so no red run was recorded. The real import then found the talc note missing on Meril ("Sterilized Talc"; ledger Q2) |
| QA-1 bug ledger and properties | `78155f4` | `RxTermsTest.test_term_key_is_idempotent` at the `ci` profile: found `term_key("-") == " "` (ledger Q1) |
| QA-2 invariants | `83e382d` | `NormTest.test_norm_is_idempotent_on_crosshairs_counterexample` (CrossHair's counterexample; ledger Q3) |
| IC-11 both sides | `7914dd1` | `skin.tests.test_ic11`: written before the code, first run after it (no red run recorded) |
| LOW (PR #10) | `e97dcaa` | `skin.tests.test_s11_low` (no `product_search_queryset`; no finding for a pasted BSTI name) |
| Review fixes | `43901f0` | `skin.tests.test_s11_review` (6 failed before the fixes); `core.tests.ProductionSettingsTest.test_a_weak_old_key_refuses_to_start` |
| Gate fixes | `65a69b5` | `skin.tests.test_ic8_review.DjangoReviewTest.test_d4_d5_every_seed_row_is_valid` (ledger Q4); `doctor.tests.test_dr2.PhotoTest.test_this_class_has_its_own_photo_folder` (ledger T3) |

The first full run found four failures that the per-item runs had missed: `test_ic8_review` was not among the changed code's tests for OD-1 and IC-12. Two were intended changes; their expectations were changed with written reasons (N-18b; IPBC leave-on only). Two were bugs:
- **Q4:** the admin could not save IC-12's two powder categories.
- **T3:** a parallel-only race on a shared test photo folder.
Both are fixed, with tests.

### OD-1
- (b) "Not suggested" (`SafetySubstance.not_suggested`, migration 0046) for mercury and its compounds: the safety and the personal label, signed in or out. The order is Not suggested > Ask a doctor first > Use with care.
- (c) Pasted lists and product names are read by generic names only. The brand rows are deleted (0046, reversible). The steroid red-flag check and the prescription guard still read brands.
- (d) The dashboard consent wording and version `2026-12-5d`.
- FA-13: the planner's "older research estimate" label.
- render.yaml: `DJANGO_SECRET_KEY_FALLBACKS`.
- Security review straight after: no critical, high or medium findings. Two LOW, both pre-existing:
  - the consent API stamps the version without the client having shown the text;
  - re-identification in small groups of anonymised rows.
  Both are listed for Sprint 12.

### IC-12 against the spec

| Spec | Result |
|---|---|
| Products in the batch | 574 imported, 0 rejected; with both files, 1,578 (1,005 + 574, minus 1 overlap: Kodomo Baby Lotion Powder, which ends in baby_powder) |
| With an ingredient list | 168 (406 without) |
| "Not allowed in EU cosmetics" findings | **9**, exactly the spec's 9 (Zelso and Platina by the name on the pack) |
| Restricted | 0 |
| Medicated notes | 105 |
| Talc note on baby powders | 1 (Meril; 0 on the first run, fixed by the printed names: ledger Q2) |
| Flagged (no list, whitening or beauty) | 18 |
| Distinct unknown names | 249 |
| Categories | shampoo 92, conditioner 45, soap 97, body_wash 48, hand_wash 48, deodorant 68, baby_powder 12, powder 50, baby_wash 58, shaving 42, nappy_cream 14 |
| Labels | Caution 9, Good to know 228, none 337 |

Deviations, each with a reason:
- The soap group uses the existing IC-8 soap row, which keeps its personal verdict (owner list).
- The IPBC under-3 rule is leave-on only (the EU exception for rinse-off baby products).
- The talc and medicated texts say "carry the label", not "warning" (N-15).

### QA-1 bug ledger (`docs/review/bug-ledger.md`)
- 149 bugs, one row each, including Q3 (QA-2), and T3 and Q4 (the final gate).
- 120 can be generalised to a property; 29 cannot.
- 145 name a regression test.
- 11 priority rows.
- Property tests (`skin/tests/test_properties.py`, 16 tests): B1, B3, B6, R-78, R-82, part of R-85, Unicode digits, bad import rows, N-18c, the IC-12 claim parser, Q1 and Q3.
- Not yet property tests: B5, B7, R-76, R-93, R-100 (Sprint 12).
- Hypothesis profiles: `dev` 50 examples, `ci` 500 (CI's django job). Database tests run a fifth of that.

### QA-2 invariants (`docs/design/invariants.md`)
34 invariants in 7 groups:

| Status | Count | Which |
|---|---|---|
| Proved (exhaustive over a stated space) | 7 | S3, S4, S5, S6, V2, V4; R1/R2 over the stated spaces |
| Checked symbolically (CrossHair, within its bounds) | 6 | P1, P6, I3, I4, I5, I6 (5 contracts) |
| Tested (Hypothesis, no counterexample) | 10 | P2–P5, S2, S7, V1, V3, T1, T2 |
| Tested (examples only) | 11 | S1, R3, I1, I2, I7, Y1–Y5 |
| Counterexample found, fixed | 2 | P1/I3 (CrossHair: ledger Q3), P6 (Hypothesis in QA-1: ledger Q1) |
| Not checkable as a property | 1 | Y1 ("no image bytes anywhere" is a whole-system claim; tested by examples) |

The counts overlap: rows that found a counterexample were fixed and then checked again.

- **Routine engine (R1 no prescription item, R2 nothing pregnancy-unsafe for a pregnant profile):**
  - 64,000 runs in the gate.
  - 1,280,000 runs once (958 s), **0 violations**.
  - The full space (about 2.4 million single-answer combinations × 512 concern sets × free text) is sampled by Hypothesis.
- **CrossHair:**
  - Runs: 243 s, then 244 s after the fix.
  - It is run by hand in a Debian image, because z3 has no wheel for the Alpine app image. It is not in CI.
- The Hypothesis checks run in CI with the `ci` profile.

### IC-11 both sides
- 25 actives with "What it may do" and "What to know".
- A pregnancy line on 11, only where a checked source states one.
- 61 citations on 51 pages, opened 12 Dec 2026.
- A separate rinse-off text for salicylic acid in a dandruff shampoo.
- Shown on the ingredient page and on each line of a checked list. The list's "What it may do, and what to know" starts closed, so a long list stays short on a phone.
- Seed plus migration 0048 fill empty fields only, so an admin's edit survives a reload.
- Bangla PROVISIONAL.
- **Not seeded (owner):**
  - retinal, adapalene, ketoconazole, permethrin and coal tar (texts drafted; no ingredient key);
  - beta-arbutin (today read as alpha-arbutin).

### LOW (PR #10 review)
- The product search filter can use its trigram index (same results and order).
- The unused alias trigram index is dropped (0049).
- A pasted text that is exactly a BSTI-named product's name gets that product's finding.

## Reviews
All three were batched, run before the final gate, and fixed in one pass (`43901f0`). OD-1(d) also had its own security review straight after the item.

- **Healthcare:** one HIGH (an owner decision, below), 3 MEDIUM, 6 LOW.
  - **Fixed** (sources checked on their own pages in the IC-11 research):
    - zinc pyrithione's safety line: SCCS/1614/19 finds fertility unlikely to be of concern, and the EU class (Repr. 1B, H360D) is about the unborn child;
    - tranexamic acid: dropped a week-8 placebo claim that no cited source states; tablets are a medicine taken on a doctor's advice;
    - the dandruff-shampoo text now shows on shampoos only;
    - the AAD curly-hair wording;
    - the medicated note: the claim is the listing's, and no prescription is assumed.
    These ship as migration 0050 plus the seed.
  - **For the owner:** two items, below.
  - **For later:** three items whose sources weren't opened (dermatologist package section 7, item 6).
- **Security:** no critical, high or medium findings. 4 LOW, all fixed:
  - the seed snapshot refuses a non-test database;
  - old secret keys get the strength check;
  - malformed admin JSON for the both-sides sources can't break a page, and a source without an http(s) URL is dropped;
  - `set_config` replaces `SET` with a parameter.
- **Django:** no high findings. 2 MEDIUM, fixed:
  - an e2e class ends with one flush;
  - the search's similarity threshold is put back after the query.
  5 LOW: the PostgreSQL-only assert is added; the others are kept, with reasons:
  - 25 row saves, once per seed;
  - 0048's reverse drops the columns anyway;
  - the test runner uses a private Django API (Django is pinned below 5.3);
  - the snapshot assumes the `public` schema.

## Needs the owner
1. **A brand name pasted alone (healthcare review: HIGH).** Under N-18c, a pasted "Accutane 20 mg" (or Retino-A or Melacare, which are misused for whitening) gives no medicine finding: a pregnant user sees "Use with care" and nothing about isotretinoin. The reviewer suggests an exact-name rule, like the one this sprint added for BSTI products: when the whole paste (minus a strength) is exactly one brand name, show its generic's finding. This revisits N-18c, so it is your call. Corpus IC4-113 now pastes the generic name, with a written reason.
2. **Products BSTI named for mercury** read "Caution". A product whose list names mercury reads "Not suggested" (N-18b). Should the BSTI-named mercury products also read "Not suggested"?
3. **IC-11 keys not added:** retinal, adapalene, ketoconazole, permethrin and coal tar have drafted texts but no ingredient key. Beta-arbutin is today read as alpha-arbutin, although the EU limits differ (7 % vs 2 %).
4. **From the OD-1 security review** (pre-existing, LOW):
   - the consent API stamps the current version without knowing the client showed that text;
   - in small groups of anonymised rows, month, skin type, concerns, pregnancy and age group together could point to a person.
5. **Bangla:** every new Bangla text is PROVISIONAL (`docs/review/bangla-review.md`): the consent wording, the medicated and talc notes, the category names, 25 both-sides entries and the reviewed texts. The security review asks that the new consent text not ship until a native speaker has read it.
6. **Sprint 12:**
   - F1+F2 and DF-3 (left out whole);
   - property tests for B5, B7, R-76, R-93 and R-100;
   - a cheaper per-class e2e flush.

## Needs the dermatologist
`docs/review/dermatologist-package.md` sections 5 (OD-1), 6 (IC-12) and 7 (IC-11):
- the medicated note;
- ketoconazole and permethrin status in Bangladesh;
- the talc note;
- the salicylic-acid note on rinse-off products;
- coal tar, boric acid and DMDM hydantoin (not seeded);
- a brand name alone in a pasted list (IC4-113);
- every IC-11 text;
- four pregnancy flags with no checked source (alpha-arbutin, tranexamic acid, kojic acid, bakuchiol);
- the zinc pyrithione fertility line.

## Gate and CI
The full gate ran once at the end, then again after the gate fixes:
- `flake8 .`: clean.
- `check`: no issues.
- `makemigrations --check`: no changes.
- All Django tests, `--parallel --keepdb`:
  - first run: 1,674 ran, 4 failed (above);
  - after the fixes: **1,675 OK** in 300 s.
- `node --test`: 36 OK.
- e2e, `--parallel`: **26 OK** in 231 s.

CI: watched once on the PR. The result is in the PR description.
