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
- **E-7 (D-5 + Q3).** The old tie-break was dict insertion order, so every tied top-3 was arbitrary. Now ties go to user-selected concerns, then state-linked concerns, then `CONCERN_TIE_ORDER` (safety first, brief §7.2). D-5 keeps `dehydration` in the top 3 when Dehydrated is detected, displacing the lowest-ranked concern that isn't sensitivity or barrier-damage acne. 59 expectations changed. Each was classified by replaying the case through the old ranking, the new ranking without D-5, and the full new ranking. No case changed for any other reason. Only `top_concerns` assertions changed. Three cases (F-149, F-170, F-188) also become phased, because sensitivity now wins its tie and the backup pair fires; that is the safer direction. No case loses phased mode.
  - **C-084**: restored `dehydration` to `top_concerns_include`, as this file's Sprint 0 verdict asked "when D-5 is decided".
  - **C-062** (`top_concerns_include`): `comedones` → `dehydration`. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot. The case is about the phased roadmap, not comedones.
  - **C-052**: ['comedones', 'acne', 'dullness'] -> ['comedones', 'acne', 'pigmentation']. Q3 tie at 6 (acne, dullness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **C-061**: ['sensitivity', 'acne', 'pigmentation'] -> ['sensitivity', 'acne', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-092**: ['dryness', 'acne', 'oiliness'] -> ['dryness', 'acne', 'oiliness']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-095**: ['sensitivity', 'dryness', 'comedones'] -> ['sensitivity', 'comedones', 'dryness']. Q3 tie at 4 (comedones, dryness): user-selected first.
  - **F-097**: ['oiliness', 'dark_circles', 'sensitivity'] -> ['oiliness', 'dark_circles', 'sensitivity']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-102**: ['comedones', 'dullness', 'oiliness'] -> ['comedones', 'oiliness', 'dehydration']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-103**: ['dullness', 'comedones', 'dryness'] -> ['comedones', 'sensitivity', 'dehydration']. Q3 tie at 4 (comedones, dullness): user-selected first; D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-105**: ['pigmentation', 'oiliness', 'acne'] -> ['pigmentation', 'oiliness', 'dehydration']. Q3 tie at 3 (acne, dehydration): state-linked first; D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-106**: ['comedones', 'acne', 'dehydration'] -> ['comedones', 'dehydration', 'acne']. Q3 tie at 3 (acne, dehydration): state-linked first.
  - **F-107**: ['dullness', 'dryness', 'sensitivity'] -> ['dullness', 'sensitivity', 'dryness']. Q3 tie at 2 (dryness, sensitivity): fixed order (CONCERN_TIE_ORDER).
  - **F-109**: ['oiliness', 'dryness', 'pigmentation'] -> ['dryness', 'oiliness', 'pigmentation']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-110**: ['dryness', 'sensitivity', 'pigmentation'] -> ['sensitivity', 'dryness', 'pigmentation']. Q3 tie at 6 (dryness, sensitivity): state-linked first.
  - **F-114**: ['pigmentation', 'dullness', 'dryness'] -> ['pigmentation', 'dullness', 'sensitivity']. Q3 tie at 4 (dryness, dullness, sensitivity): state-linked first.
  - **F-115**: ['sensitivity', 'oiliness', 'acne'] -> ['sensitivity', 'oiliness', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-116**: ['oiliness', 'sensitivity', 'dullness'] -> ['sensitivity', 'oiliness', 'dullness']. Q3 tie at 4 (oiliness, sensitivity): user-selected first.
  - **F-119**: ['sensitivity', 'aging', 'dullness'] -> ['sensitivity', 'aging', 'comedones']. Q3 tie at 3 (comedones, dullness): state-linked first.
  - **F-120**: ['sensitivity', 'dullness', 'oiliness'] -> ['sensitivity', 'dullness', 'dark_circles']. Q3 tie at 3 (dark_circles, oiliness): user-selected first.
  - **F-121**: ['comedones', 'dullness', 'acne'] -> ['comedones', 'dullness', 'sensitivity']. Q3 tie at 3 (acne, sensitivity): user-selected first.
  - **F-126**: ['dullness', 'acne', 'dark_circles'] -> ['dullness', 'acne', 'dehydration']. Q3 tie-break: fixed order (CONCERN_TIE_ORDER); D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-127**: ['dryness', 'comedones', 'dullness'] -> ['dryness', 'comedones', 'sensitivity']. Q3 tie at 3 (dullness, sensitivity): fixed order (CONCERN_TIE_ORDER).
  - **F-128**: ['dryness', 'sensitivity', 'pigmentation'] -> ['dryness', 'pigmentation', 'sensitivity']. Q3 tie at 6 (dryness, pigmentation, sensitivity): user-selected first.
  - **F-129**: ['comedones', 'acne', 'dullness'] -> ['comedones', 'dullness', 'acne']. Q3 tie at 3 (acne, dullness): user-selected first.
  - **F-131**: ['dullness', 'comedones', 'acne'] -> ['comedones', 'dullness', 'acne']. Q3 tie at 6 (comedones, dullness): state-linked first.
  - **F-132**: ['sensitivity', 'pigmentation', 'dryness'] -> ['sensitivity', 'pigmentation', 'barrier_damage_acne']. Q3 tie at 3 (barrier_damage_acne, dryness): fixed order (CONCERN_TIE_ORDER).
  - **F-135**: ['sensitivity', 'dryness', 'comedones'] -> ['sensitivity', 'comedones', 'dryness']. Q3 tie at 3 (comedones, dryness): state-linked first.
  - **F-137**: ['oiliness', 'dryness', 'dullness'] -> ['dryness', 'oiliness', 'dullness']. Q3 tie at 4 (dryness, oiliness): user-selected first.
  - **F-138**: ['pigmentation', 'comedones', 'aging'] -> ['comedones', 'pigmentation', 'aging']. Q3 tie at 4 (aging, comedones, pigmentation): state-linked first.
  - **F-140**: ['dryness', 'oiliness', 'sensitivity'] -> ['dryness', 'oiliness', 'dark_circles']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-142**: ['dullness', 'pigmentation', 'aging'] -> ['pigmentation', 'dullness', 'aging']. Q3 tie at 4 (aging, dullness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **F-143**: ['dullness', 'dryness', 'pigmentation'] -> ['dryness', 'pigmentation', 'dullness']. Q3 tie at 2 (dryness, dullness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **F-144**: ['acne', 'dryness', 'sensitivity'] -> ['sensitivity', 'acne', 'dryness']. Q3 tie at 4 (acne, dryness, sensitivity): fixed order (CONCERN_TIE_ORDER).
  - **F-147**: ['dryness', 'sensitivity', 'oiliness'] -> ['dryness', 'sensitivity', 'pigmentation']. Q3 tie at 4 (oiliness, pigmentation): user-selected first.
  - **F-149**: ['acne', 'dullness', 'dryness'] -> ['acne', 'sensitivity', 'dullness']. Q3 tie at 3 (dryness, dullness, sensitivity): user-selected first; mode standard -> phased (sensitivity now in top 3, so the backup pair triggers).
  - **F-150**: ['dryness', 'dullness', 'dark_circles'] -> ['dryness', 'dark_circles', 'dehydration']. Q3 tie at 4 (dark_circles, dullness): user-selected first; D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-151**: ['sensitivity', 'pigmentation', 'comedones'] -> ['pigmentation', 'sensitivity', 'comedones']. Q3 tie at 6 (pigmentation, sensitivity): user-selected first.
  - **F-152**: ['pigmentation', 'dullness', 'sensitivity'] -> ['pigmentation', 'sensitivity', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-154**: ['dullness', 'sensitivity', 'dryness'] -> ['sensitivity', 'dullness', 'dryness']. Q3 tie at 3 (dullness, sensitivity): fixed order (CONCERN_TIE_ORDER).
  - **F-156**: ['comedones', 'acne', 'pigmentation'] -> ['comedones', 'pigmentation', 'dark_circles']. Q3 tie at 3 (acne, dark_circles, pigmentation): user-selected first.
  - **F-157**: ['dullness', 'pigmentation', 'dryness'] -> ['pigmentation', 'dullness', 'comedones']. Q3 tie at 5 (dullness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **F-160**: ['oiliness', 'dryness', 'sensitivity'] -> ['dryness', 'sensitivity', 'dehydration']. Q3 tie at 5 (dryness, oiliness, sensitivity): user-selected first; D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-161**: ['acne', 'pigmentation', 'dullness'] -> ['acne', 'pigmentation', 'dehydration']. Q3 tie-break: fixed order (CONCERN_TIE_ORDER); D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-162**: ['pigmentation', 'acne', 'oiliness'] -> ['pigmentation', 'acne', 'dryness']. Q3 tie at 4 (acne, dryness, oiliness): user-selected first.
  - **F-164**: ['sensitivity', 'dryness', 'comedones'] -> ['sensitivity', 'comedones', 'dryness']. Q3 tie at 4 (comedones, dryness): user-selected first.
  - **F-165**: ['pigmentation', 'oiliness', 'dark_circles'] -> ['pigmentation', 'comedones', 'oiliness']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-166**: ['pigmentation', 'oiliness', 'sensitivity'] -> ['pigmentation', 'sensitivity', 'oiliness']. Q3 tie at 5 (oiliness, sensitivity): user-selected first.
  - **F-170**: ['sensitivity', 'dark_circles', 'dullness'] -> ['sensitivity', 'dark_circles', 'pigmentation']. Q3 tie at 3 (dullness, pigmentation): fixed order (CONCERN_TIE_ORDER); mode standard -> phased (sensitivity now in top 3, so the backup pair triggers).
  - **F-172**: ['sensitivity', 'oiliness', 'dark_circles'] -> ['sensitivity', 'oiliness', 'dark_circles']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-174**: ['dryness', 'sensitivity', 'pigmentation'] -> ['dryness', 'sensitivity', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-177**: ['oiliness', 'sensitivity', 'comedones'] -> ['oiliness', 'sensitivity', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-179**: ['dryness', 'sensitivity', 'pigmentation'] -> ['dryness', 'sensitivity', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-180**: ['comedones', 'acne', 'oiliness'] -> ['comedones', 'acne', 'pigmentation']. Q3 tie at 2 (oiliness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **F-181**: ['dark_circles', 'dullness', 'dryness'] -> ['dark_circles', 'dryness', 'pigmentation']. Q3 tie at 2 (dryness, dullness, pigmentation): fixed order (CONCERN_TIE_ORDER).
  - **F-182**: ['comedones', 'acne', 'dehydration'] -> ['comedones', 'dehydration', 'acne']. Q3 tie at 3 (acne, dehydration): state-linked first.
  - **F-183**: ['acne', 'dryness', 'comedones'] -> ['acne', 'dryness', 'dehydration']. D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-184**: ['oiliness', 'dark_circles', 'comedones'] -> ['comedones', 'oiliness', 'dark_circles']. Q3 tie: user-selected first (the form value excess_oil now counts as selecting oiliness, a django-reviewer fix).
  - **F-185**: ['dullness', 'pigmentation', 'comedones'] -> ['pigmentation', 'dullness', 'dehydration']. Q3 tie at 4 (comedones, dullness, pigmentation): user-selected first; D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
  - **F-188**: ['pigmentation', 'acne', 'oiliness'] -> ['pigmentation', 'acne', 'sensitivity']. Q3 tie at 2 (oiliness, sensitivity): fixed order (CONCERN_TIE_ORDER); mode standard -> phased (sensitivity now in top 3, so the backup pair triggers).
  - **F-190**: ['dullness', 'sensitivity', 'pigmentation'] -> ['dullness', 'sensitivity', 'dehydration']. Q3 tie-break: fixed order (CONCERN_TIE_ORDER); D-5: Dehydrated detected, dehydration (3) keeps a top-3 slot.
- **E-9 (D-4).** Fully balanced answers (normal after wash, normal later, pores not visible, no flaking) now return `Normal`. The engine never returned Normal before, so the balance floor made these cases Combination.
  - **C-004**: `Combination` → `Normal`. Its own intent line is "Normal skin — no concerns selected".
  - **C-014**: `Combination` → `Normal`. The old intent described the floor that D-4 replaces for this exact input.
  - **F-130**: `Combination` → `Normal`. Same four balanced answers. Its top_concerns are unchanged.
- **SA-3 (RS-11).** `sleep` left the questionnaire and `recommended_fields`, so a missing sleep answer no longer costs 5 confidence points. RS-11 §5 says otherwise every new user would take that penalty.
  - **C-072**: `show_confidence_warning` `True` → `False`, and `confidence_penalty` is now pinned at 10. Its three missing optionals were pores, experience and sleep. Only pores and experience still count (2 × 5 = 10), which is below the warning threshold of 15. The case still exercises the penalty path; S1-047 covers "sleep absent → 0".

## Sprint 2 (9 December 2026)

- **E-15 (owner decision 6).** Pregnancy words in the free text are no longer red flags; they switch on the pregnancy filter and show one awareness line.
  - **S1-027** ("I am pregnant and getting dark patches"): `red_flag_families` `["pregnancy"]` → `[]`, `basics_only` `true` → `false`; adds `pregnancy_filter: true` and `pregnancy_safe: true`. The case encoded the E-2 rule that decision 6 replaces. Mode stays standard.
  - New cases S2-001 … S2-007 (category S): text alone, text against "no", "melasma pregnancy", phased mode, text plus another red flag, a no-mention control, and the question's "yes".

### FC-4 camera signal (9 Dec 2026)

- **FC4-001 … FC4-013 added** (category "T. CAMERA SIGNAL (FC-4)"). New expectations, no existing case changed. New checkers: `camera_used`, `camera_after_hours`, `camera_disagreements`, `confidence_score`.
- **FC4-005 input adjusted before its first commit.** The first draft reused base answers (pimples chosen on dry skin, visible pores) that carry two contradictions of their own, so the case measured those as well as the photo. The input now uses clean dry-skin answers, so the case checks only the −15 for the photo disagreement.
- **Design rule found by FC4-005:** a camera reading that clearly disagrees with an answer scores nothing (skin type and concern scores) until the user chooses "Use what the photo shows" on the confirm screen. Otherwise the same cause was penalised twice (the photo disagreement plus the existing oily-vs-dry contradiction).

### FC-4 healthcare review follow-up (9 Dec 2026)

- **FC4-001 skin_type Oily → Combination.** Reason: the healthcare reviewer found that marked photo shine standing in for "very oily after a few hours" (the strongest oil signal) led to an Oily type and a salicylic acid cleanser from one photo with no time anchor. Shine can come from moisturiser, sunscreen, sweat or a lamp. The stand-in is now capped at `oily_tzone`, so this case is Combination. This is a safety change, not a fix to make the test pass. Owner and dermatologist to confirm the mapping in FC-5.
- **FC4-014 … FC4-017 added:** sensitivity stays in the top three when the user reports redness (camera mode), no invented Congested state in camera mode, camera shine no longer moves the barrier-damage-acne gate, and a disagreeing red photo still counts a little.

## Sprint 3 (9 December 2026)

- **E-16 (decision 3).** No salicylic acid cleanser when the reaction answer is `redness` or `burning`; a gentle non-active cleanser and one note instead. `slight` keeps it.
  - New cases E16-001 … E16-005 (category U). No existing expectation changed: F-117 and F-138 (the two existing cases that reached the acid cleanser with `redness`) only pin skin type and top concerns, which E-16 does not touch. With `burning`, no standard-mode input reaches the oily cleanser branch today (an exhaustive probe of 1,440 oily-leaning answer sets found none; they all go phased or sensitive), so the gate there is defensive and is pinned by a unit test of the builder.
- **E-16 review follow-up (healthcare + django, 9 Dec 2026).** E16-001 and E16-003 gain `next_goal_exclude` (the next goal no longer sends reactive users to a BHA toner); E16-002 gains `morning_keys_include` (proves the cleanser, not only the toner, keeps salicylic acid for `slight`); E16-003 gains `notes_include`. New E16-006 (dehydrated oily + redness) and E16-007 (dry + redness): the note does not appear where the cleanser never had an acid. New checkers `morning_keys_include`, `next_goal_exclude`. No pre-existing expectation changed.
- **CAM-1 (decisions 1 and 2).** The camera is cautious-only; no shine asks the after-hours question; "Not sure" on every question.
  - **FC4-002** `error false, camera_after_hours true` → `error true, missing_fields_include ["after_hours"]`. Reason: decision 2 — no shine in the photo no longer stands in for "normal after hours" (a camera can't see dryness); the question is asked instead. The case's intent line was updated to the new rule.
  - **FC4-010** `top_concerns_include ["dark_circles"]` → `camera_used true, top_concerns_exclude ["dark_circles"]`. Reason: decision 1 — under-eye darkness from the photo is display-only until FC-5 validates it; it no longer raises a score.
  - **FC4-011** `top_concerns_include ["pigmentation"]` → `camera_used true, top_concerns_exclude ["pigmentation"]`. Reason: decision 1 — uneven tone from the photo is display-only; pigmentation adds actives (arbutin, tranexamic acid, azelaic acid), which the camera alone may not do.
  - New CAM1-001 … CAM1-007 (category V). New checker `suggest_face_scan`.
- **CAM-1 healthcare review follow-up (9 Dec 2026).** The guard now compares every phase of a routine, not only Phase 1 (review H1: photo redness could make an acne user's plan phased, and Phase 3 adds azelaic acid that the camera-free routine never had).
  - **FC4-017** `top_concerns_include ["sensitivity"]` → `routine_keys_exclude ["azelaic_acid"]` + `notes_include` (the cautious note). Reason: decision 1. The marked red photo made sensitivity a top concern, which turned the plan phased with azelaic acid in Phase 3, an active the camera-free routine lacks. The guard now uses the camera-free routine and keeps the photo's readings on show, so sensitivity is no longer in the top three. The disagreement prompt is kept.
  - **CAM1-007** `top_concerns_include ["sensitivity"]` → `routine_keys_exclude ["azelaic_acid"]` + `notes_include`. Same reason. Its intent ("redness may make the routine gentler") holds only where the gentler routine adds no active. PROVISIONAL: the owner and the dermatologist may prefer a barrier-first plan with the later actives removed instead of the full camera-free routine (open question in the Sprint 3 report).
  - New CAM1-008 (acne, slight reaction, mild photo redness: no azelaic acid), CAM1-009 ("Not sure" on both skin-type questions is never high confidence), CAM1-010 ("Not sure" on sun exposure costs 10).
- **CAM-1 healthcare re-review (9 Dec 2026).** FC4-017, CAM1-007 and CAM1-008 also gain `notes_include ["Patch-test each new product"]`. This is an added expectation, not a changed one. When the guard falls back and the photo shows redness, a gentle-start note (patch test, two or three nights a week, stop if it stings) is added. Still open for the owner and the dermatologist: whether the full camera-free routine is the right fallback, or a barrier-first plan with the added actives removed.

## Fashion corpus (Sprint 4, FA-12, 10 December 2026)

`app/fashion/tests/fixtures/fashion_corpus.json`, run by `fashion.tests.test_fashion_corpus`. Same discipline as the skin corpus: a failing case means the rules and the corpus disagree. Triage it here before changing either side.

**76 cases at creation (88 after the review follow-up below), all passing:**
- shape: 21 (women's FFIT rows and the 3.6-inch float boundary, men's drop thresholds, missing measurements);
- undertone: 7;
- planner: 8;
- suit: 11;
- suit_fix: 4;
- suit_cloth: 5;
- shoes: 20.

Every expectation was worked out by hand from RS-4a to RS-4e (planner scores are in the case notes), not copied from engine output.

**Harness check.** Each expected value was replaced with a wrong one of the same type. Every wrong value failed, after the two boolean checks (`all_modest`, `next_all_for_next_season`) were made to check False as well as True.

**PROVISIONAL rules the corpus pins (changing them needs a line here):**
- F-005: with no high hip, the bottom hourglass is the default (RS-4a §4).
- Men's drop thresholds of 4 and 8 inches (RS-4a §3.2, convention).
- Suit heights: short below 163 cm, tall from 180 cm.
- F-057 and F-061: the rain-day row is chosen by the calendar and shows only rain-safe shoes (RS-4e lists the canvas sneaker for rain days but also says it soaks through).
- F-067: undertone only reorders an outfit's colours.

**Changed expectations:** none yet.

**FA-12 review follow-up (10 Dec 2026).** No expectation was changed. Added expectations only:
- F-031 gets `capsule_include ["hijab", "abaya"]` and F-032 gets `capsule_include ["kurti"]`, so a negative-only case can no longer pass on empty output.
- F-048 and F-049 get `errors_after {}`; F-050 gets `errors_before {}` and `errors_after {}`, so a fixed design is checked again.

New cases F-077 to F-088, 88 in all:
- the men's 2-inch hip boundary;
- the women's 1-inch top-hourglass boundary;
- the suit height cut-offs at 163 and 180 cm;
- cloth at chest 112.1 cm and height 185 / 185.1 cm;
- partial ownership (3 of 5 shirts);
- `modest` as opposed to `hijab`.

The harness now clears both content caches for each run, fails when `FASHION_CORPUS_ONLY_ID` matches no case, and asserts every case ran.

## S8-11 clinical decisions (owner decision 13, 11 December 2026)

**Changed expectation: E16-002.** `morning_keys_include ["salicylic_acid"]` was removed. Reason: owner decision 13 (RS-2 #1, the seed's own "PM" time for salicylic acid) makes the salicylic acid cleanser a night-only product; the morning now gets an active-free gel cleanser. The case still checks what E-16 decided: "Sometimes, mildly" keeps salicylic acid in the routine (`routine_keys_include`) and gets no reactive-cleanser note (`notes_exclude`). Engine right, expectation stale.

**New case: S8-11-001** (C14): camera bands plus "pus" in the free text give the `infection` red flag and the basics-only routine. No other expectation changed: the rest of the S8-11 changes (unsure reaction treated as reactive for acids and actives, no BHA toner on dehydrated skin, tranexamic acid at night next to morning vitamin C, phased textures by skin type) pass every existing case.

## IC-4 one verdict engine (Sprint 9, 11 December 2026)

The Sprint 6 TR-1 verdict (`skin/trends.py`) is replaced by the checker engine (`skin/ingredients/`). The skin engine corpus is untouched (`get_ingredient_db()` still returns only the routine rows; `test_content_sync` proves identical engine output). The TR-1 tests in `skin/tests/test_tr1.py` now run against the loaded ingredient knowledge; these expectations changed, each with its reason inline:

- **Hydroquinone for a non-pregnant user: Use with care → Not for you** (`medicine_only`). Owner spec: restricted / medicine-only means "use only with a doctor's advice". Hydroquinone is on the S8-6 prescription list.
- **A gentle duplicate of the routine (niacinamide twice): Use with care → Not needed** (`duplicate`). Owner spec "do I need it". A strong active twice (retinoid, acids, vitamin C) stays Use with care (`double_strong`). Duplicates are no longer Trend Picks.
- **Coconut oil on oily skin: Use with care → Good fit.** Owner spec: no comedogenic ratings (RS-20 §1.1: the ratings come from rabbit-ear tests and don't predict acne).
- **Clashes** are morning/night aware: the reason now names the other slot ("Use this one in the morning, or on different days").
- **Snail secretion filtrate** is now a known ingredient, so it is no longer listed as unrecognised.
- **Barrier-repair plan and niacinamide:** the old test used a fake table with niacinamide at phase 1; the real table has it at phase 2 (the plan adds it later), so the "may use now" example is sodium hyaluronate. The page always used the real table.

New corpus: `skin/tests/fixtures/checker_corpus.json`, 107 cases (`skin/tests/test_ic4_corpus.py`). First-run calibration: IC4-007 (niacinamide is phase 2, so a barrier-repair plan says Not yet) and the five vitamin C cases (ascorbic acid carries the reactive-irritant flag, so the safety level is good to know). Each has its reason in the case's `note`.
