# Run: Sprint 10, data, steroid check, sunscreen coach, progress (12 December 2026)

**This is a fresh session.** The global rules of `docs/plans/run-sprints-3-5.md` apply (quality rules, PROVISIONAL decisions, stop rules), plus:
- **Run every long command in the foreground.** Never end your turn to wait for a background task.
- **Split the gate:**
  - flake8 + `check` + `makemigrations --check`;
  - `manage.py test skin`;
  - the other apps (`ai api core doctor fashion growth metrics user` + any new app);
  - JS tests;
  - e2e, one module at a time.
- **If context passes about 70%:** finish the current item, commit, push, append "State at handover" to this file, and stop.
- **Re-read this file** at the start and after any compaction.
- Bugs go through `/ecc:orch-fix-defect` (a failing test first). Clinical content is a data migration + `load_initial_data` + healthcare-reviewer.

## Step 0: PR #10 (Sprint 9)
At the end of Sprint 9, PR #10's checks were: django, docker, js and audit green; **e2e red** (failed after about 3 minutes, as on 11 Dec 18:15 UTC).
1. `gh pr checks 10`. If e2e is still red, `gh run view <run id> --log-failed` and find the failing test.
2. Fix it **on `sprint-9/ingredient-checker`** (tests first if it is a bug, not a flaky wait), push, and watch the checks until all 5 are green.
   - The review chat could not read the CI log. A local CI-like run (DEBUG off, locmem cache) passed `CheckerFlowTest`. Its only failures came from the sandbox: the MediaPipe CDN was blocked, and different fonts tripped axe `scrollable-region-focusable` on `/staff/metrics/` (`div[data-testid="daily"]`). If CI shows that axe rule too, give that div `tabindex="0"`, `role="region"` and an `aria-label`.
3. **Merge only if the owner's prompt for this session says to:**
   1. `gh pr merge 10 --merge --delete-branch`;
   2. `git checkout main && git pull`;
   3. watch CI on `main`.
   
   **If the prompt doesn't say so,** stop and ask.

## Owner decisions for this sprint
**D1 is decided by the owner. The owner's prompt may change D2; if it says nothing about it, use the default below** and record it in brief §13 as "default, 12 Dec 2026".

| # | Topic | Decision |
|---|---|---|
| D1 | The checker covers every personal-care product | **Owner, 12 Dec 2026: Fashion AI is a one-stop lifestyle app, so the checker covers every personal-care and cosmetic product, not only face skincare (baby, hair, lip, makeup now; body care and more later).** Load all 1,005 rows. Face-skincare groups get the personal verdict; the others get the safety check only, plus the group's own rules (e.g. the under-3 rules for baby products). New groups must be addable as data, without code changes. |
| D2 | Steroid-cream check (IC-9) and sunscreen coach (IC-10) | **Both in this sprint** (default). |
| N-9 | Fashion prices | Build with the current 64-row data (owner, 11 Dec). This lifts the fashion freeze for FA-13 only. |
| N-12 | The 1,005-product file | Parked in `docs/data/incoming/` until this sprint; IC-8 moves it in. |

## Branch
`sprint-10/data-and-checker`, cut from `main` after Step 0. One commit per item. Open the PR with `gh`, watch the checks, and **don't merge**.

**First commit (docs):**
- this file;
- `docs/data/fashion/` (on disk, untracked since 11 Dec; FA-13 reads it);
- the item IDs below in brief §10;
- D1, D2 in brief §13;
- the Sprint 11 list (end of this file) in MASTER_PLAN's waiting list.

## Items, in order

### IC-8 · Product data refresh (1,005 products)
**The spec is `docs/data/incoming/IC-8-spec.md`; follow it.** That folder is excluded from git on the owner's PC, so read it from disk. In short:
- Move the new CSV and `SOURCES.md` into `docs/data/`, fold the spec into `docs/design/ingredient-checker.md` (a "Data refresh, 12 Dec 2026" section), and remove the `incoming/` folder. Tell the owner to delete the `docs/data/incoming/` line in `.git/info/exclude`.
- **Categories become data (D1).** A `ProductCategory` table replaces the hard-coded `CATEGORIES`/`PRODUCT_CATEGORIES`/`LEAVE_ON_CATEGORIES`/`CATEGORY_NAMES`:
  - key, English and Bangla names;
  - `application` (leave-on / rinse-off / either);
  - `personal_verdict` (true only for face skincare);
  - `under_3` (children's products);
  - the research group names that map to it.

  Seed it by data migration + `load_initial_data`, editable in the admin. `Product.category` points to it (migrate the existing values). **A new group in a future research file is then a new row, not a code change.**
- **Seed rows:**
  - the current ones;
  - night cream → moisturiser; whitening/beauty cream → `whitening_cream`; face mask → `mask` (either);
  - new: `lip_care`, `baby` (under 3), `hair`, `makeup` (all leave-on, no personal verdict).
- Groups with no personal verdict show the line "Personal fit is worked out for face skincare only." Baby products also show: "Checked against the EU rules for children under 3."
- Bugs, tests first:
  - **B6:** a list starting with `*` reads as no list (Cos De Baha Niacinamide Toner, live in `main` once PR #10 merges).
  - **B7:** the US drug-facts layout (Porcelana ×2, Neutrogena SPF 45).
  - **W1:** "lightening"/"lightener" join `WHITENING_WORDS`.
- **Safety content for children's products** (rules keyed on `under_3`; each row needs its source and date and a CosIng check; PROVISIONAL wording; healthcare-reviewer):
  - **propylparaben / butylparaben:** EU 1004/2014. Leave-on products for children under 3 must say "Do not use on the nappy area"; nappy-area leave-on products may not contain them. Real cases: 2 Johnson's baby creams.
  - **salicylic acid** (and its salts): not to be used in products for children under 3, except shampoos. EU Annex III entry 98 (as replaced by EU 2019/1966) and Annex V entry 3. No real case yet; test with a made-up fixture.
  - **iodopropynyl butylcarbamate:** not for children under 3, except bath products, shower gels and shampoo. EU Annex V entry 56. No real case yet; fixture test.
  - Pasted lists have no category, so these rules apply only to catalogue products and to a paste the user marks "for a baby" (one optional checkbox on the paste page).
  - The MI and MCI/MI regulation references were checked on 12 Dec; drop their PROVISIONAL flag if the reviewer agrees.
  - Triclosan stays a question for the reviewer.
- **Expected after import:**
  - 1,005 products, 0 rejected; 409 with a list / 596 without; 126 flagged;
  - **25 banned** findings (the 21 + Superdrug Vitamin E Nourishing Night Cream, Guerniss Alpha-Arbutin Whitening Facial Cream, Missha M Perfect Cover BB Cream, Guerniss BB Cream);
  - **3 restricted** (Cos De BAHA, Porcelana Day and Night);
  - about 880 distinct unknown names.

  If a number differs, explain why in the report. Don't change the code to hit it.
- Add the new cases to the IC corpus. The existing expectations stay as they are.

### IC-8b · Two small fixes from the PR #10 review
- **The checker's usage count is never saved.** `record("ic_check")` is a no-op because `ic_check` is not in `DailyEventCount.EVENTS`, and `record()` drops unknown names. Add `ic_check` and `ic_search` (choices migration), and show them on `/staff/metrics/`. Test first.
- **A signed-in product page is browser-cached.** `/skin/check/p/<pk>/` (and the API twin) sends `private, max-age=300` to a signed-in user without a skin profile; on a shared phone the signed-in page (nav with the user) stays in the cache after logout. Use `no-store` for any signed-in request; keep `private, max-age=300` for signed-out ones. Test.

### IC-9 · "Is this cream a steroid?" + ring-rash red flags (research F3)
**Why:** the biggest local skin harm in Bangladesh is steroid creams from pharmacies, used on fungal rashes (chronic, spreading tinea) or on the face for "whitening". No app covers it. The research note is `owner-research` F3 (not in git; this section is the spec).
- **Medicine names.** Searching a steroid cream by brand or generic must find it and say what it is.
  - Extend the restricted list with the topical steroids and the steroid **combination** creams sold in Bangladesh: generic names (e.g. clobetasol, betamethasone, mometasone, fluocinolone, and combinations with an antifungal or antibiotic) and their Bangladeshi brand names.
  - Every brand name needs a source URL and date from a drug register or a Bangladeshi drug database page. **Never a brand without a source; never guess one.**
  - Store them as searchable medicine entries (not cosmetics, never recommendable).
  - Data migration + `load_initial_data`, healthcare-reviewer.
- **What the result says** (restricted level, the existing S8-6 steroid reason, plus):
  - "a steroid medicine: use it only on a doctor's advice";
  - "never on the face to lighten skin";
  - "never on an itchy ring-shaped rash: it can make a fungal infection spread".

  **Never suggest another medicine or a dose.**
- **The red-flag flow:** an optional 3-question check offered on a steroid result ("Using it on a rash?"):
  - an itchy ring-shaped or round patch;
  - it is spreading;
  - it came back or got worse after a cream.

  Any yes → "Please see a doctor" with the booking link (existing doctor booking). This is not the skin quiz and adds no quiz question (owner rule). Reuse the red-flag machinery and wording style (S8-11).
- English and Bangla. Healthcare-reviewer on all wording; flag it for the dermatologist package (`docs/review/dermatologist-package.md`, first item).

### IC-10 · Sunscreen coach (research F8)
- **How much:** the face-and-neck amount (the "two-finger" rule), with a simple drawing (inline SVG, no photo). Every number needs a cited source (dermatology body or SCCS/EU guidance). Healthcare-reviewer.
- **Cost per day of correct use** on each sunscreen's checker page when its size and price are known.
  - Parse the size from `variant` (g and ml treated alike; oz converted; give up on anything unclear).
  - Use the price range, e.g. "Tk 550, 50 g ≈ 40 days at the right amount ≈ Tk 14 a day".
  - No size or price → don't show it. **Never estimate a missing number.**
- **A list page** of sunscreens with a known cost per day, cheapest first, each with its safety level. It is a list, not a suggestion: imported products stay non-recommendable. Signed-in users with a profile see their personal verdict on each row, as on the product page.
- **Tips:** reapply after sweating or 2 hours outdoors; a hot-day midday reminder as text (no notifications).
- English and Bangla; Bangla digits in Bangla.

### DF-1 · Save each camera scan's numbers
- New `CameraScan`: owner (user, or the anonymous profile's session as the quiz does), `measurement_version` (from `skin/camera.py`), the validated numbers, the bands, the quality summary, `created_at`.
  - **Never a photo**, never a frame.
  - Saved only when the user has given the current consent.
- **Consent:**
  - The consent text must say that the scan numbers are kept to show progress and, if the account is deleted, kept without the name for research (the same rule as results, S8-7).
  - New consent version, added to `skin.anonymise.KEEP_CONSENT_VERSIONS` only if its text names that.
  - Healthcare-reviewer + security-reviewer.
- **Deleting:** "Delete my data" anonymises scans like results (no user link, month only, IC-0b), or deletes them for older consent versions.
- Tests first; e2e: the fake-camera flow saves one scan and stores no image.

### DF-2 · "My skin progress"
- A signed-in page: scans over time, per signal (shine, redness, dark circles, uneven tone), in plain words ("T-zone shine: marked → mild since 12 Jan").
- It shows a trend only with 2+ scans of the **same** `measurement_version`; otherwise "We changed how we measure; scan again to compare."
- Always say that light and camera change the numbers, and suggest scanning in the same place and light.
- No medical claims, no "your skin is better/worse", no before/after photos.
- Server-rendered SVG chart (no new JS library). English and Bangla, phone first, axe clean.

### DF-4 · Separate marketing opt-in (decision N-7)
- One unticked checkbox, "Send me skin tips and offers", at sign-up, at booking and in account settings.
- Store `marketing_opt_in`, `marketing_opt_in_at` and the text version.
- Opting out is one click in settings and via a signed link for later emails. **No sending** is built in this sprint, only the consent record and a staff CSV of opted-in emails (staff only, logged).
- After deletion, no name or email is kept for marketing (N-7). Security-reviewer.

### FA-13 · Fashion prices and shops (decision N-9)
- Import `docs/data/fashion/fashion-item-prices.csv` (64 rows) and `fashion-shops.csv` (26 rows): a `load_fashion_prices` command, idempotent (item + gender + tier updates, never duplicates). The CSV is the source of truth.
- Show ranges where the Needs Planner and Suit Studio name an item. The display rules (handbook doc 10, repeated here):
  - keep `date_observed` as text plus the source URL, and show "checked Dec 2026";
  - rows observed before 2025, or with `low`/`low-medium` confidence, show "approximate, older price";
  - VAT-exclusive brand prices say "about";
  - **an item with no price row says "price not checked yet"** plus the shop search link, never a guess;
  - Bangla digits in Bangla.
- Shops: merge with the existing 14 `Shop` rows by name (no duplicates); keep each shop's sources.

## Reviews
- healthcare-reviewer: IC-8 safety notes, IC-9 (all wording and the medicine list), IC-10 numbers, DF-1 consent text.
- security-reviewer: DF-1, DF-4, IC-9 search additions.
- django-reviewer: each item.

## Done when
All items are committed, the PR checks are green, and `docs/reports/sprint-10.md` is written (with the IC-8 numbers, the steroid list's size and sources, and any PROVISIONAL choices). Brief §2 and §10 are updated, `/ecc:save-session` has run, and the final summary is posted (PR link, checks, totals, what needs the owner or the dermatologist).

## Waiting list → Sprint 11 (not this sprint)
- **DF-3:** an optional district on the profile and booking, never in the quiz.
- **DF-5:** a private insights page (district, age group, season, groups of 30+). It needs DF-3 and real users first.
- **DF-6:** the opt-in volunteer photo programme for FC-5. It needs the dermatologist's grading form; use the existing `private_storage` (as GlowPhoto does).
- **F1 + F2:** My Shelf with the clash check, then the avoid list.
- PR #10 LOW items:
  - search filters on the similarity annotation, so the GIN index isn't used;
  - the unused `IngredientAlias.norm` index;
  - a pasted list isn't checked against BSTI-named products.
