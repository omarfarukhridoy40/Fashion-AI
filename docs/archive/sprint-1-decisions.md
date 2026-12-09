# Sprint 1 decisions (owner-approved, 9 December 2026)

The owner approved all twelve recommendations below on 9 December 2026.

> **Archived 9 December 2026.** Copied into `docs/PROJECT_BRIEF.md` §13 by the first commit of Sprint 1. The brief now wins; this file is history.

This file is the record until ECC copies it into `docs/PROJECT_BRIEF.md` §13 (and the related §10 items) as the first commit of Sprint 1. After that the brief wins, and this file moves to `docs/archive/`.

It's a separate file on purpose. Editing the brief directly would leave an uncommitted change on `sprint-0/green-build` that blocks `git checkout main` after the Sprint 0 PR merges.

## Brief decisions D-1 … D-6

| ID | Decision | Item | Notes for the implementer |
|---|---|---|---|
| D-1 | Phased mode triggers on a **Sensitized or Compromised Barrier** state. The two remaining sensitivity concern pairs stay as a backup trigger. | E-6 | Update the corpus E-category cases. Triage each changed expectation in writing. |
| D-2 | A red-flag keyword shows a "see a dermatologist" banner and limits the routine to cleanser, moisturiser and SPF (no actives). The banner carries a **Book a dermatologist** button. | E-2 | The doctor route arrives in Sprint 4. Until then, render the button only if its URL name resolves; the banner text is enough without it. Never `{% url %}` a missing route. Add corpus cases for every red-flag keyword family. |
| D-3 | Optional question: pregnant or breastfeeding, answered yes / no / prefer not to say. **Yes** removes every `pregnancy_safe=False` ingredient and uses the next safe alternative. "Prefer not to say" doesn't filter. The `caution` text shows next to each ingredient for everyone. | E-3 (needs E-4 and E-14a) | Tests prove that no unsafe ingredient, including the salicylic acid cleanser, appears for "yes" in standard or phased mode. |
| D-4 | Add a **Normal** skin type for fully balanced answers: normal after washing, normal later, pores not visible, no flaking. | E-9 | Update the masks and copy that mention Normal. Add corpus cases. |
| D-5 | A detected state guarantees its concern a top-3 slot. **Dehydrated always keeps `dehydration` in the top 3.** | E-7 | Fixes C-084, F-105 and F-179. Triage each in writing. |
| D-6 | Delete-my-data for logged-in users; a consent checkbox stored with version and timestamp; CASCADE on account delete; anonymous profiles auto-deleted after 90 days. | S-5, S-10 | Recorded now and built in **Sprint 5**, as the master plan says. Not part of Sprint 1. |

D-7 (minimum age) and D-8 (data residency) stay deferred to the lawyer.

## ECC's Sprint 0 questions Q1 … Q6

| ID | Decision | Item |
|---|---|---|
| Q1 | "old acne", "acne marks", "acne scars" (singular and plural) count as **pigmentation**, not active acne. This is clinical content: write it as a data migration plus a `load_initial_data` update, reviewed by `healthcare-reviewer`. The reviewer also decides whether text about pitted or textured scars ("holes", "dents", "pits") adds a note that topical routines won't fix them and a dermatologist can. | E-13 |
| Q2 | Whole-word matching with plural folding for free text ("tired" must not match `red`). It's in Sprint 1. | E-13 |
| Q3 | Tie-break when concern scores are equal: concerns the user selected come first, then concerns linked to a detected state, then a fixed order. Write the fixed order in code and in brief §7. | E-7 |
| Q4 | Add `makemigrations --check` to CI. | CI chore |
| Q5 | E-14 (the three routine safety bugs) is the first engine item in Sprint 1. | E-14 |
| Q6 | SA-3 uses RS-11's dark-mark tendency question instead of the Fitzpatrick skin-type question, and implements the RS-11 questionnaire as written: new fields `mark_tendency` and `pregnancy`, age `unknown`, `sleep` dropped. Update the SA-3 text in `docs/MASTER_PLAN.md` §3 to match. | SA-3 |
