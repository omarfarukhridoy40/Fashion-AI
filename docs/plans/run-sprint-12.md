# Run: Sprint 12, the PR #12 decisions, My Shelf, small proofs (12 December 2026)

**This is a fresh session.** The global rules of `docs/plans/run-sprints-3-5.md` apply (quality rules, PROVISIONAL decisions, stop rules), with the **speed rules of `docs/plans/run-sprint-11.md` (N-17)** in place of the old gate routine. Also:
- **Run every long command in the foreground.** Never end your turn to wait for a background task.
- **If context passes about 70%:** finish the current item, commit, push, append "State at handover" to this file, and stop.
- **Re-read this file** at the start and after any compaction.
- Bugs go through `/ecc:orch-fix-defect` (a failing test first). Clinical content is a data migration + `load_initial_data` + healthcare-reviewer.
- **Tests first for every item;** the report names, for each item, the test that failed first.
- **Don't touch `render.yaml` or hosting settings.** Going live is a separate run (GO-1) after this sprint.

## Step 0: start clean on `main`
1. `gh pr view 12 --json state,mergedAt`. **PR #12 must be merged** (the owner merges it). If it is still open, stop and ask.
2. `git checkout main && git pull`. Discard any file where `git diff --ignore-cr-at-eol` shows nothing.
3. **Keep the `docs/data/incoming/` line in `.git/info/exclude`** (future research batches).

## Owner decisions for this sprint
| # | Topic | Decision |
|---|---|---|
| N-19a | A medicine brand pasted alone | **Owner, 12 Dec 2026: yes.** When the whole paste, without a strength or form, is exactly one medicine brand name, show the finding of the medicine it contains (with its pregnancy note). Inside a longer list, brand names still never match (N-18c keeps its purpose). |
| N-19b | BSTI-named mercury products | **Owner, 12 Dec 2026: yes.** A product a BSTI notice names **for mercury** reads "Not suggested", like any mercury finding (N-18b). Other BSTI-named products stay "Caution". |
| N-19c | The IC-11 keys not added | **Owner, 12 Dec 2026: yes.** Add `retinal`, `adapalene`, `ketoconazole`, `permethrin`, `coal_tar`, and give plain "Arbutin" (beta-arbutin) its own entry apart from alpha-arbutin. |
| N-20 | Hosting for the soft launch | **Owner, 12 Dec 2026:** free hosting. Google Cloud Run (Singapore) + Supabase free (Singapore) if a card is available; otherwise Render free (Singapore) + Supabase free. Cloudflare in front, GitHub Actions backups. Built in GO-1 after this sprint; **nothing to build here**. |
| Bangla | Review | The owner, a native Bangla speaker, reviews `docs/review/bangla-review.md` himself. Keep that file complete and in order: **the consent texts first**. |

Record N-19a–c and N-20 in brief §13 (owner, 12 Dec 2026, ~23:04).

## Branch
`sprint-12/decisions-and-shelf`, cut from `main` after Step 0. One commit per item. Open the PR with `gh`, watch CI once at the end, and **don't merge**.

**First commit (docs):** this file; the item IDs below in brief §10; N-19a–c and N-20 in brief §13; the waiting list (end of this file) in MASTER_PLAN.

## Items, in order

### IC-13 · The five new ingredients and arbutin (N-19c)
- **The texts already exist:** `docs/research/ic11-actives-part-b.md` (sections for retinal, adapalene, ketoconazole, permethrin, coal tar), written and source-checked in Sprint 11. Use them; re-open a source only where a sentence changes.
- **New `Ingredient` rows** (data migration + seed + `load_initial_data`, filling empty fields only so admin edits survive), each with its INCI name and the common label spellings as aliases (e.g. "Retinaldehyde" for retinal; "Coal Tar", "Coal Tar Solution" for coal tar). Attach the both-sides texts (may do, what to know, pregnancy note only where a checked source states one, sources).
- **Retinal and adapalene are today folded into the retinol family** (`skin/ingredients/match.py` `FAMILIES`; "retinal" and "retinaldehyde" are synonyms on the retinol row). Splitting them out must **keep every safety behaviour of the retinoid family**: the pregnancy flag, the reactive-skin rule, any clash or routine rule that names retinoids. Write a test first that pins today's flags for both names, then split, then show the flags are unchanged and only the entry and its text are new.
- **Ketoconazole, permethrin, coal tar:** recognition and both sides only. Their safety status is unchanged (the IC-12 medicated note stays; coal tar's EU status and whether ketoconazole and permethrin are prescription-only in Bangladesh stay **questions for the healthcare reviewer and the dermatologist**, not findings).
- **Arbutin:** a separate entry for INCI "Arbutin" (beta-arbutin), apart from "Alpha-Arbutin". EU Regulation 2024/996: alpha-arbutin at most 2 % in face creams and 0.5 % in body lotions; arbutin at most 7 % in face creams; hydroquinone only at trace level in both. Each entry shows its own limit and text. Check every existing rule or text that mentions arbutin and assign it to the right one.
- **Report:** which catalogue products change (new recognised names, any label change) and the new count of distinct unknown names. Corpus cases for each new key and for arbutin vs alpha-arbutin.

### OD-2 · A medicine brand pasted alone (N-19a)
- **Rule:** normalise the whole paste; remove strengths and form words (numbers with mg, g, ml, %, and words such as gel, cream, ointment, lotion, tablet, capsule); if what remains is **exactly one** medicine brand name (the brand terms of `skin/rx_only.py`, or a `MedicineProduct` brand by its full normalised name), show that medicine's finding: what it contains, the prescription note, the pregnancy note where the medicine has one. Wording under N-15/N-16, e.g. "This looks like a medicine name. Accutane contains isotretinoin." No commands.
- **Inside a longer list, brand names never match** (N-18c). A paste with two or more names, or a brand plus other words, behaves as today.
- **Brand → generic mapping** only from a source (the pack, MedEx, or the existing `rx_only` notes: Retin-A and Retino-A → tretinoin; Accutane and Roaccutane → isotretinoin; Melacare and Tri-Luma → their actives as printed). A brand with no sourced mapping shows the general prescription-medicine note only.
- **Tests:** IC4-113 goes back to pasting the brand, with the new expectation and a written reason; a property test: any list of two or more names that includes a brand gives no brand match; a whole paste that is exactly a brand (with or without a strength) always does.

### OD-3 · BSTI-named mercury products (N-19b)
- `BannedProduct` has only free-text `reason`. Add a link to the substance the notice names (nullable FK to `SafetySubstance`, admin-editable), set by data migration for the notices that name mercury (check each notice's own text; say how many in the report).
- A product whose notice names a `not_suggested` substance reads **"Not suggested"** (safety label and personal label, for everyone, as N-18b). Other BSTI-named products stay "Caution". The exact full-name match rule stays (no brand-level matching).

### QA-3 · Sprint 11 leftovers
- Property tests for B5, B7, R-76, R-93 and R-100 (`docs/review/bug-ledger.md`), each beside its example test.
- **e2e:** make the per-class clean-up cheaper (a TRUNCATE of the changed tables in place of `flush`) so the suite gets back to about a third of the Sprint 10 time (487 s). Measure before and after.

### SEC-1 · The two OD-1 security LOWs
- **Consent API:** the client sends the consent text version it showed; the server stamps consent only when that version is the current one, else returns 400 with the current version. The web forms already do this; the API must too. Tests for both.
- **Small groups in anonymised rows:** no export, staff page or query helper may show a group of fewer than 30 people (the N-7 rule). Add one shared helper that enforces it and use it everywhere such counts are shown; test it. Write a short note in `docs/design/` on what the anonymised rows hold and why the minimum group size protects them. No change to what is stored unless the security reviewer asks for it.

### F1 + F2 · My Shelf, clash check, my avoid list (research F1/F2)
The spec in `docs/plans/run-sprint-11.md` ("F1 + F2") applies **unchanged**. In short:
- **My Shelf (signed-in only):** products the user owns, from search or a pasted list with a typed name; optional "opened on" date (stored only).
- **Clash check:** rules as data in a new admin-editable table, seeded with a short sourced list (retinoid + exfoliating acid in one evening; benzoyl peroxide + retinoid in one routine; more than one exfoliating-acid product in one routine; more than two strong-active products in one routine). **Every rule PROVISIONAL until the dermatologist signs it.** With IC-13, retinal and adapalene count as retinoids here.
- Profile points for the whole shelf (pregnancy, reactive skin), a suggested morning and night order with its source, and "if you want fewer actives" (no "stop": N-15).
- **Share my routine:** off by default, revocable unguessable link and card with product names, order and clash notes only. **Never profile data.** `noindex`, `no-store`.
- **My avoid list and reactions:** "I reacted to this product" shows the shared ingredients as facts, with "this may or may not be the cause; a dermatologist can patch-test to find out"; the user can add ingredients to "My avoid list" (a different thing from the engine's `AvoidIngredient` table), and the checker then shows "On your avoid list: X" under "Use with care". A patch-test tracker on the page, no reminders.
- **SEC-1 security review LOW-1 (13 Dec 2026):** the new consent text is the moment to close the web forms' stale-tab gap:
  render the shown version as a hidden `consent_version` in the questionnaire consent box (and its confirm and goals
  re-posts) and the dashboard box, and refuse an old one with the form message, as `api.views.consent_version_refusal`
  does for the API.
- **Privacy:** reactions are health data. A new consent version naming the shelf, reactions and avoid list; "Delete my data", the API delete and account deletion remove all of it; **no anonymised copy**. **Security review straight after this item.**
- Tests first; e2e on a phone (EN and BN, axe).

### DF-3 · Optional district (if time)
The spec in `docs/plans/run-sprint-11.md` ("DF-3") applies unchanged: 64 districts from an official list (source in the code), EN and BN names, optional on the profile and the booking, never in the quiz; live profile only, not in the anonymised copy; deleted with "Delete my data". Build it whole or leave it for Sprint 13.

## Reviews
Batched (speed rule 4): healthcare (IC-13 texts and the retinoid split, OD-2 wording, OD-3, F1's clash rules), security (SEC-1, and F1+F2 straight after it; then one pass), django (all). Fix all findings in one pass; open any cited source on its own page before changing a sentence.

## Done when
- the full gate passes once at the end and CI is green;
- `docs/reports/sprint-12.md` has: for each item, the test that failed first; the IC-13 product changes and unknown-name count; the OD-3 count; the e2e times before/after; the security notes; the owner and dermatologist lists;
- `docs/review/bangla-review.md` lists every new Bangla text, consent texts first;
- brief §2/§10/§13 are updated, the session is saved (`/ecc:save-session`), and the summary is posted. **Don't merge.**

## Waiting list → Sprint 13 (not this sprint)
- DF-3, if not built here;
- the owner's Bangla corrections (when the owner sends them: update the `.po` files and the seeds from `bangla-review.md`);
- the dermatologist's answers (clash rules, medicated status, pregnancy flags without a source);
- DF-5 insights (after launch, groups of 30+); DF-6 volunteer photos (needs the dermatologist's grading form);
- a BSTI-named product with no linked substance (owner, 13 Dec 2026; healthcare review M2 of R-103): a pregnant user then gets no pregnancy guidance and the "pregnant_unchecked" reason is hidden. Reachable only if an admin removes a link, deletes the mercury row (`on_delete=SET_NULL`) or adds a notice without one; all 25 rows are linked today. Suggested: show that reason in this case, `on_delete=PROTECT` (a migration), the pregnancy effect in the field's help text;
- the earlier MASTER_PLAN waiting list.

## State at handover (12 December 2026, first session, after QA-3)

Context passed about 70 %, so the run stops here after a finished item. **Pushed** on `sprint-12/decisions-and-shelf`
(no PR yet): `3af8ee6` docs, `2ae831e` IC-13, `432a614` OD-2, `6d0a5bd` OD-3, `3655969` fix B5b, `a5e6e76` fix R-100b,
`45e429e` QA-3 (plus this handover commit). Everything so far, with the test that failed first for each item, the IC-13
product changes and unknown-name count, the OD-3 count and the e2e times, is in **`docs/reports/sprint-12.md` (draft)**.

**Next session, in order:** re-read this file; SEC-1 (security review straight after); F1+F2 (security review straight
after); DF-3 only if time; then the batched reviews, the full gate once, the PR, CI once; finish the report, brief §2/§10/§13,
`/ecc:save-session`, the summary. **Don't merge.**

**Still owed from the finished items (do them in the batched review pass, not before):**
- healthcare-reviewer: IC-13 texts and the retinoid split, OD-2 wording, OD-3, later F1's clash rules. (OD-3's question,
  the 2022 reason naming hydroquinone on all 17 rows, was fixed on 13 Dec 2026 as its own commit, migration `skin 0053`,
  and reviewed then: safe, see the report. Its review found a pregnancy-note gap for pasted BSTI product names, fixed the
  same day as R-103, reviewed; open questions M1-M3, L1, L6 in the report's OD-3 section.);
- django and code review: everything, including the two QA-3 fixes (`skin/ingredients/match.py` `_whole_name_known`,
  `fashion/price_data.py` `merge_shops`: a renamed shop found by its key, website filled only when empty);
- `docs/review/bangla-review.md`: put **the consent texts first** (SEC-1 and F1 bring a new consent version); IC-13 and OD-2
  drafts are at the end of the file, OD-3 has no new text.

**13 December 2026, owner request (before SEC-1):** the 2022 BSTI reasons now name hydroquinone for Aneeza Gold Whitening
Cream and Gold Whitening Cream only (seed, migration `skin 0053`, tests first in `test_od3.ReasonTest` /
`ReasonMigrationTest`; report OD-3 section). The dev DB is migrated to `skin 0053`. Then R-103: a pasted BSTI product named
for mercury now gets the pregnancy note and reason (`test_od3.PregnancyTest`, code and healthcare reviews done). Then, by
owner request: T4 fixed in the test runner (`66831ca`), R-104 and R-105 (`b71a942`: পারদ in Bangla; a pasted BSTI name shows
mercury's text), M2 on the Sprint 13 list; pushed. Then SEC-1 (consent version check in the API; `group_counts` and the
counts-only admin page; `docs/design/anonymised-rows.md`; security review straight after). It brings no new consent text,
so no new consent version. **Next: F1+F2.**

**Working notes:** the app container stays up (`docker compose exec app …`); the dev DB is migrated to `skin 0052` and holds
both product CSVs (1,578 products). `docs/` is not mounted in the container. Files are CRLF in the working copy: edit
with a script that keeps the line endings. `skin.tests.helpers.SeededPropertyTestCase` runs seeded Hypothesis examples in
their own transaction; give database reloads `deadline=None`. In a module that imports Django's `settings`, import
Hypothesis's as `hypothesis_settings`. Content migrations go into `test_content_sync.CONTENT_MIGRATIONS`. The full gate has
not run yet in this sprint (only each item's own tests, all green).

## State at the end (13 December 2026)

Done and pushed on `sprint-12/decisions-and-shelf`: SEC-1 (`8c99214`), T5 (`b6021b9`), F1 (`4b331c6`), F2 (`b9fe928`), the
F1/F2 review fixes (`bde0236`, migration `skin 0055`), the phone e2e (`891996f`: `e2e/e2e_shelf.py`, EN and BN, axe, passed
first time), the batched reviews of IC-13, OD-2, OD-3, QA-3, T4 and SEC-1 (`08e38ed`: R-107 steroid brand alone, R-108
isotretinoin page note, R-109 shop reload by evidence). DF-3 not built. Final gate: flake8, check, no migrations, 1,885 tests
OK (skipped=3); e2e 27 OK. PR opened with `gh`, CI checked once, **not merged**. Report: `docs/reports/sprint-12.md`.
