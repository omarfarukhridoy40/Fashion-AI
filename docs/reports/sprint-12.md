# Sprint 12 report

**Status (13 Dec 2026):** done on `sprint-12/decisions-and-shelf`, PR open, **not merged**. IC-13, OD-2, OD-3, QA-3, SEC-1,
F1 + F2 with their reviews, the phone e2e and the batched reviews of the earlier items. **DF-3 was not built** (left for
Sprint 13). Final gate below.

## Commits so far

| Commit | Item |
|---|---|
| `3af8ee6` | docs: run file, brief §10 and §13, MASTER_PLAN waiting list |
| `2ae831e` | IC-13 (N-19c): retinal, adapalene, ketoconazole, permethrin, coal tar, plain Arbutin |
| `432a614` | OD-2 (N-19a): a medicine brand pasted alone |
| `6d0a5bd` | OD-3 (N-19b): BSTI-named mercury products read "Not suggested" |
| `3655969` | fix (QA-3, ledger B5): a blend with a CI number or a family word kept only that name |
| `a5e6e76` | fix (QA-3, ledger R-100): a renamed shop came back; an admin's website was overwritten |
| `45e429e` | QA-3: property tests for B5, B7, R-76, R-93, R-100; e2e class clean-up by TRUNCATE |
| `3e4a6d9` | OD-3 follow-up: each 2022 BSTI reason names only what its notice names (migration `skin 0053`) |
| `9dd3710` | fix (R-103): a pasted BSTI product named for mercury gets the pregnancy note and reason |
| `66831ca` | fix (T4): the test runner resets the language after every test |
| `b71a942` | fix (R-104, R-105): পারদ in Bangla; a pasted BSTI name shows mercury's "what to know" text |
| `8c99214` | SEC-1: the consent API stamps only the version the client showed; no group under 30 on staff pages |
| `b6021b9` | fix (T5): the hyphen-paste timing test times the paste, not the process's first request |
| `4b331c6` | F1: My Shelf, clash rules as data, the suggested order, sharing; web consent forms send their version |
| `b9fe928` | F2: "I reacted to this", my avoid list, the patch-test tracker |
| `bde0236` | fix (F1/F2 reviews): security, Django and healthcare findings on My Shelf (migration `skin 0055`) |
| `891996f` | e2e (F1 + F2): My Shelf on a phone in English and Bangla, with axe |

## IC-13 · The five new ingredients and arbutin (N-19c)

- **Test that failed first:** `skin.tests.test_ic13` `NewEntriesTest` and `DataTest` (10 failed or errored first: no
  entries, the aliases still on retinol and alpha-arbutin, `PROPOSED` not empty). `RetinoidBehaviourPinnedTest` (2 tests)
  was written on the old data, passed before the split and passes after it.
- **Design:** the new rows join their families through `family_key` (retinal and adapalene → retinol; arbutin →
  alpha_arbutin), each with its own flags as betaine salicylate has (pregnancy_avoid and reactive_irritant for the two
  retinoids; pregnancy_avoid for arbutin). No matcher change. Flag lists now name the member next to the family
  ("Adapalene, Retinol").
- **Migration `skin 0051`** (frozen JSON): creates the rows, moves the aliases retinal and retinaldehyde (from retinol)
  and arbutin (from alpha-arbutin), adds flags and both sides; reversible (checked forward, back, forward on the dev DB).
- **Catalogue (1,578 products, both CSVs):** 16 products change. 10 now read Arbutin (e.g. ANUA Niacinamide 10% + TXA 4%
  Serum, Cos De BAHA Arbutin Niacinamide Serum, Joona Baby Sun Fresh Sun Cream); 4 Ketoconazole (Select Plus Ketoconazole
  Shampoo, Select Plus 1.9% Ketoconazole Anti-Dandruff Shampoo, Hair Got Right Scalp-Clarifying Anti-Dandruff Shampoo,
  Select Plus Transparent Face & Body Soap Bar); 1 Retinal (Celimax The Vita-A Retinal Shot); 1 Coal Tar (Select Plus
  Natural Coal Tar Shampoo). No permethrin product has a readable list. **Distinct unknown names: 1,086 → 1,084.** One
  list stays unread: "active ingredient: 2% ketoconazole aqua" (no separator on the label).
- **Corpus:** IC4-152 to IC4-159 (8 new, 159 in all); no existing expectation changed.
- **Expectation changed with a reason:** `test_ic11` `test_proposed_keys_are_not_seeded` (the six keys are seeded now).
- **Arbutin rules and texts checked:** `logic.py` pregnancy floor (alpha_arbutin and the substring "arbutin": covers both);
  the routine suggests "Alpha Arbutin 2%" (the right entry); each both-sides text carries its own EU limit (alpha-arbutin
  2 % face / 0.5 % body; arbutin 7 % face). No other rule names arbutin.

## OD-2 · A medicine brand pasted alone (N-19a)

- **Test that failed first:** `skin.tests.test_od2` (ImportError: no `brand_alone`; the whole module failed first).
- **Rule:** `skin/ingredients/medicine.py` `brand_alone`: strengths, w/w, symbols and form words removed; what is left
  must be exactly one brand (at most 120 characters). Brands: `MedicineProduct` (MedEx generics and source, wins) and the
  `rx_only` brands (`BRAND_GENERICS` from the existing notes; Betnovate and Diprosone have none and get the general note).
  Pastes only (no product, no BSTI hit). Finding `brand_medicine`: "This looks like a medicine name. Accutane contains
  isotretinoin."; the generics' own findings follow (prescription and pregnancy notes); label "Caution: medicine".
- **Property tests:** `BrandAloneRuleTest` (a whole brand with any strength or form always matches; any list of two or more
  names with a brand never does).
- **Expectations changed with reasons:** corpus IC4-113 pastes "Accutane 20 mg" again; `test_od1`
  `test_a_pasted_brand_name_finds_no_medicine` keeps the list cases. Invariant S7 updated.

## OD-3 · BSTI-named mercury products (N-19b)

- **Test that failed first:** `skin.tests.test_od3` (3 failures and 4 errors: no `BannedProduct.substance`, no
  `BSTI_SUBSTANCE`, the labels read "Caution"). The full-name rule test passed before and after (pinned behaviour).
- **Count:** each notice's own text was read. BSTI 13 July 2022 (TBS News): all 17 products for mercury, two also for
  hydroquinone. BSTI 4 August 2026 (UNB): all 8 creams for mercury. **25 of 25 rows are linked to mercury** (migration
  `skin 0052`, checked forward, back, forward on the dev DB).
- **Code:** `BannedProduct.substance` (nullable, admin autocomplete, list column, filter); `safety.BSTI_SUBSTANCE`;
  `load_safety` sets it on new rows only (an admin's change is kept); the banned-product finding carries `not_suggested`
  when the linked substance is an active `not_suggested` row. No new text. Invariant S8 added.
- **Follow-up (13 Dec 2026), the 2022 reason per product:** the 2022 reason said "for mercury and hydroquinone above the
  legal limits" on all 17 rows. The TBS News report gives a mercury figure for all 17, but a hydroquinone figure (over the
  5 ppm limit) for two only: Aneeza Gold Whitening Cream (30.25 ppm) and Gold Whitening Cream (8.20 ppm). Its lead pairs both
  substances for all 17; the product figures are the more specific claim. The other fifteen now read "Named by BSTI on
  13 July 2022 for mercury above the legal limit." (Bangla draft in `docs/review/bangla-review.md`); the two keep the old
  text. Seed `safety._BSTI_2022`, `_BSTI_2022_HYDROQUINONE`, `BSTI_2022_HYDROQUINONE`; migration `skin 0053` rewrites only a
  reason still holding the old seed text (an admin's edit is kept), reversible. The dev DB went 17 → 15 + 2 → 17 → 15 + 2
  (forward, back, forward). Every row still links to mercury and reads "Not suggested".
  - **Tests that failed first:** `test_od3.ReasonTest` (3 failures: seed rows, loaded rows and the finding text in English
    and Bangla named hydroquinone for all 17) and `ReasonMigrationTest` (2 errors: no migration). `test_the_2026_notice_is_unchanged`
    passed before and after (pinned).
  - **Expectation changed with a reason:** `test_ic8_review.test_l12_bsti_2022_bangla_says_named` counted one Bangla
    reason for the 2022 rows; there are now two by design. Its point (each says "named", never "banned") is kept for both,
    and now checks "নাম প্রকাশ" rather than any word with "নাম".
  - **healthcare-reviewer (13 Dec 2026): safe to deploy, no high or medium.** Applied: the new Bangla says "আইনি সীমার"
    ("legal limit") like the English; the L12 check above. Not applied, noted: (a) a row an admin renamed or gave a brand is
    not matched by 0053 and keeps the two-substance text (overstatement only; after deploy, rows dated 2022-07-13 whose
    reason has "hydroquinone" should number exactly 2); (b) the 2022 row could name its limit ("1 ppm", as the 2026 row names
    BDS 1382), and the split rests on a news report's figures, not the BSTI notice itself; (c) already there: the 2026 Bangla
    says "warned" (সতর্ক করেছে) where the English says "Named"; (d) already there: the finding repeats itself ("BSTI named
    this product on 2022-07-13: Named by BSTI on 13 July 2022 …").
- **Fix R-103 (13 Dec 2026, owner: "fix it here"; found by the review above):** a pasted BSTI product named for mercury got
  "Not suggested" but no pregnancy note (everyone) and no pregnancy reason (signed-in, pregnant); pasting "Aqua, Mercury"
  gives both. The pregnancy checks read only ingredient hits and a product name adds none. Now the substance the notice
  names counts in both checks, like an ingredient hit, when that row is active and unsafe in pregnancy
  (`verdict._pregnancy_unsafe_terms`; the cached product row carries `substance` and `pregnancy_unsafe`, cache key
  `ingredient_kb_v2`; the paste and product profile caches renamed `ic_paste_v2` / `ic_profile_v2` so no profile cached
  before the fix is read). No new text. Invariant S9; bug ledger R-102 (the 2022 reasons) and R-103.
  - **Tests that failed first:** `test_od3.PregnancyTest`, 4 failures (signed out, signed in in English and Bangla, the
    product page API). Passed before and after (guards): a substance safe in pregnancy adds nothing; a named product whose
    list also prints mercury names it once. Added after the reviews: no link, an inactive row, a baby product (L13), a
    product named for hydroquinone (another substance unsafe in pregnancy), the Bangla note is translated.
  - **code-reviewer: approve** (no high). Applied: the flake8 blank lines, the dedup test, names taken from the database,
    the bundled test split. **healthcare-reviewer: safe to deploy** (no high; it only adds warnings). Applied: the profile
    cache keys (stale profiles would hide the note for up to an hour), the tests above, the stale H1 comment.
  - **Open for the owner and the reviewers (all already in the code before R-103):**
    - **M1** the Bangla pregnancy note and reason show the substance in English ("mercury"), for a pasted list too;
      `SafetySubstance.term_bn` (পারদ) is used only for matching. Showing it in Bangla needs no new message text.
    - **M2** a BSTI product with no linked substance (an admin removes the link, deletes the mercury row, `SET_NULL`, or adds
      a notice without one) gives a pregnant user no pregnancy guidance, and the "pregnant_unchecked" reason is hidden.
      Suggested: show that reason in this case; `on_delete=PROTECT` (a migration).
    - **M3** the product-name path never shows what mercury does (the substance's own reason, shown for "Aqua, Mercury");
      only the BSTI line. Showing the linked substance's reason beside it is a wording decision.
    - **L1** "It has mercury" for a product name is clinically acceptable (BSTI found 40-222 ppm); a more literal "BSTI
      found mercury in this product…" would be new text. "Ask your doctor before using it" next to mercury: for the
      dermatologist package.
    - **L6** a catalogue product whose name alone (without its brand) equals a BSTI name matches that row; worth a one-off
      check of the catalogue for another brand's "Gold Whitening Cream" or "Golden Pearl Cream".
  - **Gate:** flake8, `check`, `makemigrations --check` clean; full Django suite `--parallel` 1,734 tests OK (3 skipped).
    One earlier run (mid-review, files changing under the dev server) had two failures not caused by R-103:
    `test_ic_security.test_paste_of_hyphens_is_quick` (6.6 s against 3 s under load, as in QA-3) and **T4** (bug ledger,
    open): `test_s11_review.RinseOffTextTest` reads Bangla when an earlier test leaves "bn" active; reproduced serially
    after `test_df2 test_ic10 test_ic9 test_localize`, not after `test_od3`.
- **Owner follow-ups (13 Dec 2026), before SEC-1:**
  - **T4 fixed at the source:** the project's test runner (`core.test_runner`) deactivates the language after every test
    (the result class's `stopTest`, after tearDown and cleanups), serially and in each `--parallel` worker; `--debug-sql` and
    `--pdb` keep their own result classes. Tests first: `core.test_t4_language` (2 failed first: the next test read "bn").
    The order that failed (`test_df2 test_ic10 test_ic9 test_localize`, then `RinseOffTextTest`) passes.
  - **R-104 (M1):** in Bangla, a safety term with a Bangla name is shown by it (পারদ, never "mercury") in the findings and
    reasons; the reasons pass names as a list so each is shown in the reader's language. English unchanged. Tests first:
    `test_od3.BanglaNameTest` (failed first: "mercury" in the Bangla note, reasons and finding). `test_ic_review2`
    `test_mercury_on_a_retailer_list_is_not_softened` now expects the internal argument `["mercury"]` (was `"mercury"`;
    written reason in the test; the text is unchanged).
  - **R-105 (M3):** a pasted BSTI product name also shows the linked substance's "what to know" text (mercury's existing
    reason, `reason_bn` in Bangla) as its own finding `banned_product_substance` with that substance's source, next to the
    BSTI line; not when the link is gone or the row is inactive. No new text (the msgid is `%(reason)s`). Tests first:
    `test_od3.SubstanceNoteTest`. Knowledge base cache key `ingredient_kb_v3`; the paste and product profile cache keys now
    follow it, so a profile cached with an older row shape is never read.
  - **Reviews (13 Dec 2026):** code-reviewer approve (no high or medium); healthcare-reviewer safe to deploy (no high).
    Applied: only a banned, non-prescription substance's text becomes the note, so a medicine's or steroid's text never sits
    next to a named product (healthcare M1; tests with a hydroquinone and a clobetasol link); no note when the product's
    own list already names the substance (both reviews); no note for an empty reason; the note's source link equals the
    pasted list's; a catalogue product with no list; a two-name English reason pinned; the runner test checks
    `settings.TEST_RUNNER` and that the worker runner pickles; the note text is a plain string, not a msgid. Open:
    R-106 (ledger; the Bangla mercury sentence dates the EU ban from 2020, existed before) and the Bangla wording points
    (`bangla-review.md`); latent, not reachable with the seeded data: "buy from a trusted seller" for a named catalogue
    product with no list (healthcare L3); the note's source backs the legal status, not the health effects (L4, the
    owner's source); lower-case "mercury:" at the start of the pregnancy note (L5, existed before); ingredient names in
    the Bangla pregnancy reason stay in Latin script, as everywhere (L7, by design). Class-level `translation.activate`
    is reset after a class's first test (code review L4; nothing does it today).
  - **Noticed, not changed:** a pasted "Tretinoin" is read by the family rule (`match.FAMILIES`, "retin") as retinol and
    listed as "Retinol 0.025-0.1%"; its prescription and pregnancy findings still name tretinoin. For the owner and the
    dermatologist.
  - **M2 → Sprint 13** (MASTER_PLAN and run file waiting lists): a BSTI product with no linked substance.
  - **T5 (open, ledger):** the hyphen-paste timing test still goes past 3 s under a loaded parallel run.

## SEC-1 · The two OD-1 security LOWs

**1. The consent API stamps only the text version the client showed.** The client sends `consent_version`. A refusal is
400 `{"consent_version": [message], "current_consent_version": "…"}` and stores nothing (`api.views.consent_version_refusal`,
one check for both endpoints).
- `skin/analyze/`: required when a signed-in save will stamp (`save=true`), and must be `CONSENT_VERSION`; a version sent
  without a save must still be current; an anonymous `save=true` saves nothing and needs none (unchanged). A camera scan
  is never kept under an old version.
- `me/profile/consent/`: always required, must be `DASHBOARD_CONSENT_VERSION`. `me/profile/` names that version while
  consent is missing. Both request bodies document the field in the OpenAPI schema.
- The web forms are unchanged: their text and their version come from the same deploy (the run file's "the web forms
  already do this"; they check `consent=yes` and stamp the current version). A page left open across a consent change is
  the remaining gap; it records a version the page may not have shown only if the consent text changes while the page
  is open.
- Tests first: `api.tests.test_sec1` (13 failed first: no version needed, any version stamped, the profile did not name
  it, the schema had no field). Existing tests that save or give consent through the API now send the current version,
  each with a written reason: `api.tests.test_api` (4 signed-in saves; the anonymous save is unchanged), `test_df1`,
  `test_s11_s12` (2), `core.test_s10_review`. New Bangla text: the refusal message (`bangla-review.md`). No consent text
  changed, so no new consent version.

**2. No staff page, export or query helper shows a group of fewer than 30 people (N-7, N-18e).** One helper,
`skin.anonymise.group_counts`: one field at a time from a fixed list (`GROUP_FIELDS`), no group under `MIN_GROUP_SIZE`
(30), and a table shows nothing when 1 to 29 people would be left out of it, so a total minus the shown counts never gives
a small group. The "Anonymised skin results" admin page now
shows only these counts (month, skin type, main concern, red flag, questionnaire version): no list of rows, no filters or
search, and a single row cannot be opened, changed, deleted or added (403). `skin.tests.test_sec1.NoOtherReaderTest`
fails if any other module names the anonymised models, or if the admin page reads them other than through the helper.
Nothing stored changed. Design note: `docs/design/anonymised-rows.md` (what the rows hold, why 30, the rules, what is out
of scope: database access, live profiles, event counts, repeat rows).
- Tests first: `skin.tests.test_sec1` (failed first: no helper; the admin page listed every row and opened any one). The
  first helper only dropped groups under 30; the staff-page test then showed "Oily 30" beside "Red flag: False 33",
  which tells that 3 people are not oily, so the second rule and its tests were added before the commit (tightened after
  the security review, below).

**Security review (straight after the item, 13 Dec 2026):** no critical, high or medium; no change to what is stored is
asked for. No bypass of the version check (type confusion, null, whitespace, anonymous save, the idempotency cache, which
keeps only 2xx answers); no admin path left that shows a row; no exact small cell derivable across the five tables.
Applied before the commit: LOW-4, leaving out the smallest shown group as well could still pin a hidden group of one
("31 left out" means 30 + 1), so a table now shows nothing when 1 to 29 people would be left out (tests for 29 to 33 left
out); INFO-1, the static guard also catches the raw table names; LOW-3, counting before and after one deletion (for
example a purge whose "kept N" says 1) shows that person's single-field values to staff, recorded in the note as accepted
for staff, with rounding to add before DF-5 shows counts to anyone else; a row with no month is noted. Open: LOW-1, a web
consent form left open across a consent-text change stamps the new version; F1 changes the consent text, so F1 adds a
hidden `consent_version` to the web consent forms (run file, F1 + F2). LOW-2 (a null version without a save is refused)
is documented in the schema.

## QA-3 · Sprint 11 leftovers

- **Property tests, each beside its example tests:** B5 `test_ic_addendum.B5PropertyTest`; B7
  `test_ic8.B7DrugFactsTest.test_b7_any_drug_facts_text_reads_each_active_with_its_strength`; R-76
  `test_ic_review.R76PropertyTest`; R-93 `test_ic9.R93PropertyTest`; R-100 `core.test_s10_review.FashionReloadPropertyTest`.
- **Tests that failed first:** B5 (under the CI profile) and R-100 found two new bugs, each fixed through
  `/ecc:orch-fix-defect` with a failing example test first:
  - **B5b**: a blend with a CI number or a family word ("Mica (and) CI 77491", "Isononyl Isononanoate & Retinal") kept only
    that name (1,392 of 12,000 random known-name pairs). Failing test first:
    `test_b5_a_blend_with_a_colour_or_a_family_active_keeps_every_name`. Catalogue: 5 product rows read more names (colour
    blends in two sunscreens, a hair oil, the coal tar shampoo); no flag changes; distinct unknown names 1,084 unchanged.
  - **R-100b**: renaming all 28 shops then reloading made 54 shops, and every reload overwrote an admin's website. Failing
    tests first: `test_a_renamed_shop_is_not_added_again` (30 != 28), `test_an_admin_website_is_kept`.
  - B7, R-76 and R-93 passed at once; each failed with its old bug put back (checked once, not kept).
- **Flaky timing test, changed with a reason:** `test_ic_security` `test_paste_of_hyphens_is_quick` builds the knowledge
  base before its timer (the cold build, 0.8 s, not the paste, went past 3 s under `--parallel`).
- **e2e test that failed first:** `e2e.test_seed_snapshot` `test_the_class_clean_up_empties_every_table_without_a_flush`
  (no `empty_tables`) and `test_the_e2e_classes_end_with_the_truncate`.
- **e2e times** (`docker compose --profile e2e run --rm e2e`, fresh database, 26 tests, back to back on the same machine):

| | Wall | Running tests |
|---|---|---|
| Sprint 10 | 487 s | 459.6 s |
| Sprint 11 final gate | 231 s | 181 s |
| Sprint 12 before QA-3 | 489 s | 425.8 s |
| **Sprint 12 after QA-3** | **140 s** | **110.9 s** |

  140 s is 29 % of Sprint 10's 487 s.

## F1 · My Shelf (owner choices D1 to D4, 13 Dec 2026)

Signed-in only, web pages only (D4; the shelf API waits for Sprint 13, the API delete already covers it).

**What it does.** A user adds products they own: from the catalogue (search on the shelf page, or "Add to My Shelf" on a
product page) or a pasted list with a typed name (up to 120 and 5000 characters, at most 40 products). Each has a step
(cleanser … sunscreen, other), when it is used (morning, night, both, not in use) and an optional opened-on date (not in the
future; stored only, no reminders). The page shows:
- **Clash check.** Rules are data (`skin.ClashRule`, admin-editable, seeded by migration `skin 0054` and
  `load_initial_data`, cached through `db_access.get_clash_rules`, PROVISIONAL until the dermatologist signs them). Four
  rules: a retinoid and an exfoliating acid on the same evening; benzoyl peroxide and a retinoid in the same routine
  (Martin et al. 1998: benzoyl peroxide with light breaks down tretinoin, adapalene stays stable); two exfoliating acids in
  one routine; three strong actives in one routine (AAD: "Using too many products may irritate the skin"). A product's
  groups come from the checker's own profile (`verdict.active_groups`); a product never clashes with itself; a product
  "not in use" is left out. Each note names its products, its slot, its source and "Provisional: our dermatologist has not
  checked this rule yet."
- **If you want fewer actives** (N-15, never "stop"): the product(s) named in the most notes, only when that is two or more.
- **Suggested order**, thinnest to thickest, sunscreen last in the morning and never at night (Cleveland Clinic, "The
  Correct Order for Skin Care Products", 5 Sep 2025).
- **Points from your skin profile:** the personal verdict's pregnancy and reactive/sensitive reasons per product; without a
  saved skin profile, a link to the quiz.
- The pure rules (`shelf/rules.py`) import neither Django nor models (`PureTest`).

**Consent (D1).** Its own box on the shelf page, its own version (`SHELF_CONSENT_VERSION` 2026-12-6s), asked before the first
save; nothing is stored, shared or used in the checker until the user agrees to the current version. The questionnaire and
dashboard texts are unchanged (no new versions there).

**Share my routine (D3).** Off by default. "Turn on sharing" makes a `secrets.token_urlsafe(18)` link; only its SHA-256 is
stored, so the link is shown once; a new link or "Turn off sharing" revokes the old one (404). The public page shows product
names, the order and the clash notes only (never profile data, dates, reactions, the avoid list or the owner), with
`<meta name="robots" content="noindex, nofollow">`, `X-Robots-Tag: noindex, nofollow`, `Cache-Control: private, no-store`
and `Referrer-Policy: no-referrer`; 120 views and 60 cards an hour per visitor (429). The PNG card uses the GR-1 renderer
(`growth.cards.render`; English when Bangla shaping is not available).

**Delete.** "Delete My Shelf" on the page, "Delete my data" (works without a skin profile) and the API delete
(`shelf_deleted`) remove every shelf row; account deletion cascades. No anonymised copy: no signal, and
`NoAnonymisedCopyTest` fails if `skin/anonymise.py` or the copy-on-delete signals name the shelf.

**SEC-1 LOW-1 closed.** The questionnaire box, the goals re-post on the result page and the dashboard box send the version of
the text they show (a hidden `consent_version`, from a context processor; the confirm page re-posts it). The server stores
nothing for a missing or old version and shows "The consent text has changed since this page was opened…"; the API's
form data now carries the version it already checks. Tests that post the dashboard box directly send the version, with a
written reason (`skin.tests.test_s11_s12`, 4 posts); `with_consent` adds it; two API delete tests expect `shelf_deleted`.

**Tests.** `skin.tests.test_f1_clash_rules` (9), `shelf.tests.test_f1_rules` (14), `shelf.tests.test_f1_shelf` (27),
`shelf.tests.test_f1_privacy` (6), `skin.tests.test_f1_low1` (7). Written first and red first: the rules, the shelf pages,
privacy and LOW-1. Not red first (written just after the code, said plainly): the ClashRule seed, migration and
`active_groups` tests, apart from the niacinamide case that caught a wrong "strong active" test. Two first-draft test
expectations were wrong and fixed with a reason in the test (the "fewer actives" count; the consent wording).

**For the reviews.** The GoodRx source of the retinoid + acid rule could not be opened again (403): flagged for the healthcare
review and the dermatologist package. "Strong active" is the checker's own list, so it includes tranexamic acid and
alpha-arbutin. The Bangla texts are drafts (`bangla-review.md`, consent first).

## F2 · Reactions, my avoid list, the patch-test tracker (owner choice D2)

- **"I reacted to this"** on each shelf product (undo too). With two or more reacted products, the page lists the recognised
  ingredients that more than one of them contain (water left out; products not marked never count), as facts, with "This
  may or may not be the cause; a dermatologist can patch-test to find out." With one, it says so and lists nothing.
- **My avoid list** (`shelf.MyAvoidListEntry`, apart from the engine's `skin.AvoidIngredient`): add from a shared ingredient or
  from an ingredient's page in the checker (known keys only, at most 50, once each); remove on the shelf page. It shows
  without any products on the shelf.
- **The checker (D2).** `service.check(..., my_avoid=keys)`: a hit on a key or its family is "On your avoid list: X". With a
  personal verdict it is a "Use with care" reason and a "Good fit" or "Not needed" verdict becomes "Use with care"; without
  one (no skin profile, or a face-only product) it is a note of its own (`my_avoid`), on the web product and paste pages and
  in both API check answers. Only for the signed-in owner with the current My Shelf consent; never for a baby paste.
- **Patch-test tracker** (`shelf.PatchTest`, one per product): "Patch test: Day N of 7", then "7 days have passed. How did
  it go?" with No reaction / I reacted (marks the product reacted) / Clear. How-to text from the AAD's "How to test skin care
  products" (7 to 10 days, underside of the arm or bend of the elbow, twice a day; last updated 10 Aug 2021). No reminders.
- **Privacy.** Migration `shelf 0002`. All of it is deleted with the shelf (every delete path, CASCADE on account deletion)
  and never shown on the shared page (`F2PrivacyTest`).
- **Tests** written first and red first: `shelf.tests.test_f2` (22; failed first on the import: no models). One fix after the
  first run: the avoid list was shown only when the shelf had products.

## F1 + F2 reviews (13 Dec 2026)

Security (no critical/high/medium), Django (no critical/high) and healthcare ("needs fixes": one HIGH) reviews, applied with
tests first in `shelf.tests.test_review_f1f2` (20 tests; 15 failed first, 5 pin gaps the reviews named and passed at once:
429 with Retry-After, an escaped hostile name, an off-site `next`, the pure same-routine rule).

Applied:
- **H1 (healthcare): safety on the shelf.** A banned or medicine-level product shows its safety label (and a link to its check
  for a catalogue product); no patch test is offered for it, on the page or by a crafted post.
- **M1**: the retinoid + acid rule checks morning and night, as the checker does (migration 0055). **M5, M6**: rule texts say
  only what the AAD says; "many dermatologists suggest" is gone (GoodRx still not re-opened: in the dermatologist package).
- **M7**: soap is a cleanser; "other" is listed as "not placed", never guessed into the order. **M8**: a retinoid is left out of
  the morning order with a note. **M9**: the fewer-actives line asks to check with the prescribing doctor. **L6**: it counts
  rules, not slots. **M10**: products we could not check are named; "No clashes found among the products we could check."
  (owner and shared page). **M11**: a shelf product with an avoided ingredient is marked.
- **L2**: "No reaction" only from day 7; how-to shown before a test starts; "the AAD advises not using the product again"
  (no command). **L4**: the card says "Provisional notes, not medical advice". **L5**: the consent text names typed names,
  pasted lists, step, time of use and the avoid list's use in the checker: `SHELF_CONSENT_VERSION` 2026-12-13s.
- **Security L3 / Django M2, L7**: a share link works only under the current consent and for an active account.
  **L1**: control characters stripped from names and lists (a NUL was a 500). **L2**: the shelf row is locked while a limit is
  checked. **I1**: "I reacted" on a patch test needs a patch test. **Django M1**: the shared page and card cache their analysis
  for a minute per shelf, language and item state.
- **Bangla**: সংঘাত (alarming) became "একসাথে ব্যবহারের সতর্কতা"; অস্থায়ী became "প্রাথমিক (খসড়া)"; স্থির became স্থিতিশীল;
  "হাতের নিচের দিকে" (could read as the hand) became "বাহুর ভেতরের দিকে (কবজি ও কনুইয়ের মাঝে)".
- Test changes with written reasons: four F1/F2 expectations (rule title and slot, "No reaction" timing, "other" placement)
  and the clash-rule migration test (0054 then 0055 equals the seed).

Open, for the owner or the dermatologist (package section 9): M2 (benzoyl peroxide rule for adapalene and retinol), M3 (trace
amounts), M4 (group membership), L3 (allergen ranking), GoodRx source; Django M3 (a catalogue product deleted later leaves
the item unchecked; it is now named as "could not check"), L4 (the product choice lost when consent comes first), L5 (avoid
list on a children's catalogue product), long pasted lists past the 1500-character paste cache on the owner's page.

## e2e on a phone (F1 + F2, 13 Dec 2026)

`e2e/e2e_shelf.py` `ShelfPhoneFlowTest`: one flow, run in English and in Bangla on a 360×800 touch phone. The flow:
1. Consent box.
2. Empty shelf.
3. A pasted retinol serum (night) and a catalogue glycolic toner found by the shelf search: a clash note, the PROVISIONAL
   line, the night order and the patch-test how-to.
4. A patch test started.
5. Both products marked as reacted (the reactions list).
6. Sharing on; the visitor's page signed out, and its PNG card.
7. "Delete everything on My Shelf": the consent box is back and the shared link answers 404.

Checks:
- axe-core (WCAG 2.1 A and AA) on 8 states per language: no serious or critical violation.
- Touch targets of 44 px on the empty and two-item pages.
- No JavaScript errors or failed requests.

It passed on its first run; nothing needed fixing. The full e2e suite, 27 tests, passed in 88 s (fresh database).

## Batched reviews of the earlier items (13 Dec 2026)

**healthcare-reviewer, IC-13 and OD-2: needs fixes (one HIGH, no blocker).** The retinoid safety behaviour is intact, every
brand-to-generic mapping is right (Melacare from its Bangladeshi MedEx entry, not the Indian one with mometasone), and the EU
arbutin limits are right. Fixed, tests first in `skin.tests.test_od2` (3 failed first):
- H1 (R-107): "Betnovate" or "Diprosone" pasted alone gave no steroid text. A steroid brand of the rx_only list with no
  sourced generic now reads as "steroid", so the existing steroid finding follows. No new text. Expectation changed with a
  reason: `test_a_brand_with_no_sourced_mapping_gets_the_general_note_only` now also expects `restricted_rx`.
- L3 (R-108): an isotretinoin medicine entry had no pregnancy note on its page.
For the dermatologist (package section 10): M1 arbutin pregnancy flag without a source, M2 the isotretinoin wording, M3
adapalene and breastfeeding, M4 coal tar in EU Annex II, L1 adapalene "over the counter", L2 permethrin soaps, L4 retinal.
The reviewer's Bangla point (two spellings in the retinal text) is not taken: রেটিনোয়িক is "retinoic" (acid) and
রেটিনয়েড is "retinoid", two different words, each used correctly.

**django-reviewer, QA-3 fixes, IC-13, OD-2, OD-3 and follow-ups, T4, SEC-1: no critical or high.** Clean: B5, T4, OD-3 and
its migrations and cache keys, SEC-1's consent check. Fixed, tests first in `core.test_s10_review.MergeShopsEvidenceTest`
(2 failed first):
- M1 (R-109): `merge_shops` took over a shop by a guessed key. A shop whose name left the CSV is now taken over only with
  evidence (its FA-9 seed key, or a source URL they share), and one shop is never merged twice in a run.
Accepted, noted (LOW):
- L2: `group_counts` with 30 to 58 left out shows the combined size of two or more hidden groups; no single person can be
  pinned. The counts page then says "No group has 30 or more people yet", which can be untrue. Before DF-5.
- L3: migration 0051 sets `family_key` on a row that already existed, and its reverse deletes the six keys even if they
  existed before it. Only reachable if an admin made those keys before the migration ran; it has run on the dev database.
- L4: OD-2 marks a one-item paste as a medicine brand even if a brand key equals an ingredient name (no such key today);
  generics merge across rows with the same brand key (none today); a brand with a number in its name never matches.

## Final gate (13 Dec 2026, after `08e38ed`)

flake8 clean; `manage.py check` no issues; `makemigrations --check` no changes; **1,885 tests OK (skipped=3) in 349 s**
(`--parallel`); e2e 27 tests OK in 88 s (fresh database). New migrations this sprint: skin 0051 to 0055, shelf 0001 and 0002.
No known CRITICAL or HIGH bug open.

## For the owner

- My Shelf: should your own avoid list also mark a children's product from the catalogue (Django review L5)? Today it does;
  a "for a baby" paste is never marked.
- The open LOWs listed above (Django L4 consent-first loses the product choice, long pastes past the paste cache,
  `group_counts` 30 to 58 band before DF-5, migration 0051 on pre-existing keys, OD-2 edge cases).
- Bangla: the new drafts are in `docs/review/bangla-review.md`, consent texts first (My Shelf consent `2026-12-13s`).
- Waiting list for Sprint 13 (MASTER_PLAN): DF-3, the shelf API, a BSTI-named product with no linked substance, DF-5, DF-6.

## For the dermatologist

`docs/review/dermatologist-package.md` sections 8 (IC-13), 9 (My Shelf clash rules, order, patch test: M2 benzoyl peroxide
with adapalene and retinol, M3 trace amounts, M4 strong-active list, L3 allergen ranking, the GoodRx source) and 10 (the
healthcare review of IC-13 and OD-2).
