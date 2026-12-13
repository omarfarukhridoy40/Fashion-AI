# Sprint 13 report

**Status (13 Dec 2026):** done on `sprint-13/scan-and-suggestions`, PR #14 **merged into `main`** (`61b35c8`) after CI passed, on the owner's go-ahead. BIZ-1, SC-1, SC-2, SC-3 and
item 5, each with its review applied. Bangla strings are PROVISIONAL drafts. Gate: see the end.

## Commits

| Commit | Item |
|---|---|
| `f19c030` | docs: run file and token rules |
| `5fd328e` | BIZ-1 (N-21): suggested products under each step and goal; admin hide (migration `skin 0056`); clicks on staff metrics; invariant R3 |
| `8b558dc` | fix (BIZ-1 healthcare + Django reviews) |
| `a286633` | SC-1: one answer card for search and paste (web + API) |
| `07328bb` | fix (SC-1 healthcare review) |
| `a32b121` | SC-2: label scan, read in the browser |
| `c94043c` | fix (SC-2 security review) |
| `151c38f` | SC-3 (N-22): baby products and the avoid list |
| `80c29ce` | fix (SC-3 healthcare review) |
| `9e6841e` | item 5: stray msgid; T6 |

## What was built

| Item | Built | Tests |
|---|---|---|
| BIZ-1 | Pure rules in `skin/suggestions.py` (full list, key ingredient weight ≥ 0.4, no strong active outside the step, category, no Caution/medicine/Not suggested, Good fit, pregnancy, active with price and shop link); max 3, fit then price, commission never. Step products judged with the step left out of the routine; goal products against the whole routine. Honest empty state, commission line, "label on your pack" line, admin hide, `/go/` click-out, clicks per product and shop on staff metrics. | `test_biz1` (28, Hypothesis over the rules) |
| SC-1 | `skin/answer_card.py`: label, why, what to watch for, shelf overlap (consent only), up to 3 cheaper fits by BIZ-1 rules; anonymous: safety level + quiz link. | `test_sc1` (16) |
| SC-2 | `/skin/check/scan/`: Tesseract.js 5.1.1 (English) loaded only when a photo is chosen; unnamed photo input outside the form; server refuses multipart (400); "Edit text"; fewer than 5 known ingredients → a steadier-photo note, no answer; else the SC-1 card. `fetch_tesseract --strict` in the Render build (sha512-pinned npm tarballs); CSP adds only the pinned jsDelivr package paths while not self-hosted. | `test_sc2` (17), `e2e_scan` (360×800, EN + BN, axe) |
| SC-3 | Baby product by category (`under_3`) or name/label words (baby, babies, kid(s), infant(s), toddler(s), newborn(s), শিশু, শিশুর, শিশুদের, বেবি, বাচ্চা, বাচ্চার, বাচ্চাদের; never "children"). "Checking for: me / a baby" on product pages (`?for=`), paste and scan; the owner's avoid list always shows, on a baby check as "(your own list)", never changing the result. | `test_sc3` (14) |
| Item 5 | Planner VAT note: single quotes, so `makemessages` extracts it (guard test over every template). T6: `deadline=None` on the R-100 property test, reason in a comment. | `core.test_msgids` (2) |

## Reviews

| Item | Review | Result | Fixed |
|---|---|---|---|
| BIZ-1 | healthcare | NEEDS FIXES | H1 goals vs whole routine, M2 strong actives, M3 no "safe", L5 no command |
| BIZ-1 | django | fixes | lazy best-first evaluate, shop host allowlist (`SUGGEST_SHOP_HOSTS`), `.only()` in clicks |
| SC-1 | healthcare | NEEDS FIXES (HIGH) | banned/restricted findings and ask-a-doctor or avoid reasons never cut; no cheaper fits for medicine, banned, red flag, Not needed or Not for you; second strong active on the shelf named; same product once |
| SC-2 | security | no CRITICAL/HIGH | CDN scoped to package paths, multipart refused after the rate limit, `--strict` build, per-file cap, safe folder swap |
| SC-3 | healthcare | NEEDS FIXES (HIGH) | radios keep only the user's choice (a pre-ticked "me" skipped the next baby label); baby categories stay a children's check; "me" on a baby-looking product is said; API null = detect; more words |
| SC-3 | privacy | no CRITICAL/HIGH/MEDIUM | none needed |

## Safest readings (owner: confirm or change)

| # | Reading |
|---|---|
| 1 | A shop link is the product's buy link or a retailer `source_url` on `SUGGEST_SHOP_HOSTS` (default shajgoj.com, daraz.com.bd, arogga.com); brand sites don't count. |
| 2 | Pregnant users only see products an admin marked `pregnancy_safe`: empty until an admin marks some. |
| 3 | No suggestions on red-flag results; no "eye cream" suggestions; no cheaper fits for pasted or scanned lists (no price or category). |
| 4 | Scan minimum is 5 recognised ingredients; Tesseract is English only for now (Bangla labels are not read). |
| 5 | A baby category can't be switched to "me" (review M3); a name-detected baby product can. Five children's sunscreens (Aveeno Baby, Cetaphil Kids, Joona Baby, Lotus Kids, Nivea Kids) are now baby checks, so they get no personal verdict and are not suggested. |
| 6 | API: `for_baby` missing or null now means "decide from the label words"; `false` is an explicit "me" (before: null meant false). |
| 7 | Tests written first and run red: BIZ-1, SC-2, SC-3, the SC-3 review, item 5. The SC-1 and SC-1-review tests were written first but the fix was in before their first run. |
| 8 | Two existing tests changed, reason inline: `shelf.test_f2` (N-22 reverses "no avoid note on a baby paste"; SC-1 repeats the verdict's reasons) and `core.test_arc3` (the scan's CDN held self-hosted so it tests MediaPipe alone). |

## Open questions

**Owner:** readings 1–6 above; the first Render deploy proves `fetch_tesseract` (with `--strict` a failure stops the build,
as for MediaPipe); Bangla review of 47 new drafts (`docs/review/bangla-review.md`, CLINICAL and PRIVACY rows first).

**Dermatologist:** (a) "kids" products (3 to 12) get the EU under-3 rules and the label "a baby (under 3)": right, or a
label of their own? (b) Should the baby-powder talc note still show when "me" is chosen? (c) Should parents be able to
check any adult product "for a baby"? (today: on request with `?for=baby`, no button). (d) BIZ-1: retinyl esters are
keyed as retinol in the KB, so they can fill a retinol step (review L6). (e) Goal keys come from phase-3 texts, not
structured data (L7). (f) Clashes are judged per routine, not per AM/PM slot (L4: it can only hide products).

## Gate

| Check | Result |
|---|---|
| `flake8 .` | OK |
| `manage.py check` | no issues |
| `makemigrations --check` | no changes (new: `skin 0056`) |
| `manage.py test --parallel` | 1,972 tests OK (skipped=3), up from 1,885 |
| e2e (`--profile e2e`) | 28 tests OK (122 s), new `e2e_scan` |
| `compilemessages` | OK; every new msgid has a draft |
