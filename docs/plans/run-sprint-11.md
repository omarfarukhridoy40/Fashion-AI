# Run: Sprint 11, speed, proof, the PR #11 decisions, personal-care data, both-sides actives, My Shelf (12 December 2026)

**This is a fresh session.** The global rules of `docs/plans/run-sprints-3-5.md` apply (quality rules, PROVISIONAL decisions, stop rules), **with the speed rules below replacing the old gate routine** (owner decision N-17, 12 Dec 2026). Also:
- **Run every long command in the foreground.** Never end your turn to wait for a background task.
- **If context passes about 70%:** finish the current item, commit, push, append "State at handover" to this file, and stop.
- **Re-read this file** at the start and after any compaction.
- Bugs go through `/ecc:orch-fix-defect` (a failing test first). Clinical content is a data migration + `load_initial_data` + healthcare-reviewer.
- **Tests first for every item, not only bugs.** Sprint 10's IC-9 wrote its tests after the code. This time the report names, for each item, the test that failed first.

## Speed rules (N-17): same quality bar, much less waiting
The owner's instruction: work much faster without breaking anything or losing any goal. The review chat re-tests each PR independently, and CI is a second full gate, so repeated full runs during the sprint are waste. **What does not change:** the full gate before the PR; CI green before merge; tests first; clinical text reviewed; the CLAUDE.md non-negotiables.

1. **One long-lived container.** `docker compose up -d` once; then every command is `docker compose exec app …`, never a fresh `docker compose run` per command. Django tests with `--keepdb --parallel`.
2. **Test tiers:**
   - **While building an item:** only the tests of the code you changed (e.g. `manage.py test skin.tests.test_ic11 --keepdb --parallel`) plus `flake8` on the changed files.
   - **Once, at the end:** the full gate (flake8, `check`, `makemigrations --check`, all Django tests, JS, e2e).
   - **Never** re-run a passing suite without a change in between.
3. **e2e:** per item, only the e2e module that item touches; the whole suite once, at the end. SP-1 makes the suite itself fast.
4. **Reviews, batched:** one healthcare pass over all the sprint's clinical text, one security pass and one django pass, after the build phase and before the final gate. **Exception:** an item that touches auth, consent or deletion (OD-1 d, F1+F2) gets its security review straight after it.
5. **Parallel work.** Independent items and research go to subagents at the same time; the main agent checks each result before committing (as in Sprint 10). Items that edit the shared Bangla `.po` file commit one after another.
6. **Less ceremony:** the first docs commit, then one commit per item; brief §2/§10 and the report once, at the end; one CI watch, at the end; no polling.
7. **Read only what the item needs.** No full dumps of large data or locale files.

## Step 0: start clean on `main`
1. `gh pr view 11 --json state,mergedAt`. **PR #11 must be merged** (the owner merges it). If it is still open, stop and ask.
2. `git checkout main && git pull`.
3. **Line endings:** the working copy may show `docs/PROJECT_BRIEF.md` (and other docs) fully rewritten. If `git diff --ignore-cr-at-eol` shows nothing for a file, discard it (`git checkout -- <file>`). Then find the cause with `git ls-files --eol docs/PROJECT_BRIEF.md` and `git config core.autocrlf`, and fix it so it stops (e.g. a `.gitattributes` rule) **only if the fix itself changes no file's content**; otherwise note it in the report.
4. **Keep the `docs/data/incoming/` line in `.git/info/exclude`.** Research batch 2 is parked in that folder (IC-12 below). Sprint 10's report suggested deleting the line; that is cancelled.

## Owner decisions for this sprint
| # | Topic | Decision |
|---|---|---|
| N-18a | Trend Picks | **Owner, 12 Dec 2026:** Trend Picks keeps leaving out products whose personal verdict is "not for you" or "not needed". It is a suggestion list; the products stay in search and on their own pages. No code change; record it and add it to QA-2's invariants. |
| N-18b | Mercury label | **Owner, 12 Dec 2026:** a mercury finding reads **"Not suggested"**, not "Use with care". Calm, no command, nothing blocked. The dermatologist may add more substances later (as data). |
| N-18c | Medicine brand names in pasted lists | **Owner, 12 Dec 2026:** rule d of IC-9 applies to every prescription-medicine brand name (Retin-A, Accutane, Melacare, Tri-Luma…): pasted lists are scanned by generic name only. |
| N-18d | Dashboard consent wording | **Owner, 12 Dec 2026:** "can't be traced back to me" becomes "is not linked to me", with a new consent version, as DF-1 did. |
| N-18e | Scope | DF-5 (insights page) waits for real users (groups of 30+ can't exist before launch); DF-6 (volunteer photos) waits for the dermatologist's grading form. Both move to the waiting list. Default (review chat, 12 Dec); the owner's prompt may change it. |

Record N-18a–e in brief §13.

## Branch
`sprint-11/speed-proof-data`, cut from `main` after Step 0. One commit per item. Open the PR with `gh`, watch the checks once at the end, and **don't merge**.

**First commit (docs):** this file; the item IDs below in brief §10; N-18a–e in brief §13; the waiting list (end of this file) in MASTER_PLAN.

## Items, in order
F1+F2 and DF-3 are **"if time"**: build each one whole (tests, review, e2e) or leave it out and list it for Sprint 12. No half features.

### SP-1 · Make the test suite fast (first)
- **e2e:** `app/e2e/base.py` calls `load_initial_data` in **every** `setUp` (line 69), reloading about 900 ingredients and all seed data before each browser test. Load it once per test class (or once per run into a template database) and keep each test isolated (transaction rollback or `serialized_rollback`). No test may depend on another's leftovers. **Target: the e2e suite takes at most a third of today's time.**
- **Django tests:** make `--parallel` work locally and in CI (fix any test that shares state; Sprint 10's `core.test_i18n` language leak was one such case). Use `--keepdb` locally. CI (`.github/workflows/ci.yml`) may add `--parallel`, keeping its full coverage.
- **Measure:** before/after wall-clock times for the full gate, each tier and each CI job, in the report.

### OD-1 · The PR #11 decisions (N-18b, c, d) and two small fixes
Tests first for each part.
- **(b) "Not suggested".** Add `SafetySubstance.not_suggested` (bool, default false, admin-editable) by schema + data migration, seeded true for mercury (seed and `load_initial_data` too). A product with a finding on such a substance shows **"Not suggested"** as its safety label **and** as its personal verdict label, for everyone, signed in or out (amber, as "Caution"). Precedence of personal labels: "Not suggested" > "Ask a doctor first" > "Use with care". The reason text stays the reviewed mercury text (both sides). Add the label to the `test_ic8c` calm-word scan's expectations (it is not a command). Dermatologist package: list the flag so they can add substances.
- **(c) Generic names only in pastes.** Today only `STEROID_BRAND_TERMS` (`skin/rx_only.py`) is left out of the paste scan. Mark every term in `RX_ONLY_TERMS` as a brand or a generic (data, in one place), and make `rx_terms_in(text, brands=False)` use generics only. The brands today: retin-a, retin a, retino-a, accutane, roaccutane, melacare, tri-luma, plus the four steroid brands. Doctor routine steps keep treating brands as prescriptions. **Check that each removed brand's own generics stay in the scan** (Retin-A → tretinoin; Accutane → isotretinoin; Melacare and Tri-Luma → their actives as printed on the pack); add any missing generic. Corpus cases that change: triage each with its reason.
- **(d) Dashboard consent.** The dashboard box (`DASHBOARD_CONSENT_VERSION = "2026-12-3d"`, `templates/dashboards/dashboard.html` line 54) says "that copy is not linked to me, so it stays". The "Delete everything personal" card (line 161) says "it isn't linked to you, so it can't be found and removed later". New dashboard version (e.g. `2026-12-5d`), added to `KEEP_CONSENT_VERSIONS` (same meaning, as DF-1's L13 change). Bangla drafts PROVISIONAL. Security review straight after.
- **FA-13 label.** In the Needs Planner, an item without a checked price shows "price not checked yet" **and** the old research range (RS-4d). Label that range **"older research estimate"** so the two don't contradict each other. Cost per wear unchanged.
- **Go-live prep:** add `DJANGO_SECRET_KEY_FALLBACKS` to `render.yaml` as a secret env var (`sync: false`, empty by default). `docs/LAUNCH_CHECKLIST.md` already has the rotation steps; link them from the `render.yaml` comment.

### QA-1 · Every fixed bug becomes a property test (owner, N-17)
- **The ledger:** `docs/review/bug-ledger.md`, built from `docs/reports/sprint-*.md`, the run files' bug lists and the git log. Each bug fixed so far (engine E-items, S8 items, IC B1–B7 and W1, review HIGH/MEDIUM findings such as the cubic "-free" regex, the CSV overwriting curated products, the 500 on Unicode digits, the offline-page race, the `test_i18n` language leak, the medicine seed duplicate) gets: its ID; what broke; the root-cause class; the existing regression test; the property that generalises it.
- **Tooling:** `hypothesis` in `requirements.dev.txt` and CI. Two profiles, chosen by `HYPOTHESIS_PROFILE`:
  - `dev`: 50 examples, used during item runs (keeps rule 2 fast);
  - `ci`: 500 examples, `derandomize=True`, a deadline per example. Keep the CI django job within its current time + 50%; say in the report if that needs fewer examples.
- **One property test per bug,** beside the existing example test (keep the example tests). The shape:
  - **B1:** a safety term is found whatever mix of hyphens, spaces and case the label uses.
  - **B3:** inserting zero-width characters or non-breaking spaces anywhere never changes the parse.
  - **B5:** joining two known names with "(and)", "&" or " and " always yields both.
  - **B6:** prefixing any marker (`*`, `†`, `‡`) to a valid list never loses a name.
  - **B7:** a drug-facts list always yields its actives with strengths.
  - **Regex DoS:** checking any input up to the size limit stays under a fixed time, adversarial strings included.
  - **Import:** importing the same file twice equals importing it once; any row error rejects the whole file; a curated or demo product is never overwritten.
  - **Seeds:** for every seed loader, an admin edit followed by a reload creates no duplicate.
- **If a bug can't be generalised** (pure wording), say why in the ledger.
- **A property that fails is a newly found bug:** `/ecc:orch-fix-defect`, tests first, and add it to the ledger.

### QA-2 · Find the implicit invariants; prove them or find counterexamples (owner, N-17)
- **List them** in `docs/design/invariants.md`. Find more by reading the code (asserts, and comments saying "never", "always" or "must") and the brief's rules. Start with:
  - **Text and parsing:** `norm` is idempotent; parsing doesn't depend on case, extra whitespace or zero-width characters; order is preserved; no recognisable name is dropped; input over the size limit is cut, never an error.
  - **Safety:** every finding has a source and a date; the safety result never depends on who is signed in (including "Not suggested", N-18b); no user-facing text says "safe" (N-5); no command words and no unqualified "banned" (N-15); a recognised active with content shows both sides (N-16); the under-3 rules fire only for under-3 categories and respect their exceptions; a pasted list never matches a medicine by brand name (N-18c).
  - **Personal verdict:** signed-out users never get one; categories without a personal verdict never get one; adding a pregnancy-relevant ingredient never makes the verdict better (monotonic); the label precedence is a total order.
  - **Trend Picks (N-18a):** never include a "not for you" or "not needed" product for that user; such a product is still found by search.
  - **Routine engine:** no prescription-only item is ever suggested; no pregnancy-unsafe item for a pregnant profile; an imported product is never a routine suggestion.
  - **Import and seeds:** idempotent; all or nothing; the dedupe key is stable under case and spacing; a missing number is never estimated; an admin edit survives a reload.
  - **Privacy:** no image bytes are stored outside the opt-in `private_storage` features; anonymised rows keep the month only; after deletion, no name or email is left in marketing data; progress compares only scans with the same `measurement_version`; a camera scan is kept only under the current consent.
- **Check each with the strongest method that fits:**
  1. **Exhaustive check (a proof)** for finite input spaces, e.g. the quiz → routine engine over every answer combination. Count the space first; over about 1 million, say so and use a stated sampling method.
  2. **CrossHair** (`crosshair check`, Z3-based) for small pure functions with contracts: `norm`, `dedupe_key`, size and price parsing, verdict precedence; at most about 10 functions. Report it as "checked within CrossHair's bounds", not as a full proof.
  3. **Hypothesis** search for counterexamples on text, parser and importer invariants.
- **A status for each:** proved (exhaustive); checked symbolically (bounded); tested (N examples, no counterexample); **counterexample found** → a bug, `/ecc:orch-fix-defect`, tests first; not checkable (with the reason). Counts in the report. The checks run in CI with the `ci` profile.

### IC-12 · Personal-care data, batch 2 (574 products)
**The spec is `docs/data/incoming/IC-12-spec.md`; follow it.** It covers: moving the files, the new `ProductCategory` rows (data, no code), the importer changes (empty brand → "Unbranded"; `Product.medicated_claim`), the medicated note, the talc under-3 rule, the healthcare questions and the expected numbers (574/0; 1,578 in the catalogue; 9 "not allowed in EU cosmetics" findings; 0 restricted; 1 talc note). If a number differs, explain it; don't change code to hit it.

Three changes to the spec, from N-15:
- The medicated note becomes: **"Sold as a medicated product (%(claim)s). Medicines follow different rules from cosmetics; the pack, or the doctor who prescribed it, gives the directions."** (No "follow the pack": no commands.)
- The talc note becomes: **"In the EU, talc powders for children under 3 carry the warning 'Keep powder away from children's nose and mouth'."** (No "must".)
- Lilial and the other EU findings use the Sprint 10 wording ("not allowed in cosmetics in the EU since …", retailer source and date, "check the label on your pack"), label "Caution".

After the move, fold the spec into `docs/design/ingredient-checker.md` and remove the folder's files; **the exclude line stays** for future batches.

### IC-11 · Both sides for the common actives (N-16)
- **Which actives:** count how often each recognised active appears in the catalogue (both files). Take the 30 most frequent from this list, plus any not in the top 30 that whitening, brightening or acne products in Bangladesh rely on: niacinamide, kojic acid, alpha-arbutin, arbutin, ascorbic acid and its derivatives, tranexamic acid, glutathione, azelaic acid, licorice extract, salicylic acid, glycolic acid, lactic acid, mandelic acid, retinol, retinal, adapalene, benzoyl peroxide, sulfur, tea tree oil, centella asiatica, hyaluronic acid, ceramides, panthenol, bakuchiol, zinc oxide, titanium dioxide. **Plus the medicated actives from batch 2:** ketoconazole, permethrin, coal tar, zinc pyrithione, triclosan, salicylic acid in shampoo. Write the counts in the report.
- **For each active (data on `Ingredient`, admin-editable, data migration + `load_initial_data`):**
  - **What it may do**, realistic, with a time frame where a source gives one (e.g. "usually 8–12 weeks"), never a promise and never "makes you fair";
  - **What to know**: specific side effects;
  - **The pregnancy point**, only where a source states one;
  - **Sources**: regulator, professional body or peer-reviewed review (EU SCCS opinion or CosIng, AAD, NHS, DermNet, BNF for medicines). **Open each source and check the sentence there** (as in Sprint 10). Where evidence is weak, say so in plain words (e.g. topical glutathione).
- **Where it shows:** the product page and the paste result, under each recognised active, collapsed after the first line on phones. N-15 and N-16 wording; the `test_ic8c` scan covers the new texts.
- Bangla drafts PROVISIONAL (`docs/review/bangla-review.md`); every text goes to the healthcare reviewer and into the dermatologist package.

### F1 + F2 · My Shelf, clash check, my avoid list (research F1/F2; if time)
**Source:** `owner-research/2026-12-user-problems-and-features/05-feature-ideas-scored.md` is private; what you need is here.
- **F1 · My Shelf (signed-in only):**
  - The user adds products they own: from the checker's search (catalogue products) or a pasted ingredient list with a name they type. Optional "opened on" date (stored only; no reminders this sprint).
  - **Clash check, rules as data:** a new admin-editable table of ingredient-group rules (group A, group B, when: same routine / same evening / any; level; text; source; PROVISIONAL flag). Seed a short list with sources: a retinoid with an exfoliating acid (AHA/BHA) in the same evening; benzoyl peroxide with a retinoid in the same routine; more than one exfoliating acid product in one routine; more than two products with strong actives in one routine. Every rule is **PROVISIONAL until the dermatologist signs it** (dermatologist package).
  - **Against the user's profile:** pregnancy and reactive-skin points from the existing personal verdict, for the shelf as a whole.
  - **Suggested order**, morning and night: the usual thinnest-to-thickest order (cleanser, toner, serum, moisturiser, sunscreen in the morning), with its source.
  - **"If you want fewer actives"** (not "stop"): which product carries the most clash points. No commands (N-15).
  - **Share my routine:** off by default. A revocable, unguessable link (and a card) showing product names, the order and the clash notes only. **Never** profile data (no pregnancy, skin answers, age group or verdict reasons). `noindex`, `no-store`, no login needed to view.
- **F2 · My avoid list and reactions (in My Shelf):**
  - "I reacted to this product": the app shows the ingredients it shares with the user's other reacted products, as facts ("in 2 of the products you reacted to"), with "this may or may not be the cause; a dermatologist can patch-test to find out".
  - The user can add ingredients to **"My avoid list"** (a different thing from the engine's `AvoidIngredient` table; name it so in code). The checker then shows "On your avoid list: X" in the personal reasons, label "Use with care".
  - A patch-test tracker on the page (start date, "day N of 7", a note). No reminders.
- **Privacy:** reactions are health data. The consent text must name the shelf, reactions and avoid list (a new consent version, asked again where needed). "Delete my data", the API delete and account deletion delete all of it; **no anonymised copy** of reactions or the shelf. Security review straight after this item.
- **Tests first;** e2e on a phone (EN and BN, axe).

### DF-3 · Optional district (if time)
An optional district on the profile and the booking, never in the quiz: the 64 districts of Bangladesh from an official list (source in the code), English and Bangla names. Stored on the live profile only; **not** in the anonymised copy until the insights page (DF-5) is designed with its 30+ rule. Deleted with "Delete my data".

### LOW · Small items
- PR #10: search filters on the similarity annotation, so the GIN index isn't used; the unused `IngredientAlias.norm` index; a pasted list isn't checked against BSTI-named products.
- Each with a test where behaviour changes.

## Reviews
Batched (speed rule 4): healthcare (OD-1 b, IC-12's medicated note and talc rule, IC-11, F1's clash rules), security (OD-1 d and F1+F2 straight after them; then one pass), django (all). Fix all findings in one pass; check any cited source on its own page before changing a sentence.

## Done when
- the full gate passes once at the end and CI is green;
- `docs/reports/sprint-11.md` includes: the speed numbers (before/after); the bug ledger totals (bugs → properties; new bugs found); the invariant statuses; the IC-12 numbers against the spec; the IC-11 active counts; for each item, the test that failed first; the owner and dermatologist lists;
- brief §2/§10/§13 are updated, the session is saved (`/ecc:save-session`), and the summary is posted. **Don't merge.**

## Waiting list → Sprint 12 (not this sprint)
- F1 + F2 or DF-3, if not built here;
- DF-5: private insights page (district, age group, season, groups of 30+), after launch, once real users exist;
- DF-6: volunteer photo programme (FC-5), once the dermatologist's grading form exists; reuse `private_storage`;
- the earlier waiting list in MASTER_PLAN (booking reminders, admin two-factor, email verification, "trying to conceive", women's suits).
