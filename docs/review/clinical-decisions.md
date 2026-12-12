# Clinical decisions (Sprint 8, S8-11)

**Status of every row: decided by ECC with healthcare-reviewer, pending dermatologist verification.**

The owner's decision 13 (11 December 2026): ECC decides every open clinical question now, from our research (`docs/research/RS-2-clinical-evidence.md` and the sources it cites), choosing the **safe option** each time and **never adding a question for users**. The dermatologist verifies later; anything they change becomes a content migration and a corpus triage entry, as usual.

Sources are cited as RS-2 item or section, with the reference number RS-2 uses. "Keep" means today's behaviour already is the safe option.

## A. Decided by the owner on 11 December 2026 (for the record)

| # | Question | Decision | Where it lives |
|---|---|---|---|
| D-1 | Red flags for a changing or bleeding mole and a sore that doesn't heal? (Sprint 3, I18N-2) | Added in English, Bangla and Banglish, as fixed phrases and as a same-sentence rule (a mole word with a change word, or a sore word with a not-healing phrase). Basics-only routine and "see a doctor soon" advice (NICE NG12). | S8-9: `skin/red_flag_words.py`, migrations 0021 and 0022 |
| D-2 | Ask "trying to conceive"? (Sprint 3, I18N-1) | Not asked. Typing it still turns on the pregnancy filter. | Decision 10 |
| D-3 | Should pregnancy "prefer not to say" trigger the doctor's pregnancy check? (Sprint 5, Q5) | No: "prefer not to say" counts as "no" everywhere. | S8-8 |
| D-4 | How long does a doctor's change last? A way back to the app's routine? (Sprint 5, Q4) | 6 months; then "Time for a check-up" with a Book button, and the app's routine returns. | S8-8 |
| D-5 | Can doctors prescribe? Should routine steps block prescription-only medicines? (Sprint 5, Q1) | BMDC-verified doctors only, labelled and logged. The app itself never suggests one (tested over the corpus, the catalogue, masks and goals). Medicines harmful in pregnancy are refused for a patient who is or may be pregnant; isotretinoin never goes through the app. | S8-6: `skin/rx_only.py` |
| D-6 | Health data retention (Sprint 5, Q2) | Anonymise instead of delete. | S8-7 |

## B. Keep as is (today's behaviour is the safe option)

| # | Question (Sprint) | Decision | Evidence |
|---|---|---|---|
| K-1 | Keep salicylic acid (also the wash-off cleanser) and tranexamic acid blocked in pregnancy? (Sprint 1, E-3, FU-1) | Keep both blocked (`PREGNANCY_UNSAFE_FLOOR`, `skin/logic.py`). | RS-2 #16, §3.2: low-strength BHA is likely safe on small areas (Cutis 2024 [11]), so blocking it is conservative. RS-2 §3.10: no topical pregnancy data for tranexamic acid [16]. |
| K-2 | A pregnant user in a phased plan gets no acne active until Phase 3? (Sprint 1, FU-1) | Keep the phase order. The new acne note (C-3) says not to wait if spots are painful or marking. | RS-2 §3.9 (azelaic acid in pregnancy), §4 (phase order). |
| K-3 | With a BHA toner at night, peptides instead of retinol? (Sprint 1, E-14) | Keep: peptides, with retinol on other nights. | RS-2 #2: don't stack irritants; irritation leads to dark marks [5][6][7]. |
| K-4 | Should "pustule" be a red flag? (Sprint 1, E-13) | No. Pustules are ordinary inflammatory acne; deep or cystic spots are already a red flag. | AAD [7]: treat acne early in darker skin; a basics-only routine would under-treat it. |
| K-5 | Is +1 pigmentation for "marks linger" right? Does prickly heat inflate phased plans? (Sprint 1, SA-3) | Keep. The +1 applies only when acne or pigmentation is already present. Watch the phased share in the engine matrix. | RS-11 §5 ("inform rather than forbid"); no evidence for a different weight. |
| K-6 | Photo redness: the camera-free routine, or a barrier-first plan? (Sprint 3, CAM-1) | Keep the camera-free routine with the patch-test, 2–3 nights a week, stop-if-it-stings note. The camera isn't validated yet (FC-5). | RS-2 §3.2: start with wash-off products or alternate nights. |
| K-7 | Does the goal roadmap drop exfoliating acids for reactive users? (Sprint 3, E-16) | Yes; keep. | Sprint 3 decision 3; RS-2 §3.2 and [5]. |
| K-8 | Could "uneven tone" or "under-eye darkness" read as fairness pressure? (Sprint 2, FC-4 Q4) | Keep the neutral wording; uneven tone doesn't score. | No fairness framing (brief). |
| K-9 | Trend Picks: are the clinician rules right? (Sprint 6) | Keep: mercury and steroids are "Not for you"; hydroquinone gets a care note and is "Not for you" in pregnancy; benzoyl peroxide isn't blocked in pregnancy; essential oils get a care note in pregnancy; "Good fit" never on a partly read list. The retinoid rule changes (C-15). | RS-2 §6.8 (WHO, BSTI on mercury [32][33]); §6.1 (benzoyl peroxide accepted in pregnancy). |
| K-10 | Glow Challenge: block the start on a red flag? Is "4–12 weeks" right? (Sprint 6) | Keep both. | RS-2 #23, #24 (6–12 weeks; pigment takes months). |
| K-11 | Goals on a low-confidence result: hide them or show a line? (Sprint 6, SG-1) | Keep the low-confidence line. Goals never add actives on their own. | No RS-2 source; hiding is not safer here. |
| K-12 | The three 0015 content fixes (UV through cloud and car windows, the acne stop exception, caffeine)? (Sprint 3, I18N-2) | Keep. | The caffeine text matches RS-2 #5. |
| K-13 | The red-flag referral text? (Sprint 3, SA-1b finding 6) | Keep; in the dermatologist package. | Reviewed in E-2 and S8-9. |

## C. Changed in Sprint 8 (S8-11)

Each change is a content migration (0023) with a matching `load_initial_data` update, or an engine change with corpus triage in `docs/archive/corpus-triage.md`. None adds a user question. The S8-11 commit and the Sprint 8 report list what was done.

| # | Question (Sprint) | Decision | Evidence |
|---|---|---|---|
| C-1 | The phased plan ignores skin type (Sprint 3, SA-1b finding 1) | Oily and combination skin get a gentle gel cleanser and a light ceramide gel moisturiser; dry skin keeps the milk cleanser and rich cream, and its Phase 3 moisturiser is a ceramide moisturiser. No new actives. | RS-2 §3.4: lighter textures in humid months. |
| C-2 | Acne treated with niacinamide alone; a BHA toner offered on dehydrated skin (SA-1b finding 2, E-14) | No BHA toner on dehydrated skin (the seed already marks it not dehydrated-safe). An acne note: see a dermatologist if spots aren't better after 8–12 weeks or keep leaving marks. Adding benzoyl peroxide or adapalene stays a dermatologist decision. | RS-2 §3.1 (niacinamide a good first active [17]); §6.1. |
| C-3 | Acne waits until Phase 3 (week 12+) in phased plans (SA-1b finding 3, RS-2 #25) | Phase order and lengths stay (RS-2 §6.5 leaves them to the dermatologist). A note: if spots are painful, inflamed or leaving marks, don't wait for Phase 3; book a dermatologist. | AAD [7]: treat acne early in darker skin. |
| C-4 | The salicylic acid cleanser is used morning and night (E-14) | Night only; a gentle, active-free cleanser in the morning. | RS-2 #1, §3.2: PM-only is a sensible default. |
| C-5 | "Not sure" or a skipped reaction answer counts as "slight" (Sprint 3, CAM-1) | For the acid and active safety gates only, "not sure" or skipped counts as reactive. Scoring is unchanged. | RS-2 §3.2 and [5]: irritation leads to dark marks. |
| C-6 | The purge text tells every acne user they are "purging" (Sprint 3, I18N-1) | 6–8 weeks; purging only with an exfoliating acid, a few small spots in weeks 1–2; stop on spots in new places, burning, redness, swelling or a rash. The 4-week "see a doctor" line stays. | RS-2 #3, #24. |
| C-7 | Clinical wording (Sprint 3, I18N-2 English claims; SA-1b finding 4) | Niacinamide "well tolerated by most skin"; tranexamic acid "can help, smaller evidence for creams"; azelaic acid without "the only", and "may sting at first"; sunscreen every two hours outdoors and after heavy sweating; "This is reversible" becomes "This usually improves with a consistent, gentle routine"; no "safe for your reactive skin" for users who aren't reactive; softer comedone and oil claims; a clearer no-concern note; squalane only for dry skin in Phase 3; lactic acid once a week after a patch test, with sunscreen. | RS-2 #6–#10, #12, #17 [9][10][12]–[15][17][23]. |
| C-8 | The caffeine eye cream is filed as a "Serum" (SA-1b finding 4) | Filed as "Eye Cream", as in phased plans. | Consistency. |
| C-9 | Three actives in the morning (SA-1b finding 5) | With vitamin C in the morning, tranexamic acid moves to the night. | RS-2 §3.7; [5]. |
| C-10 | Steroid copy assumes a doctor prescribed it (E-2, RS-2 #30) | "If a doctor prescribed it, keep following their instructions. If you bought it yourself, don't stop suddenly; a doctor can tell you how to come off it safely." Mixed or "fairness" creams with a steroid go on the pigmentation avoid list. | RS-2 #30 (marked UNVERIFIED in RS-2: **the dermatologist checks this first**). |
| C-11 | Acid cleansers on the sensitivity avoid list (E-16 L6, not applied) | Added. | RS-2 §3.2. |
| C-12 | Glow Challenge "worse" advice says only "see a doctor" on swelling (Sprint 6) | Adds emergency care if lips or throat swell or breathing is hard, as the red-flag banner says. | Same as the swollen-face advice. |
| C-13 | Red-flag badge wording after a consultation (Sprint 5, Q6) | After a completed consultation: "You've seen a doctor about this. Follow their advice, and book again if it changes or gets worse." The Book button stays. | Avoids telling a patient who was seen to "see a dermatologist" again. |
| C-14 | No corpus case combines camera input with a red flag (FC-4 Q6) | Added S8-11-001 (camera bands plus "pus": basics only, infection family). | Test coverage. |
| C-15 | Trend Picks: reactive skin with a retinoid gets only a care note (Sprint 6) | "Not for you" for reactive users, matching the engine. | RS-2 §3.14: retinoid irritation itself causes dark marks [5][6]. |

## D. Also for the dermatologist (raised in Sprint 8 reviews, not changed)

- **Prescription list** (`skin/rx_only.py`): adapalene 0.1% and azelaic acid 10% are treated as over the counter; higher strengths are not matched by strength. Bangla-script medicine names and the DGDA brand list are missing. A prescription has no duration or steroid maximum, and doesn't pause when the doctor loses verification.
- **Anonymised research copy** (S8-7): it keeps pregnancy, age group and the exact date. The reviewers suggest the month only and a separate optional research consent; the owner chose "keep everyone's, date only". Owner and lawyer call.
- **Bangla and Banglish red-flag phrases** (S8-9): drafts; a native reader confirms.
- **healthcare-reviewer on S8-11 (NEEDS FIXES), fixed before commit:** "not sure" about reactions now counts as reactive for the next goal, the goal roadmap, the doctor's view and Trend Picks too (H1); the "you've seen a doctor" badge needs a consultation after the result that raised the red flag, within 6 months (H2); the lactic acid texts agree (once a week after a patch test; "often better tolerated by dry skin" instead of "safe for dry skin").
- **Left for you (LOW):** the hydration goal's Phase 3 ingredient list still names squalane for every skin type (only the text says dry skin only); a night with retinol and tranexamic acid has no "start on alternate nights" note; users who skip the reaction question get the "you weren't sure" note; and whether a pregnant user with ordinary acne could have azelaic acid in Phase 2 instead of Phase 3 (K-2).
- The engine matrix was regenerated after these changes: 2,468 distinct routines, phased share 45.7 %.
- **After deploy:** run `python manage.py backfill_red_flag` once, so saved results pick up the new red-flag phrases (Sprint 5 question 6).

## E. Awareness, not alarm (owner decisions N-15 and N-16, 12 December 2026; IC-8c)

The owner's words: "we will only set caution, awareness, we don't block things." Spec: `docs/plans/run-sprint-10-addendum.md`.

**The rule, for every place the checker or a related flow speaks (web, API, English and Bangla):**

1. **Nothing is blocked or hidden.** Every product stays searchable and viewable. Search results carry no "banned" or "restricted" badge; the notes are on the product page. A BSTI notice is shown in search as a plain fact (who named the product, when, why, the source).
2. **No commands.** Not "don't use", "do not buy", "stop", "never" or "hold off". Say what was found and what it means; the user decides. Allowed: "you may prefer another product", "if a doctor prescribed it, use it the way they advised", "ask a doctor if …", "check your pack".
3. **"Banned" only when literally true, with where and since:** "not allowed in cosmetics in the EU since 2022". Never for a restricted ingredient, a medicine or a product with no list; never an EU rule presented as a Bangladeshi ban.
4. **Respect the doctor:** "a prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised."
5. **A calm look:** no red (amber for caution, grey for information, "Nothing flagged" grey, not green); no "danger", "toxic", "harmful", "dangerous", "warning", exclamation marks or alert icons; one short line first (the label), details below.
6. **Both sides, specifically (N-16):** what it may do and what to know, with what use, to whom, and the source. Calm does not mean vague: "Mercury can damage the kidneys and nerves." The full benefits and side-effects content for actives is IC-11 (Sprint 11).

**Labels (engine levels and verdict keys unchanged):** `banned` and `restricted` show "Caution" (a prescription medicine: "Caution: medicine"), amber; `good_to_know` "Good to know" and `none` "Nothing flagged", grey; `partial` and `no_list` keep their headline only. The personal verdict `not_for_you` shows "Ask a doctor first" when a reason is pregnancy, a prescription medicine or a red flag, otherwise "Use with care".

**Status:** every caution text is PROVISIONAL. After the soft launch the dermatologist strengthens, softens or removes each one (`docs/review/dermatologist-package.md`, "Caution texts for review"). The texts that changed are listed in `docs/reports/sprint-10.md`.

**Not changed in IC-8c (for IC-9 and the dermatologist):** the skin quiz's red-flag banner (`skin/logic.py` `RED_FLAG_ADVICE`) still has imperatives, e.g. "Don't use steroid or mixed steroid-antifungal creams: they can make fungal infections worse." and the mole and infection first-aid lines ("don't put creams, acids or home remedies on it", "don't apply products on open, bleeding or oozing skin"). They are the quiz result, not the checker; the ring-rash line is rewritten by IC-9 under N-15, and the first-aid lines need the healthcare-reviewer before any change.
