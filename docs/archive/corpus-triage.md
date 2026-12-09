# Engine corpus triage — T-5 (Sprint 0)

Written 9 December 2026. Content = `load_initial_data` as committed in R-2 (September 2026 review: 2 conflict pairs, (acne, sensitivity) and (sensitivity, pigmentation)).
Engine = `app/skin/logic.py` at `4807392`. Evidence: a throwaway Postgres DB, migrated and seeded with `load_initial_data`, each case run through `run_skin_engine` with the harness's `build_query_dict`.

**Columns.** *June original* = expectation before the June 2026 rewrite (from `docs/archive/test_output.txt`). *Fixture before T-5* = what the corpus said at the start of this session. *Engine now* = output on current code + content. *Verdict* = which side is right, and why.

The fuzz cases (F-*) were generated as "random valid combination — breadth coverage". Their June expectations were generator predictions, not clinically reasoned intent, so a mismatch there is weak evidence of an engine defect on its own. Each verdict below is still checked against the inputs.

## Changed in T-5 (2 cases)

| Case | June original | Fixture before T-5 | Engine now | Verdict |
|---|---|---|---|---|
| **C-003** | mode `standard` | mode `phased` | mode `standard` | **Restore `standard`** (brief T-5). The user picked only comedones. `phased` came from the (acne, dryness) pair, which the September review dropped on purpose; acne and dryness reach the top 3 only from incidental +1s (REPORT §6.2a). Original intent was right. |
| **F-099** | `[sensitivity, acne, dryness]` | `[acne, pigmentation, sensitivity]` | `[pigmentation, acne, sensitivity]` | **Update to `[pigmentation, acne, sensitivity]`** (brief T-5). The review removed bare "spot"; "dark spots from old acne" now scores as pigmentation (7) above acne (5). That is the review's intended effect. |

## Re-checked, unchanged (15 cases) — all pass on current code

| Case | June original | Engine now (= fixture) | Verdict |
|---|---|---|---|
| **C-084** | include `dehydration` | `[dullness, dryness, comedones]` | **Real defect, kept as is pending D-5 (E-7).** Dehydrated is detected but `dehydration` scores 3 against three 4s and drops out of the top 3, while the skin story can call it "most urgent". Fixture asserts only `[dullness, dryness]`; restore `dehydration` when D-5 is decided. |
| F-094 | `[dryness, sensitivity, pigmentation]` | `[dryness, sensitivity, comedones]` | Rewrite correct. "Blackheads on my nose" → comedones 5; pigmentation had no user signal (2). |
| F-102 | `[dullness, oiliness, comedones]` | `[comedones, dullness, oiliness]` | Rewrite correct. Same set; comedones 8 (text + very visible pores + Congested) leads. |
| F-104 | `[oiliness, pigmentation, comedones]` | `[pigmentation, acne, oiliness]` | Accept, with a content note: `acne` comes from the keyword "acne" inside "dark spots from **old acne**" (post-acne marks, not active acne). See open question Q1. |
| F-105 | `[pigmentation, dark_circles, dehydration]` | `[pigmentation, acne, oiliness]` | Accept as current behaviour; **same shape as C-084**: Dehydrated detected, `dehydration` 3 crowded out. User-selected `dark_circles` (3) is also displaced by free-text acne (5) and oiliness (4). Revisit with D-5. |
| F-107 | `[dryness, sensitivity, pigmentation]` | `[dullness, sensitivity, dark_circles]` | Rewrite correct on the whole (the text names dull, tired, dark circles). **But** keyword `red` matched inside "ti**red**" — substring matching defect, see Q2. Sensitivity would still rank via reaction=redness. |
| F-110 | `[sensitivity, pigmentation, comedones]` | `[dryness, sensitivity, pigmentation]` | Rewrite correct. Dry type + "dry and flaky" text; phased via (sensitivity, pigmentation) with Sensitized is consistent with the review. Selected comedones (4) displaced — expected under current weights. |
| F-114 | `[dullness, dryness, sensitivity]` | `[pigmentation, dullness, dryness]` | Rewrite correct ("dark spots" → pigmentation). Same "old acne" keyword note as F-104 (acne only 1 here). |
| F-120 | `[sensitivity, dullness, dark_circles]` | `[sensitivity, acne, dullness]` | Accept. Acne comes only from free text ("I get pimples") and it drives phased mode via (acne, sensitivity). Clinically defensible (sensitized + acne), but note for D-1. |
| F-140 | `[oiliness, sensitivity, dark_circles]` | `[dryness, oiliness, sensitivity]` | Accept. Dryness 7 is well supported (text + flaky often). Third slot is a **four-way tie at 4** (oiliness, sensitivity, dark_circles, aging) settled by dict order — deterministic but undocumented. See Q3. |
| F-145 | `[sensitivity, acne, oiliness]` | `[acne, sensitivity, pigmentation]` | Accept. Adversarial input (4 concerns selected, max is 3). Same "old acne" note. |
| F-147 | `[sensitivity, oiliness, pigmentation]` | `[dryness, sensitivity, oiliness]` | Rewrite correct. "Dry and flaky" + flaky often → dryness 7. |
| F-179 | `[sensitivity, pigmentation, aging]` | `[dryness, sensitivity, pigmentation]` | Accept. Dehydrated detected, `dehydration` 3 not in top 3 — C-084 shape, but dryness (7) leads, so the hydration message still lands. Revisit with D-5. |
| F-187 | `[comedones, acne, dullness]` | `[dryness, comedones, acne]` | Rewrite correct. User selected nothing; the text says dry and flaky. |
| F-189 | `[dryness, sensitivity, acne]` | `[dryness, sensitivity, comedones]` | Accept. Adversarial (4 concerns). "Blackheads" text lifts comedones (5) over selected acne (4). |

**Result:** 2 expectations changed (both prescribed by the brief), 15 confirmed, 0 others edited. 206/206 after T-5.

## Open questions for the owner (not acted on)

- **Q1 — "old acne" reads as active acne.** The `acne` keyword fires on phrases about past acne ("dark spots from old acne"), adding acne score to users whose concern is marks. Affects F-099, F-104, F-114, F-145. Possible fix: phrase-level keywords ("old acne", "acne marks", "acne scars" → pigmentation) checked before the bare keyword. Clinical content change → needs healthcare review.
- **Q2 — Keyword matching is substring-based** (`keyword in text_lower`, `skin/logic.py:264`). "tired" matches `red`; singular + plural ("dark spot" / "dark spots", "blackhead" / "blackheads") both count. Proposed new item **E-13: word-boundary keyword matching with plural folding**, with corpus cases for each. Engine change → its own item and branch.
- **Q3 — Tie-breaking in `get_top_concerns`** is by dict insertion order. It's deterministic, but nothing documents it. Worth a written rule (e.g. user-selected first, then state-linked) — decide alongside D-5.
- **C-084 / F-105 / F-179** all show a detected Dehydrated state losing its top-3 slot. That is D-5 (E-7).

## Sprint 1 (9 Dec 2026)

- **C-068 (note only, no expectation changed):** the note listed the old default `age_group=adult_25_35`. E-8 makes a skipped age `unknown`, so the note now says `age_group=unknown`.
- **E-13 + Q1 (whole-word matching, plural folding, longest phrase first; "old acne" → pigmentation).** Seven fuzz expectations changed. Each is the decided behaviour, checked by comparing old substring matches with new whole-word matches on the case's free text:
  - **F-099, F-104, F-145** ("dark spots from old acne won't fade"): "old acne" is now pigmentation (Q1), so the text no longer adds an acne point. Acne drops in the ranking. Q1 was raised from these cases.
  - **F-105, F-120** ("…oily and I get pimples"): "pimple" and "pimples" counted twice under substring matching; plural folding counts the keyword once. Acne drops one place.
  - **F-107** ("dull tired skin, dark circles…"): "tired" no longer matches `red` (Q2's own example), and "dark circle"/"dark circles" count once. Sensitivity and dark circles lose their text points; dryness (from the behavioural answers) enters the top 3.
  - **F-189** ("I have blackheads on my nose"): "blackhead"/"blackheads" counted twice; now once. Comedones falls out of the top 3 behind the user-selected acne.
- **E-6 (D-1: a Sensitized or Compromised Barrier state triggers phased mode).** **C-002** ("classic dry skin", flaky `yes_often` + reaction `slight`) detects Compromised Barrier, so its routine is now phased (`recommendation_mode` standard → phased, plus `phased_reason: barrier_state`). That is D-1 exactly: barrier repair before actives. No other corpus case changed mode.
