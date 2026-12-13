# Invariants (QA-2, Sprint 11)

The rules the code relies on without always saying so, each checked by the strongest method that fits (owner, N-17).
Found from the Sprint 11 run file's starting list, the brief's rules, and the code's asserts and "never / always / must"
comments. Written 12 Dec 2026.

**Status words.**
- **Proved (exhaustive):** every input in a stated finite space was run. Only as strong as the space: it says which.
- **Checked symbolically (bounded):** CrossHair (Z3) found no counterexample within its time and path bounds. Not a full proof.
- **Tested (Hypothesis):** a search for counterexamples, `dev` 50 / `ci` 500 examples a test (database tests a fifth),
  derandomized; no counterexample found.
- **Tested (examples):** only example tests; the input space is too open for a generator, or it is a whole-system flow.
- **Counterexample found:** a bug; fixed through the defect flow (a failing test first). Listed with the ledger row.
- **Not checkable:** with the reason.

**Where the checks are.** `app/skin/tests/test_invariants.py` (engine, checker, Trend Picks), `app/skin/tests/test_properties.py`
(text, parser, importer; QA-1), `app/skin/tests/crosshair_contracts.py` (CrossHair). The Hypothesis checks run in CI with the
`ci` profile. CrossHair needs z3, which has no wheel for the Alpine app image, so it is run by hand in a Debian Python container:

```
docker run --rm -v "<repo>/app:/app:ro" -w /app python:3.11 sh -c "pip install -q crosshair-tool 'Django>=5.2,<5.3' && python -m crosshair check --per_condition_timeout 30 --per_path_timeout 4 skin.tests.crosshair_contracts"
```

`INVARIANTS_EXHAUSTIVE=1` runs the large routine space (1,280,000 engine runs) once per sprint; the normal gate runs the
64,000-run space.

## Text and parsing

| ID | Invariant | Method | Status |
|---|---|---|---|
| P1 | `norm` is idempotent: `norm(norm(x)) == norm(x)`, with no edge spaces. | Hypothesis; CrossHair | **Counterexample found** by CrossHair (`"ῢ".upper()`: case-folding left a sequence that is not NFKC). Fixed (NFKC after casefold; ledger Q3). Now tested (Hypothesis) and checked symbolically. |
| P2 | Parsing doesn't depend on zero-width characters or non-breaking spaces; names compare after `norm`, so case doesn't matter. | Hypothesis | Tested. |
| P3 | Order is preserved: positions run 1..n in label order. | Hypothesis | Tested. |
| P4 | No recognisable name is dropped: a leading `*`, `†` or `‡` on the list or a name loses nothing. | Hypothesis | Tested. |
| P5 | Input over the size limit is cut and reported (`truncated`), never an error, and the check stays under 1 s. | Hypothesis (adversarial runs included) | Tested. |
| P6 | `term_key` is idempotent. | Hypothesis; CrossHair | **Counterexample found** by Hypothesis in QA-1 (`"-"`; ledger Q1). Fixed; now tested and checked symbolically. |

## Safety

| ID | Invariant | Method | Status |
|---|---|---|---|
| S1 | Every Caution or "not allowed" finding has a source and a date. | Corpus (151 cases) | Tested (examples). Good-to-know notes: see below. |
| S2 | The safety result never depends on who is signed in, "Not suggested" included (N-18b). | Hypothesis, every test user against signed out | Tested. |
| S3 | No user-facing text says "safe" (N-5). | Every engine and service msgid, the seed reasons and the checker templates | Proved (exhaustive over the texts that exist; `test_ic4_never_the_word_safe`, `test_ic8c`). |
| S4 | No command words and no unqualified "banned" (N-15). | Same texts | Proved (exhaustive over the texts that exist; `test_ic8c`). A new text is covered when it is added to the scanned lists. |
| S5 | A recognised active with content shows both sides (N-16): "what it may do" and "what to know", each with a source. | Every seeded entry (25 actives and the shampoo variant), plus the checker output | Proved (exhaustive over the seed data, `test_ic11.DataTest`); the display is tested (examples). |
| S6 | The under-3 rules fire only for under-3 categories and respect their exceptions (leave-on only; IC-12 categories). | Every category x every rule | Proved (exhaustive). |
| S7 | A pasted list never matches a medicine by brand name (N-18c). Sprint 12 (OD-2, N-19a): a paste that is exactly one brand, with or without a strength or form word, always shows that medicine; two or more names, or a brand plus other words, never do. | Hypothesis (any list plus any brand; test_properties, test_od2 BrandAloneRuleTest) | Tested. |
| S8 | A regulator-named product reads "Not suggested" exactly when the substance its notice names (`BannedProduct.substance`) is an active `not_suggested` row (mercury; N-19b, OD-3); otherwise "Caution". Only the whole paste or the product's full name matches, never part of a name. | Both 2022 and 2026 notices, a product with no substance, one with another substance, an inactive substance row (`test_od3`) | Tested (examples). |
| S9 | The pregnancy note (everyone) and the personal pregnancy reason name the substance a regulator named the product for exactly when that substance is active and unsafe in pregnancy (mercury), as for the same substance printed in a list; a product with no substance, an inactive one or one safe in pregnancy adds nothing (R-103, Sprint 12). | Signed out and signed in, English and Bangla, a pasted name and a stored product page, no link, an inactive row, a row safe in pregnancy (`test_od3.PregnancyTest`) | Tested (examples). |
| S10 | In Bangla, a safety term that has a Bangla name (mercury: পারদ) is shown by that name in every finding and reason; English is unchanged (R-104). A regulator-named product with an active linked substance also shows that substance's "what to know" text with its own source (R-105, N-16). | Pasted lists in English and Bangla, every seeded mercury-named product, no link, an inactive row (`test_od3.BanglaNameTest`, `SubstanceNoteTest`) | Tested (examples). |

## Personal verdict

| ID | Invariant | Method | Status |
|---|---|---|---|
| V1 | Signed-out users never get a personal verdict. | Hypothesis | Tested. |
| V2 | Categories without a personal verdict never get one; categories with one always do (for a signed-in user). | Every category x every test user | Proved (exhaustive). |
| V3 | Adding a pregnancy-relevant ingredient never makes a pregnant user's verdict better. | Hypothesis (any list plus salicylic acid, retinol, alpha-arbutin, tranexamic acid or hydroquinone) | Tested. |
| V4 | The label precedence is a total order: Not suggested > Ask a doctor first > Use with care > Not needed > Good fit; a "Not suggested" finding never makes a label milder. | Every verdict x every set of reason codes x the flag | Proved (exhaustive). |

## Trend Picks (owner decision N-18a)

| ID | Invariant | Method | Status |
|---|---|---|---|
| T1 | Trend Picks never includes a product that is "not for you" or "not needed" for that user. | Hypothesis (any curated lists, every test user) plus an example that a pick does appear | Tested. |
| T2 | Such a product is still found by search. | Same | Tested. |

## Routine engine

| ID | Invariant | Method | Status |
|---|---|---|---|
| R1 | No prescription-only item is ever suggested. | Exhaustive spaces below; Hypothesis over the full space | Proved over the stated spaces; tested over the full space. |
| R2 | No pregnancy-unsafe item for a pregnant profile (every phase). | Same | Same. |
| R3 | (BIZ-1, owner decision N-21, rewritten 13 Dec 2026.) An imported product appears under a routine step or goal only if ALL hold: a checked full ingredient list (no unrecognised name, not cut short); the step's or goal's key ingredient in it, not low in the list (position weight >= 0.4); every strong active in it (a retinoid, an exfoliating acid, a strong flag) belongs to that step or goal; the right category for the step; no "Caution", "Caution: medicine" or "Not suggested" finding; the personal verdict "Good fit" (for a step, worked out with that step's own key taken out of the routine; for a goal, against the whole routine) and nothing on the user's own avoid list; for a pregnant user no pregnancy flag and the product's own pregnancy_safe flag (decision 8); active, not hidden by an admin, with a price and an https link to a shop on SUGGEST_SHOP_HOSTS. At most 3 per step or goal, fit first, then price, then id; commission is never read. A product clicks out (/go/) only while it passes every user-independent rule. Curated products keep their own matching (L-4). | Hypothesis over any candidates, steps and users (`skin.tests.test_biz1.RulesPropertyTest`: no pick breaks a rule; the picks are the best 3 eligible; flipping commission changes nothing), plus one example per rule on the result page, the API and /go/ (`ResultPageTest`, `ClickOutTest`) | Tested (property + examples). |

The full answer space is too big to run: about 2.4 million single-answer combinations, times 512 concern sets, times
the free text and the camera. The spaces run:
- **Normal gate (64,000 runs):** pregnancy yes, every concern set (512), experience (5) x reaction (5) x age group (5),
  with the answers that bring in the most actives fixed (oily after washing, very oily later, very visible pores, high
  sun, marks that linger).
- **Once per sprint (1,280,000 runs):** the same, plus after washing (4) x later in the day (5). Result: see the report.
- **Sampled:** Hypothesis over every question (unsure included), any concerns and some free text.

## Import and seeds

| ID | Invariant | Method | Status |
|---|---|---|---|
| I1 | Importing a file twice equals importing it once. | `test_ic5_a_second_import_updates` | Tested (examples). |
| I2 | All or nothing: one bad row imports nothing. | `test_ic5_one_bad_row_imports_nothing`, `test_l4_catalogue.test_one_bad_row_imports_nothing` | Tested (examples). |
| I3 | The dedupe key is stable under case and spacing. | Hypothesis; CrossHair | **Counterexample found** by CrossHair (a Greek brand name upper-cased; the same cause as P1, ledger Q3). Fixed; now tested and checked symbolically. |
| I4 | A missing number is never estimated: no price text, no price. | CrossHair (`price_range_is_ordered`) | Checked symbolically. |
| I5 | A price that validates has low <= high. | CrossHair | Checked symbolically. |
| I6 | A medicated claim is at most 120 characters, one clause, trimmed. | Hypothesis; CrossHair | Tested; checked symbolically. |
| I7 | An admin edit survives a reload (knowledge, safety, medicines, shops). | Ledger R-76, R-93, R-100 tests | Tested (examples). A generator for arbitrary admin edits is listed for Sprint 12. |

## Privacy

| ID | Invariant | Method | Status |
|---|---|---|---|
| Y1 | No image bytes are stored outside the opt-in private-storage features. | `test_df1_no_image_is_accepted_or_stored`, `test_photo_upload_can_never_be_submitted` | Tested (examples). Not checkable as a property: "no bytes anywhere" is a whole-system claim. |
| Y2 | Anonymised rows keep the month only. | `test_ic0b` (four tests) | Tested (examples). |
| Y3 | After deletion, no name or email is left in marketing data. | `user.test_df4` delete tests, `core.test_arc2` scrub tests | Tested (examples). |
| Y4 | Progress compares only scans with the same `measurement_version`. | `test_df2` version tests | Tested (examples). |
| Y5 | A camera scan is kept only under the current consent. | `test_df1_saved_with_the_current_consent`, `core.test_s10_review` (S1) | Tested (examples). |
