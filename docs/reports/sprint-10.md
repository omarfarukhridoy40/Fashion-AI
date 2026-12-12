# Sprint 10 report: data, steroid check, sunscreen coach, progress

**Branch:** `sprint-10/data-and-checker`. **Run file:** `docs/plans/run-sprint-10.md`, plus `docs/plans/run-sprint-10-addendum.md`
(owner decisions N-15 "awareness, not alarm" and N-16 "both sides, for everyone", 12 December 2026). Started with IC-8c;
later items append their sections.

## Summary (end of sprint, 12 December 2026)

Step 0: PR #10's e2e check (the offline-page test) failed 2 of 3 CI runs and never locally: a timing race. The test now waits for the service worker to finish activating (`caef6d2`); all 5 checks green; PR #10 merged with the owner's approval; CI on `main` green.

All Sprint 10 items are done on this branch, PR #11 (not merged). Owner decisions applied: D1 (checker covers every personal-care product), D2 (default: IC-9 and IC-10 both in this sprint), N-9, N-15 and N-16 (addendum), N-17 (speed rules: targeted tests per item; the full gate, all reviews and the full e2e suite once at the end, in CI).

| Item | Commit(s) | What |
|---|---|---|
| docs | `9f24827` | Run file, fashion data, brief §10/§13, Sprint 11 waiting list |
| IC-8 | `b2189f6` | 1,005 products; categories as data (`ProductCategory`); children's rules; B6, B7, W1 |
| IC-8c | `d05892a` | Awareness, not alarm (N-15, N-16): labels, texts, calm look |
| IC-8/IC-8c review | `fa0d10a` | Healthcare H1–H4, M5–M10, L11–L13; red-flag banner; django D1–D6 |
| IC-8b | `40255d8` | `ic_check` / `ic_search` counts saved and shown; `no-store` for any signed-in checker request |
| IC-9 | `2f0e9fb`, `b75606a`, `ff27b86` | Steroid check: 379 MedEx-verified medicine entries, exact brand match, generic-only paste scan, 4-question rash check → doctor; seed key fix; healthcare follow-up |
| IC-10 | `9178459`, `ff27b86` | Sunscreen coach: about 1.8 g face + neck (2 mg/cm² × SCCS 565 + 320 cm², confirmed), cost per day, list page, tips |
| DF-1 | `ea2639a`, `c565ebf` | Camera scan numbers kept (never a photo) under consent `2026-12-5`; anonymised/deleted like results; consent gate hardened |
| DF-2 | `f1fbbdb` | "My skin progress" page, server-rendered SVG |
| DF-4 | `ca27293`, `c565ebf` | Unticked marketing opt-in; signed opt-out link; staff CSV behind `user.export_marketing` |
| FA-13 | `b3cb1be`, `c565ebf` | 64 prices, 26 shops merged into 28; ranges in Needs Planner and Suit Studio; non-destructive reload |
| Fix pass | `b2ae363`, `b75606a` | `core.test_i18n` language leak fixed at its source; medicine seed key (MedEx brand-page URL, 379/379) |
| Reviews | `ff27b86`, `c565ebf` | Healthcare (IC-9, IC-10, DF-1, DF-2), security, django follow-ups |

**IC-8 numbers (import of record):** 1,005 products, 0 rejected; 409 with a list / 596 without; 126 flagged; 54 whitening no-list warnings; 25 banned findings; 3 restricted; 2 baby paraben notes; 880 distinct unknown names. All as expected.

**Steroid list:** 379 topical steroid and steroid-combination entries from 32 MedEx generic pages (accessed 12 Dec 2026); every row checked against the raw pages (no wrong brand, generic, strength, form or company; 7 wording/case differences corrected); each row keyed by its own MedEx brand page. Data: `docs/data/steroid-medicines-2026-12-12.csv`, check report `docs/data/steroid-medicines-check-2026-12-12.md`.

**Process notes (honest record):** IC-9's tests were written after most of its code, not before; the healthcare follow-up's text tests partly passed on first run because the texts went in first. All other items wrote failing tests first.

### Needs the owner
- Delete the `docs/data/incoming/` line in `.git/info/exclude`.
- Trend Picks still leaves out items whose personal verdict is not_for_you / not_needed (a recommendation list; they stay checkable). Confirm under N-15.
- Relabelling a mercury/banned finding's personal verdict (now "Use with care") is the owner's call (healthcare H1).
- Rule d for non-steroid medicine brand names (Retin-A, Accutane, Melacare, Tri-Luma…) still matched in pasted lists: apply the generic-only rule to them too?
- The dashboard re-consent box (`2026-12-3d`) still says "can't be traced back"; the DF-1 box was softened.
- The red-flag check API now needs four answers (a client sending three gets 400).
- FA-13: items without a checked price still show the old research range beside "price not checked yet"; item mapping is PROVISIONAL.
- Optional: `DJANGO_SECRET_KEY_FALLBACKS` in `render.yaml`; Redis for shared rate limits in production.

### Needs the dermatologist (`docs/review/dermatologist-package.md`)
- The steroid texts (first item), the rash check's all-no line, long-use effects, the pregnancy note, stopping.
- Sunscreen: the two-finger line, midday line, tinted-sunscreen line (melasma is not named by the AAD page).
- Every caution text (section "Caution texts for review"), the children's rules wording, all Bangla drafts (`docs/review/bangla-review.md`).
- Salicylic acid under-3 reference stays PROVISIONAL; triclosan not seeded.

## IC-8c: what changed besides the words

- **Labels from the unchanged keys** (`skin/ingredients/service.py`: `safety_label`, `verdict_label`): the safety card now opens
  with one short label (`safety.level_label` in the API); `not_for_you` shows "Ask a doctor first" (pregnancy, prescription
  medicine, red flag) or "Use with care".
- **Look** (`static/css/checker.css`, `fashion.css`): no red. Amber for caution, grey for information; "Nothing flagged" grey, not green.
- **Search** (`checker_search.html`): the BSTI notice card is a plain amber-edged note (who, when, why, source), not a "banned"
  card; product results never had badges and still have none.
- **Nothing blocked or hidden (rule 1), checked:** every active, non-demo product is searchable and has its page whatever its
  findings (`visible_products()` filters only `is_active` and `is_demo`). There is no "save product" or "add to routine" feature
  for checker products today, so nothing can refuse one. Trend Picks (a personal recommendation list) still leaves out items whose
  verdict is `not_for_you` or `not_needed`, as before; the same items stay checkable on the trend check page and the product pages.
  Left as it is: a pick list is a recommendation, not a refusal (for the owner to confirm).
- **Database texts:** migration `0039_ic8c_awareness_texts` (frozen old and new texts, changes a row only if it still holds the
  old seed text, reversible) plus the seeds `load_initial_data` uses. The ingredient flag label "Never suggested in pregnancy or
  breastfeeding" became "Not suggested in pregnancy or breastfeeding" (Django state only).
- **Removed:** an unused copy of the verdict labels in `skin/trend_views.py` (it still said "Not for you").
- **Tests:** `skin.tests.test_ic8c` scans the checker's English msgids, the seed reasons, the database rows, the checker templates
  and rendered product, search and API output for "don't use", "do not use", "never", "danger(ous)", "toxic", "harmful",
  "banned list", "must not", "hold off", "warning" and "!"; allowlist empty. Old-wording assertions updated with the reason
  "owner decision N-15 (12 Dec 2026)".

## Changed user-facing texts

Every text IC-8c changed, then (rows 26-48) the IC-8 / IC-8c review follow-up (healthcare-reviewer H1-H4, M5-M10, L11-L13, the red-flag banner under N-15; django-reviewer D2, D3), then (rows 49-69) IC-9, the steroid check, … then (rows 103-117) the IC-9 / IC-10 healthcare review follow-up (rows marked "(new)" are new texts). English shown; the Bangla drafts changed with each (PROVISIONAL, `docs/review/bangla-review.md`).

| # | Where | Old | New |
|---|---|---|---|
| 1 | Personal verdict label (checker, Trend check, API `verdict_label`) | Not for you | Ask a doctor first (reason pregnancy, medicine_only or red_flag) / Use with care (any other reason) |
| 2 | Safety card label (new, API `safety.level_label`) | (none; red or orange border) | Caution / Caution: medicine / Good to know / Nothing flagged |
| 3 | Safety headline, nothing found (`verdict.py` LEVEL_TEXT none) | No banned or restricted ingredients found. | We found nothing on the safety lists we check. |
| 4 | Safety headline, partly read (LEVEL_TEXT partial) | No banned or restricted ingredients found in the names we recognised. We could not read %(count)s. | We found nothing on the safety lists in the names we recognised. We could not read %(count)s. |
| 5 | Safety note and personal reason, whitening cream with no list (NO_LIST_WHITENING; `no_list_whitening`) | This looks like a whitening or beauty cream with no ingredient list. BSTI has found mercury in creams like this, and mercury is usually not printed on the label. Don't use a cream whose ingredients you can't see. / (personal) A whitening cream with no ingredient list can hide mercury or steroids. Don't use one whose ingredients you can't see. | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury in some creams sold without a list, and mercury isn't printed on labels. If you use it, buy from a trusted seller and look for the list on the pack. (both places) |
| 6 | Safety note `banned_substance` | It contains %(name)s, banned in cosmetics in %(where)s since %(since)s. %(reason)s | It contains %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. %(reason)s |
| 7 | Safety note `banned_substance`, retailer list | The list on %(source)s (checked %(checked)s) includes %(name)s, banned in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. %(reason)s | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. %(reason)s |
| 8 | Safety note `banned_substance`, no jurisdiction | It contains %(name)s, which is on a list of substances banned in cosmetics. %(reason)s | It contains %(name)s, which is on a regulator's list of substances not allowed in cosmetics. %(reason)s |
| 9 | Safety note `restricted_rx` | It contains %(name)s, a medicine in Bangladesh. %(reason)s | It contains %(name)s. %(reason)s (the reason now carries "a prescription medicine in Bangladesh", row 20) |
| 10 | Safety note `gtk_pregnancy` | %(names)s: this app never suggests it during pregnancy or breastfeeding. Matters if you are pregnant. | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. Matters if you are pregnant. |
| 11 | Personal reason `banned`, EU only, retailer list | We'd choose another product: its list includes something banned in the EU (see the safety check above). If your pack's label lists it too, don't use it. | Its list includes something not allowed in EU cosmetics (see the safety notes). If your pack lists it too, you may prefer another product. |
| 12 | Personal reason `banned`, EU only | We'd choose another product: it contains something banned in the EU (see the safety check above). | It contains something not allowed in EU cosmetics (see the safety notes). You may prefer another product. |
| 13 | Personal reason `banned`, other list | It is on a banned list (see the safety check above). Don't use it. | It includes something on a regulator's list (see the safety notes). |
| 14 | Personal reason `medicine_only` | It contains a medicine. Use it only with a doctor's advice. | It contains a prescription medicine. If a doctor prescribed it, use it the way they advised; if not, ask a doctor first. |
| 15 | Personal reason `red_flag` | Your result needs a dermatologist first. Hold off new products until one has seen your skin. | Your answers suggest seeing a dermatologist. It's worth asking them before you add new products. |
| 16 | Personal reason `pregnancy` | It has %(names)s, which this app never suggests during pregnancy or breastfeeding. Ask your doctor before using it. | It has %(names)s, which this app doesn't suggest during pregnancy or breastfeeding. Ask your doctor before using it. |
| 17 | Personal reason `double_strong` | Your routine already has %(names)s. Don't double up; use one or the other. | Your routine already has %(names)s. Using one or the other is usually enough. |
| 18 | Search page, BSTI notice card | red-edged card (class `ic-safety--banned`) | the same words, amber-edged note (`ic-notice`) |
| 19 | Substance reason, mercury and its compounds (DB, `safety.py`) | Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics. | Mercury can damage the kidneys and nerves. |
| 20 | Substance reason, prescription medicines (DB) | A prescription medicine in Bangladesh: use it only on a doctor's advice. | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. |
| 21 | Substance reason, steroid creams (DB) | A steroid medicine: on the skin without a doctor it can thin the skin and cause acne and marks. | A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin and cause acne and marks. |
| 22 | Children's rule, parabens (DB, `categories.py`) | in the EU, leave-on products for children under three that contain it must say 'Do not use on the nappy area', and nappy-area leave-on products may not contain it. | in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on products for children under three that contain it have to say on the label that they are not for the nappy area. |
| 23 | Children's rule, salicylic acid (DB) | in the EU, it must not be used in products for children under three, except shampoos. | in the EU it isn't allowed in products for children under three, except shampoos. |
| 24 | Children's rule, IPBC (DB) | in the EU, it must not be used in products for children under three, except bath products, shower gels and shampoo. | in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo. |
| 25 | Ingredient page flag label `pregnancy_avoid` | Never suggested in pregnancy or breastfeeding | Not suggested in pregnancy or breastfeeding |
| 26 | Safety note and personal reason, whitening cream with no list (NO_LIST_WHITENING; `no_list_whitening`) — review H3 | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury in some creams sold without a list, and mercury isn't printed on labels. If you use it, buy from a trusted seller and look for the list on the pack. | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury and hydroquinone above the legal limits in some whitening creams sold here, and these are rarely printed on labels. Mercury can damage the kidneys and nerves. If you use it, buy from a trusted seller and look for the list on the pack. |
| 27 | Safety note `banned_substance`, mercury's "where" (`verdict.jurisdiction`) — review L11 | …not allowed in cosmetics in the EU and under the Minamata Convention since 2020. | …not allowed in cosmetics in the EU, and above 1 ppm under the Minamata Convention since 2020. |
| 28 | Safety note `banned_substance` when the source is the 2009 regulation itself (hexachlorophene, two phthalates, methyldibromo glutaronitrile, lead acetate) — review L11 | It contains %(name)s, which is not allowed in cosmetics in the EU since 2009. %(reason)s | It contains %(name)s, which is not allowed in cosmetics in %(where)s. %(reason)s (no year: these bans are older than the 2009 regulation) |
| 29 | Same, a retailer's list — review L11 | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in the EU since 2009. Check the label… | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s. Check the label on your pack: newer packs may differ. %(reason)s |
| 30 | Safety note `gtk_pregnancy` — review M9 | …Matters if you are pregnant. | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. This matters if you are pregnant or breastfeeding. (Not shown on a product for children under 3, review L13.) |
| 31 | Personal reason `banned`, regulator list, substance known (label "Use with care", unchanged) — review H1 | It includes something on a regulator's list (see the safety notes). | It contains %(name)s (see the safety notes). You may prefer another product. (A BSTI-named product with no substance keeps the old text.) |
| 32 | Substance reason, mercury and its compounds (DB, `safety.py`, migration 0040) — review H2 | Mercury can damage the kidneys and nerves. | Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin discolouration and scarring, and harm an unborn baby. |
| 33 | Substance reason, steroid creams (DB) — review H4 | A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin and cause acne and marks. | A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne and marks. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly after long use can cause a flare. |
| 34 | Substance reason, hydroquinone (DB) — review M10 | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. Used for months, at high strength or mixed into other creams, it can irritate the skin and, rarely, cause a blue-black darkening (ochronosis) that is hard to treat. Not suggested in pregnancy. |
| 35 | BSTI notice of 13 July 2022, Bangla only (DB `reason_bn`) — review L12 | …নিষিদ্ধ করেছে ("banned") | …এর নাম প্রকাশ করেছে ("named"), like the English "Named by BSTI…" |
| 36 | Children's rule, parabens: source date shown (DB) — review M5, M6 | 18 Sep 2014; four names | 16 Apr 2015 (when it applies, Reg 1004/2014 Art 2); also potassium propylparaben and potassium butylparaben |
| 37 | Children's rule, salicylic acid (DB) — review M5 | in the EU it isn't allowed in products for children under three, except shampoos. Source "EU Regulation 2019/1966 (Annex III entry 98; Annex V entry 3)", 27 Nov 2019 | in the EU it isn't allowed in products for children under three (its salts, used as preservatives, are allowed in shampoos). Source "EU Regulation 1223/2009, Annex V entry 3 and Annex III entry 98 (as amended by 2019/1966)", 1 May 2020 |
| 38 | Children's rule, IPBC (DB) — review M5, M8 | in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo. (30 Nov 2009) | in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo, and not in body lotions or body creams. (11 Jul 2013) |
| 39 | Children's rules, label on a leave-on children's product (salicylic acid, IPBC) — review M8 | Good to know | Caution (amber). Parabens stay "Good to know"; a baby shampoo/wash/bath/soap gets no paraben note (M7) |
| 40 | Leave-on rules (MI, MCI/MI) on a baby shampoo, wash, bath or soap — review M7 | Caution ("not allowed in leave-on products") | no note (rinse-off) |
| 41 | Source names, MI and MCI/MI (`safety.py` LEAVE_ON_BANNED) | EU Regulation 2016/1198 (Annex V); EU Regulation 1003/2014 (Annex V) | EU Regulation 2016/1198 (Annex V entry 57); EU Regulation 1003/2014 (Annex V entry 39) |
| 42 | "Checked against the EU rules for children under 3." — review D2 | shown on every children's product with a list | shown only when there are active children's rules |
| 43 | Red-flag banner, infection (`logic.py` RED_FLAG_ADVICE) — N-15 | Please see a doctor promptly, and don't apply products on open, bleeding or oozing skin. | It's worth seeing a doctor soon. Products put on open, bleeding or oozing skin can sting and slow healing. |
| 44 | Red-flag banner, prescription — N-15 | …If you bought a steroid cream yourself, don't stop or change it suddenly; a doctor can tell you how to come off it safely. | If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, stopping it suddenly can cause a flare; a doctor can tell you how to come off it safely. |
| 45 | Red-flag banner, fungal — N-15 | Don't use steroid or mixed steroid-antifungal creams: they can make fungal infections worse. | Steroid or mixed steroid-antifungal creams can make a fungal infection worse and spread it. A doctor can check what the rash is. |
| 46 | Red-flag banner, mole or sore (last sentence) — N-15 | Don't put creams, acids or home remedies on it, and don't try to cut, burn, tie off or remove it at home. | Creams, acids, home remedies or cutting, burning or tying it off at home can cause infection and scars, and can make it harder for a doctor to judge. |
| 47 | Red-flag next goal (`RED_FLAG_NEXT_GOAL`) — N-15 | See a dermatologist first. Once they have looked at your skin, come back and redo the analysis to get treatment steps that fit their advice. | It's worth seeing a dermatologist first. After that, redo the analysis to get steps that fit their advice. |
| 48 | API `POST /api/v1/ingredients/check/` with a `for_baby` that isn't a bool or true/false/1/0/yes/no/on/off — review D3 | treated as false | 400 "for_baby must be true or false." |
| 49 | Substance reason, steroid creams (`safety.py` `_STEROID`, migration 0042) — IC-9, N-16 | A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time… | A steroid medicine: it calms itch and redness, usually within days. If a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time… (rest unchanged) |
| 50 | Paste check with a brand word (Betnovate, Dermovate, Diprosone, Elocon) — IC-9 owner rule d | Caution: medicine (steroid finding) | no finding (generic names only; the word is an unknown name) |
| 51 | (new) Medicine page headline (`/skin/check/m/<pk>/`, API `safety.headline`) — IC-9 | — | This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised. |
| 52 | (new) Medicine page, "What it may do" — IC-9, N-16 | — | It calms itch and redness, usually within days. |
| 53 | (new) Medicine page, "What to know" (three lines) — IC-9, N-15/N-16 | — | Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne and marks. / On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is. / Stopping suddenly after long use can cause a flare. |
| 54 | (new) Medicine page, a non-steroid entry (fallback) | — | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. |
| 55 | (new) Medicine page, a triple cream with tretinoin or hydroquinone (or tazarotene) | — | Not suggested in pregnancy or breastfeeding. |
| 56 | (new) Medicine page, "Also in it" (combination creams) | — | Antifungal (against fungal infections) / Antibiotic (against bacteria) / Against germs (bacteria and others) / Peeling acid (loosens thick, scaly skin) / Retinoid (a vitamin A medicine) / Skin-lightening medicine / Vitamin D medicine / Another medicine, each followed by ": <generic name>" |
| 57 | (new) Medicine page footer | — | A medicine, not a cosmetic: it is not part of the skincare routines we suggest. |
| 58 | (new) Medicine page facts | — | Generic name / Form / Strength / Company; "Facts as listed on a Bangladeshi medicine database, checked %(date)s." + "Source: <host>" |
| 59 | (new) Label on the medicine page | — | Caution: medicine (amber) |
| 60 | (new) Search result row for a medicine (no badge) | — | <brand> · <form> · steroid medicine · <company> ("medicine" for a non-steroid entry) |
| 61 | (new) Search, a generic name with many entries | — | Showing %(shown)s of %(total)s medicines. Search the brand name to find one. |
| 62 | (new) Search, a close spelling of a brand | — | Did you mean: <brand>, <brand> |
| 63 | (new) Red-flag check, title and intro | — | Using it on a rash? / Three quick questions about the rash. Your answers are not saved. |
| 64 | (new) Red-flag check, questions (Yes / No each) | — | Is it an itchy patch shaped like a ring or a circle? / Is it getting bigger or spreading? / Did it come back, or get worse, after using a cream? |
| 65 | (new) Red-flag check, button | — | See what it means |
| 66 | (new) Red-flag check, any yes — IC-9 addendum | — | It's worth showing this to a doctor. A doctor can check what the rash is. + "Book a dermatologist" (the existing booking link) |
| 67 | (new) Red-flag check, all no | — | Thank you. None of these signs came up. If the rash changes or you are unsure, a doctor can check it. |
| 68 | (new) Red-flag check, not all answered | — | Answer all three questions to see what it means. |
| 69 | (new) API errors | — | No such medicine. / Answer all three questions with true or false. |
| 70 | (new) Sunscreen coach title (sunscreen product page, list page; `skin/ingredients/sunscreen.py`) — IC-10 | — | Sunscreen: how much, and the cost |
| 71 | (new) Sunscreen amount — IC-10, PROVISIONAL | — | For the face and neck, about 1.8 g each time. That is the amount the SPF is tested with (2 mg on each square centimetre of skin) over an adult's face and neck (about 885 square centimetres). Sources: EU Commission Recommendation 2006/647/EC; SCCS Notes of Guidance, 12th revision (Table 4) |
| 72 | (new) Two-finger guide + drawing (inline SVG; its title: "A drawing of two fingers, each with a line of sunscreen along its length.") | — | Two finger-lengths: a line of sunscreen along the index and middle fingers. The American Academy of Dermatology says this is about a teaspoon, for the face. The doctors who made the guide used it for the whole head, face and neck. Sources: AAD; Taylor and Diffey, BMJ 2002 |
| 73 | (new) Generous guide | — | A generous everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. Source: Cancer Council Australia |
| 74 | (new) "What it may do" — N-16 | — | Sunscreen helps protect the skin against sunburn, skin cancer and early skin ageing. / A tinted sunscreen with iron oxide also helps protect against dark spots. Source: AAD |
| 75 | (new) "What to know" — N-16 | — | With less than the tested amount, the protection is much lower than the SPF on the label: if the amount is halved, protection may fall by as much as two-thirds. / It delays sunburn but does not block all UV. Sources: EU 2006/647/EC (recital 14); WHO |
| 76 | (new) "Tips" | — | Outdoors, put it on again about every 2 hours, and after sweating or swimming. / On hot days the sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. Sources: WHO; AAD |
| 77 | (new) Cost per day (product page, only with a size and a price) — IC-10 | — | Cost per day: Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the right amount ≈ at least Tk %(per_day)s a day / Seen at Tk %(low)s to %(high)s; the cost per day uses the lowest price. / Once a day on the face and neck, at about 1.8 g. Putting it on again outdoors uses more. |
| 78 | (new) Links | — | All sunscreens by cost per day (sunscreen product page) / Sunscreens by cost per day (checker search page) |
| 79 | (new) List page `/skin/check/sunscreens/` (API `GET /api/v1/sunscreens/`) | — | Sunscreens by cost per day / Sunscreens whose size and price we know, the lowest cost per day first. This is a list, not a suggestion: each product's own page has its notes. / Prices as seen at shops when checked; they change. / No sunscreen has a known size and price yet. |
| 80 | (new) List rows | — | at least Tk %(per_day)s a day · Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days; the safety label (Caution / Good to know / Nothing flagged, or the list-only "No ingredient list yet" / "List partly checked"); signed in with a profile, the personal verdict label |
| 81 | Questionnaire consent box (`skin_form.html`, consent version `2026-12-3` → `2026-12-4`) — DF-1 | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. My answers (including pregnancy and age group) and results are also kept without my name, contact details, anything I wrote or the time, to research and improve the app; that copy can't be traced back to me, so it stays. I can delete everything personal from my dashboard at any time; answers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. | I agree that Fashion AI may use my answers, including anything I wrote about my skin or health, to suggest a skincare routine. If I use the camera, the numbers it measures (not the photo) are kept so I can see my progress. My answers (including pregnancy and age group), results and camera numbers are also kept without my name, contact details, anything I wrote or the time, to research and improve the app, even if I delete my data or my account; that copy can't be traced back to me, so it stays. I can delete everything personal from my dashboard at any time; answers and camera numbers given while logged out lose any link to me after 90 days. If I book a doctor, they see the result I attach and can change my routine. |
| 82 | Camera step privacy note (`skin_form.html`) — DF-1 (the old "Nothing is saved from the photo" would no longer be true) | Your photo stays on your phone. We only send a few numbers, like how shiny your forehead is. Nothing is saved from the photo. | Your photo stays on your phone. We only send a few numbers, like how shiny your forehead is, and we don't save the photo. If you tick the agreement at the end, we keep those numbers to show your progress. |
| 83 | (new) `/skin/progress/` title and intro (`skin/progress.py`, `progress.html`) — DF-2 | — | My skin progress / What the camera check measured each time you scanned, in plain words. These are camera measurements, not a medical assessment. |
| 84 | (new) Light note, always shown — DF-2 | — | Light and the camera change the numbers. For a fair comparison, scan in the same place and the same light, with the same phone. |
| 85 | (new) No scan yet, with the camera link (`/skin/?mode=camera`) | — | No camera scans yet. When you use the camera check and tick the agreement at the end, its numbers (not the photo) are kept here, so you can see changes over time. / Do a camera scan |
| 86 | (new) One scan | — | One scan so far. After your next camera scan, you can see how each sign compares. / Your latest scan, %(date)s / %(signal)s: %(band)s |
| 87 | (new) Fewer than two scans of the latest measurement version — DF-2 run file | — | We changed how we measure; scan again to compare. |
| 88 | (new) Older-version scans left out of a comparison | — | Scans from before we changed how we measure are not part of this comparison. |
| 89 | (new) Trend lines (neutral, no better/worse) | — | Since your first comparable scan / %(signal)s: %(first)s → %(last)s since %(date)s, a lower band. / … a higher band. / %(signal)s: %(band)s, the same band as on %(date)s. |
| 90 | (new) Signals and bands | — | T-zone shine / Redness / Dark circles / Uneven tone; not seen / mild / marked |
| 91 | (new) Chart and table text alternative | — | Each scan, by sign / %(signal)s over %(count)s scans / Each point is one scan, from %(first)s to %(last)s. Bottom line: not seen; middle: mild; top: marked. The table below has the same scans. / Each scan, by date / Date / Scans table (region label) |
| 92 | (new) Links | — | Back to your dashboard (progress page) / My skin progress (camera scans) (dashboard, "Your Progress" card) |
| 93 | (new) DF-4 marketing checkbox: sign-up, booking (booking sign-up and signed-in patients not yet opted in), account settings | — | Send me skin tips and offers / help: Optional. You can turn this off at any time in your account settings, or with the link in any of these emails. |
| 94 | (new) Account settings page `/account/settings/` | — | ✦ Your account / Account settings / Skin tips and offers / You don't get skin tips and offers by email. / Save / You chose to get skin tips and offers by email on %(date)s. (or without the date) / Turn off skin tips and offers / Back to your dashboard |
| 95 | (new) Account settings messages | — | Skin tips and offers are on. You can turn them off here at any time. / Skin tips and offers are off. We won't email them to you. / Nothing changed. Tick the box to get skin tips and offers. |
| 96 | (new) Opt-out link page `/account/unsubscribe/<token>/` | — | Skin tips and offers / Turn off skin tips and offers from Fashion AI by email? Nothing else about your account changes. / Turn them off / Done. You won't get skin tips and offers from Fashion AI by email. If you change your mind, you can turn them on again in your account settings. |
| 97 | (new) Dashboard | — | Account settings (header link) / Deleting your data also turns off skin tips and offers by email. ("Your Data" card) |
| 98 | (new) Staff usage page `/staff/metrics/` | — | Download the emails of people who chose skin tips and offers (CSV) / Every download is logged. |
| 99 | (new) FA-13 Needs Planner, "Next to buy" cards | — | Shop prices: Tk 1,500 to 3,300 · checked Dec 2026 · source: twelvebd.com (pattern: "Tk %(low)s to %(high)s", "about Tk %(low)s to %(high)s" for VAT-exclusive brand prices, "checked %(date)s", "approximate, older price", "source") |
| 100 | (new) FA-13 Needs Planner, "What you own" table | — | Shop price (column) / price not checked yet · Search: (shop links) |
| 101 | (new) FA-13 Needs Planner, below the cards | — | "about": the brand adds VAT at checkout. |
| 102 | (new) FA-13 Suit Studio | — | What a suit costs in Dhaka / Prices seen in shops and in news reports, for the %(tier)s budget. Shop prices change; older figures are likely higher today. / Cloth for a 2-piece suit / Stitching, 2-piece / Stitching, 3-piece (with waistcoat) / Cloth and stitching together / Ready-made suit, to compare |
| 103 | IC-9 medicine page, "What to know" (`medicine.py` LONG_USE; H4) | Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne and marks. | Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the eyes, long use can raise eye pressure. |
| 104 | IC-9 medicine page, "What to know" (STOPPING; L8) | Stopping suddenly after long use can cause a flare. | Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. |
| 105 | IC-9 medicine page, creams with tretinoin, hydroquinone or tazarotene (PREGNANCY; H5) | Not suggested in pregnancy or breastfeeding. | Not suggested in pregnancy. If you are pregnant, could become pregnant or are breastfeeding, the doctor who prescribed it can advise. |
| 106 | IC-9 medicine page, "Also in it" (calcipotriol; L9) | Vitamin D medicine | Vitamin D-like medicine |
| 107 | IC-9 red-flag check, intro and incomplete (web; API 400) (H1) | Three quick questions about the rash. … / Answer all three questions to see what it means. / Answer all three questions with true or false. | Four quick questions about the rash. Your answers are not saved. / Answer all four questions to see what it means. / Answer all four questions with true or false. |
| 108 | (new) IC-9 red-flag check, fourth question `face_or_child` (web and API; any yes: see a doctor) (H1) | — | Is it on the face or near the eyes, or on a baby or young child? |
| 109 | IC-9 red-flag check, all no (RF_CLEAR; H1) | Thank you. None of these signs came up. If the rash changes or you are unsure, a doctor can check it. | None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If the rash spreads, changes, or hasn't settled within a week or two, a doctor can check it. |
| 110 | Checker safety note, steroid generic names in a paste (SafetySubstance reason, migration skin 0045; H4, L8) | … and cause acne and marks. On an itchy ring-shaped rash … Stopping suddenly after long use can cause a flare. | … and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the eyes, long use can raise eye pressure. On an itchy ring-shaped rash … Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. (also shown now for beclometasone/beclomethasone, diflucortolone, alclometasone, fluocinonide, prednicarbate, flumetasone/flumethasone; H7) |
| 111 | IC-10 coach, amount (AMOUNT; L12) | … over an adult's face and neck … | … over an average adult's face and neck … |
| 112 | IC-10 coach, everyday guide (GENEROUS; L11) | A generous everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. | Cancer Council Australia's everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. |
| 113 | IC-10 coach, two fingers (TWO_FINGERS; H2) | … The American Academy of Dermatology says this is about a teaspoon, for the face. The doctors who made the guide used it for the whole head, face and neck. | … The American Academy of Dermatology suggests at least 1 teaspoon for the face, about this amount. The doctors who first described the guide used it for the head, face and neck together. |
| 114 | IC-10 coach, "What it may do" (MAY_DO_TINTED; H6) | A tinted sunscreen with iron oxide also helps protect against dark spots. | A tinted sunscreen with iron oxides also blocks some visible light, which can help keep dark patches such as melasma from darkening. |
| 115 | IC-10 coach, tips (MIDDAY; H3) | On hot days the sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. | The sun's UV is strongest from two hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. |
| 116 | IC-10 cost line (COST; L10) | Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the right amount ≈ … | Tk %(price)s, %(size)s %(unit)s ≈ %(days)s days at the tested amount ≈ … |
| 117 | Questionnaire consent box (`skin_form.html`, consent version `2026-12-4` → `2026-12-5`; L13) | … even if I delete my data or my account; that copy can't be traced back to me, so it stays. … | … even if I delete my data or my account; that copy is not linked to me, so it stays. … |

## IC-8c gate

flake8 clean; `check` no issues; `makemigrations --check` no changes; `test skin` 634 OK (13 new in `test_ic8c`); `test ai api
core doctor fashion growth metrics user` 736 OK; `node --test` 36 OK. Checker corpus expectations unchanged. e2e not run (no
e2e assertion uses the changed wording; `e2e_flows` checks `data-level="banned"`, an unchanged key).

## IC-10: sunscreen coach (12 Dec 2026)

**Numbers and sources** (all PROVISIONAL for the healthcare-reviewer; constants in `app/skin/ingredients/sunscreen.py`):

| Number | Source (opened 12 Dec 2026) |
|---|---|
| 2 mg/cm² test amount; about 36 g (6 teaspoons) for an adult body; "if the quantity applied is reduced by half, protection may fall by as much as two-thirds" | EU Commission Recommendation 2006/647/EC, recital 14, https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32006H0647 (EUR-Lex served an empty page to the fetch tool; the wording was read from the OJ L 265 PDF copy) |
| Face 565 cm², face cream also on the neck +320 cm² | SCCS Notes of Guidance, 12th revision (SCCS/1647/22, corrigendum 2), Table 4, from Bremmer et al. 2006, https://health.ec.europa.eu/publications/sccs-notes-guidance-testing-cosmetic-ingredients-and-their-safety-evaluation-12th-revision_en |
| Face + neck: 2 mg × 885 cm² = 1.77 g, shown "about 1.8 g" | the two above (our arithmetic) |
| About 1 teaspoon (5 ml) for the face, including neck and ears | Cancer Council Australia, https://www.cancer.org.au/cancer-information/causes-and-prevention/sun-safety/preventing-skin-cancer/how-to-apply-sunscreen (the page says "approximately", not "at least") |
| Two finger-lengths ≈ a teaspoon, for the face; sunburn, skin cancer, premature ageing; tinted iron oxide and dark spots; reapply every two hours and after swimming or sweating | American Academy of Dermatology, https://www.aad.org/public/everyday-care/sun-protection/shade-clothing-sunscreen/how-to-apply-sunscreen (updated 15 Aug 2025) |
| Two finger-strips cover the head, neck and face region at about 2 mg/cm² (origin of the rule) | Taylor and Diffey, BMJ 2002;324:1526, https://pmc.ncbi.nlm.nih.gov/articles/PMC1123459 |
| Delays sunburn, cannot block all UV; reapply every two hours; UV strongest two hours either side of solar noon (roughly 10 am to 2 pm in Bangladesh, solar noon in Dhaka about 11:50-12:10) | WHO, https://www.who.int/news-room/q-a-detail/radiation-protecting-against-skin-cancer (16 Jul 2024) |

**The owner's 1.2 g and the cited area.** The owner's input asked for about 1.2 g computed as 2 mg/cm² × a cited face+neck
area. The only citable area found is the SCCS default (face 565 cm² + neck 320 cm² = 885 cm²), which gives 1.77 g, not 1.2 g
(1.2 g would need about 600 cm², an anecdotal figure with no citable source). The app uses the cited 1.77 g; one constant
(`FACE_CM2`/`NECK_CM2`) changes it. Owner and healthcare-reviewer to confirm.

**Rounding:** days = size ÷ 1.77 g, rounded down; taka a day = the lowest price seen ÷ those days, rounded up (a true "at
least"). The price range is stated when min ≠ max. No size or no price: no figure (never estimated).

**Size parsing:** g and ml alike; oz × 28.35 g, fl oz × 29.57 ml (rounded down to 0.1); a metric size with its oz equivalent
uses the metric size. Gives up on: no unit ("10"), counts and packs ("1pcs", "8gm (3 pcs)", "28 g / 0.98 oz (1 sheet)",
"2 x 50 ml"), two different sizes ("100ml/160ml"), ranges, other units or words. Dev DB (12 Dec 2026): all 94 sunscreens parse
and have a price, so 94 have a cost per day (Tk 5 to Tk 317 a day, median about Tk 31; the top is a 7 g stick); across all 193 variant strings only
"", "10", "100ml/160ml", "1pcs", "28 g / 0.98 oz (1 sheet)" and "8gm (3 pcs)" give up.

**Decisions where the spec was silent:** one application a day (reapplying outdoors "uses more", stated); list rows with no
list or a partly read list get a neutral list-only label ("No ingredient list yet" / "List partly checked") because IC-8c gives
those levels no label; units "g"/"ml" stay in Latin letters in Bangla; the coach (amount, both sides, tips) shows on every
sunscreen page, with the cost only when known, and on the list page; API: `GET /api/v1/sunscreens/` (throttle `ic_search`) and
`sunscreen_cost` (null when unknown) in the product check API for sunscreens; the list is built once per content version
(a Product save bumps it), the personal verdict per request from the cached profiles (query count does not grow with rows).

## IC-10 gate

flake8 clean; `check` no issues; `makemigrations --check --dry-run` no changes. Targeted tests (N-17): `skin.tests.test_ic10`
(new), `test_ic8c`, `test_ic7`, `test_ic8b`, `test_ic9`, `core.test_i18n`. e2e `SunscreenCoachFlowTest` (phone, EN and BN,
axe) OK.

## DF-1: camera scan numbers (12 Dec 2026), for the security and healthcare reviewers

**What is stored** (`skin.models.CameraScan`, migration `skin 0043`): owner (`user`, or `session_key` for a logged-out
visitor, as `UserSkinProfile`), `measurement_version` (`skin.camera.MEASUREMENT_VERSION`, now `fc2-2026-12`), `numbers` (the
seven validated measurements of `MEASUREMENT_RANGES`), `bands` (none / mild / marked for oiliness, redness, dark_circles,
uneven_tone), `quality` (the six validated capture-quality numbers of `QUALITY_RANGES`), `consent_version`, `created_at`.
Indexes: (user, -created_at), (session_key, -created_at), and created_at where user is null (the purge). No photo, frame,
image, file or binary field; no free text; the skin-depth band (Fashion) is not stored here.

**How it gets there:** `POST /api/v1/skin/camera/` still saves nothing (it returns bands). `capture.js` puts the same JSON
body in the questionnaire's hidden `camera_scan` field; only `confirm_result` (the confirmed result) with the consent box
ticked saves it, through `_persist_skin_profile` (so the anonymous per-IP save limit, S-12, applies too). The API takes it as
`camera_scan` on `POST /api/v1/skin/analyze/` with `save=true` (signed in). The server re-validates it with
`skin.camera.scan_record` (same rules as the camera endpoint: version, every number finite and in range, no unknown field,
the quality gate): a payload with any other field (a photo, a frame) or failing the gate keeps nothing, and the result still
shows. The JSON is capped at 2,000 characters. Per owner, at most the camera endpoint's own rate (`REST_FRAMEWORK`
`camera`, 60/hour) is kept; the same numbers as the owner's last scan are not kept twice (a resubmitted form). `camera_scan`
never enters `raw_input`.

**Consent:** `CONSENT_VERSION` `2026-12-3` → `2026-12-4` (text in "Changed user-facing texts" row 81). Saved only under
`2026-12-4`. Added to `skin.anonymise.KEEP_CONSENT_VERSIONS` (it still names the results keeping) and to the new
`SCAN_KEEP_CONSENT_VERSIONS` (it names the camera numbers). Users on an older consent are asked again by the existing
mechanism: the consent box is on every questionnaire, and a scan only happens inside the questionnaire, so the next scan
asks for `2026-12-4`. A "Set your goals" update keeps the row's older consent (SG-1 review M1) and never saves a scan. No
quiz question was added.

**Deleting:** a `pre_delete` signal (as S8-7) on every path (Delete my data, `DELETE /api/v1/me/profile/` which now also
returns `camera_scans_deleted`, account deletion by CASCADE, the 90-day purge): a scan saved under a version in
`SCAN_KEEP_CONSENT_VERSIONS` leaves an `AnonymisedCameraScan` (UUID id, the month only as its first day per IC-0b, no user
or session link, only known keys with plain numbers and known bands are copied), else it is deleted without a copy. The
copy failing never stops the delete. `purge_anonymous_profiles` deletes logged-out scans older than 90 days by their own
`created_at` (they cannot be viewed: DF-2 is signed-in only).

**Decisions where the spec was silent:** only scans that pass the quality gate are kept; "the validated numbers" are the
raw measurements (the signal values are derived from them by `derive_signals`, so DF-2 can recompute them; thresholds are
PROVISIONAL); quality summary = the six quality numbers; a logged-out visitor's scans are kept by session like the result,
and are not moved to an account on sign-in (results are not either); the dashboard re-consent box (`2026-12-3d`, for
answers saved before consent existed) is unchanged and does not cover scans; no admin page for scans; `FaceCapture.send` is
exposed so the e2e flow can feed fixed numbers (the fake camera shows no face). The consent text is a privacy text, not a
clinical one, so it is not in `docs/review/dermatologist-package.md`; the healthcare-reviewer reads it here.

## DF-2: "My skin progress" (12 Dec 2026)

**What it is:** `GET /skin/progress/` (`skin.progress_views.skin_progress`, login required; linked from the dashboard's
"Your Progress" card). One query: the user's own `CameraScan` rows (`user=request.user` only, never a session's or another
user's), newest first, at most 60 (`skin.progress.MAX_SCANS`), only `measurement_version`, `bands`, `created_at`.
`Cache-Control: no-store`. The words and chart data come from the pure module `skin/progress.py` (no models). No migration,
no API endpoint, no JS.

**States:** no scan: a calm line and "Do a camera scan" (`/skin/?mode=camera`); one scan: its bands and the same link;
two or more scans but fewer than two of the latest `measurement_version`: "We changed how we measure; scan again to
compare." plus the latest scan's bands; two or more of the latest version: per signal "T-zone shine: marked → mild since
12 January 2026, a lower band." (or "a higher band", or "…, the same band as on …"), comparing the oldest and the newest
scan of that version; older-version scans are left out and say so. The light note shows in every state.

**Chart choice:** a server-rendered SVG per signal plotting each scan's **band level** (not seen / mild / marked), scans
evenly spaced in date order with the first and last dates under it. Not `derive_signals` values: their scales differ per
signal and the band thresholds are PROVISIONAL, so a numeric line would suggest a precision we do not have; the band is
also what the user was shown at the scan. Each SVG has `role="img"` with `<title>` and `<desc>`, and a table (caption,
row and column headers) has the same data; the table sits in a focusable, labelled scroll region for 360 px phones.

**Decisions where the spec was silent:** dates in Bangladesh time (Asia/Dhaka), "12 January 2026" (Django's month names;
Bangla digits in Bangla); band words "not seen / mild / marked" (the spec's own words; the camera step says "clearly / a
little / not seen"); "Dark circles" reuses the dashboard's label; a signal missing from some scans is plotted only where
present; scans are not shown to logged-out visitors (their scans stay session-owned and are purged after 90 days, DF-1);
no delete-one-scan control (Delete my data covers it). No clinical text: nothing here is a claim about the skin, so it is
not in the dermatologist package.

**Tests:** `skin.tests.test_df2` (16: login, 0/1/2+ scans, mixed versions, latest-version-only comparison, trend words,
other users and session scans hidden, one query, the 60 cap, SVG with title/desc/table, Bangla digits, no-store, dashboard
link, the pure summary, calm words); `test_ic8c` scans `skin/progress.py` and `progress.html`; e2e `ProgressFlowTest`
(phone, EN and BN, axe, the table region takes keyboard focus).

## DF-4: marketing opt-in (12 Dec 2026), for the security reviewer

**Fields** (on `user.User`, migration `user 0003`): `marketing_opt_in` (bool, default False), `marketing_opt_in_at`
(when it was turned on; ticking again under the same text keeps the first time), `marketing_text_version` (the checkbox
text's version, `user.marketing.MARKETING_TEXT_VERSION = "2026-12-1"`; a new wording gets a new version). They describe the
current choice only: **opting out clears all three** (no marketing history kept). The admin shows them read-only: staff
can never opt anyone in.

**Where the box is:** sign-up (`/users/register/`, `marketing_opt_in`), booking (`marketing-opt_in`: for the booking-flow
sign-up and for a signed-in patient who hasn't opted in; applied only when the booking is made, so only after the account
was created or the password matched), and account settings (`/account/settings/`, new, linked from the dashboard header).
Never ticked, never required, its own label and place, not part of the booking consent. A sign-up with an email that
already has an account (S8-3: same answer as a new one) never changes that account's choice. Google sign-in has no box
and leaves marketing off.

**Opting out:** in settings, one button (`POST action=off`). For later emails, `user.marketing.unsubscribe_url(user)`
builds `SITE_URL/account/unsubscribe/<token>/`. The token is `django.core.signing.dumps(user.pk,
salt="user.marketing.unsubscribe.v1")` (HMAC-SHA256 with `SECRET_KEY`): no email in it, **no expiry** (an email can be
opened years later; the link can only turn marketing off, so a leaked link does no harm). Rotating `SECRET_KEY` breaks old
links unless the old key stays in `SECRET_KEY_FALLBACKS`; bumping the salt version retires all links. GET shows a confirm
page with one button and changes nothing (mail scanners follow links); POST (CSRF-protected, no login) runs one `UPDATE`
by id. Every token, valid, tampered, foreign-salt or for a deleted account, gets the same page, so the link never tells
whether an account exists; repeating it is harmless. `no-store`, `Referrer-Policy: no-referrer`, `X-Robots-Tag: noindex`.
Not built: RFC 8058 one-click (`List-Unsubscribe-Post`) would need a CSRF-exempt POST; add it with the sending sprint.

**Staff CSV:** `GET /staff/marketing-opt-ins.csv` (`staff_member_required`: others are sent to the admin login; linked
from `/staff/metrics/`). Columns `email, opted_in_at, text_version`, no names; only active, opted-in, non-demo accounts.
Every download is logged twice: an admin `LogEntry` (who, when, "Downloaded the marketing opt-in CSV (N rows).", visible in
the admin's history) and the `user.marketing` logger at INFO (staff user id and row count, never an email). Cells starting
with `= + - @`, tab or CR get a leading `'` (formula injection). `Cache-Control: private, no-store`, `attachment`.

**Deletion (N-7):** the opt-in lives on the account, so account deletion takes it and the email with it. "Delete my data"
(web) and `DELETE /api/v1/me/profile/` also turn marketing off (decision: the user asked to delete everything personal;
the dashboard says so; the API payload is unchanged). Anonymised copies (`AnonymisedSkinResult`, `AnonymisedCameraScan`)
have no email, name or marketing field (tested).

**Decisions where the spec was silent:** fields on `User` (no profile model exists); a new minimal settings page (the app
had none); signed-in booking shows the box only to patients not yet opted in, and an unticked box never turns an
existing opt-in off; opt-out clears the time and version; demo accounts left out of the CSV. Texts: rows 93-98 above;
Bangla drafts PROVISIONAL in `django.po` and `docs/review/bangla-review.md`.

**Tests:** `user.test_df4` (34: box present and unticked in all places, opt-in time and version, taken email and wrong
password never opt in, settings on/off, Google sign-in stays off, signed link GET/POST, tampered/foreign/deleted tokens
answer the same, idempotent, CSRF, staff CSV access, logging, formula escaping, deletion paths, anonymised models).

## FA-13: fashion prices and shops (12 Dec 2026; decision N-9 lifts the fashion freeze for this item only)

**Data:** `docs/data/fashion/fashion-item-prices.csv` (64 rows) and `fashion-shops.csv` (26 rows) stay the source of truth.
The app container mounts only `./app`, so dated copies live in `app/fashion/data/` (`fashion_item_prices_2026_12_11.csv`,
`fashion_shops_2026_12_11.csv`); `fashion/price_data.py` names them (`CURRENT_PRICES`, `CURRENT_SHOPS`). A data update is a
new dated copy, the two constants, and a data migration that names its own file (as `0015` does).

**Import:** `python manage.py load_fashion_prices [--prices PATH] [--shops PATH]`, idempotent, in one transaction.
- New model `ItemPrice` (migration `fashion 0014`): item, gender and tier as written in the CSV (unique together), low,
  high, typical, basis, example shops, source URLs (list), `date_observed` **as text**, confidence, notes,
  `vat_exclusive`, `active`. A row is updated in place when anything changed, never duplicated.
- **A row that leaves the CSV is marked inactive, not deleted** (it stops showing; it comes back if the CSV lists it
  again). A bad row (unknown tier, low above high, a non-web source, no date, a repeated key) is rejected and reported, and
  its key keeps what the database had.
- `vat_exclusive` is set when the row's basis, example shops or notes say "+ VAT" (the CSV has no VAT column): 13 rows.
- **Shops** are merged by normalised name (lower case, no parenthesis or punctuation, without a trailing "bangladesh" or
  "footwear": "Bata" = "Bata Bangladesh", "Apex" = "Apex Footwear", "Ecstasy (Tanjim men / Zarzain women)" = "Ecstasy").
  An existing shop keeps its name, search link and flags; the CSV adds `website`, `sources` (appended, never dropped) and
  the other columns in `research`. The 14 FA-9 shops get "RS-4d §5.2" as their first source. A new shop has no search
  link and `verified` false, so it never makes a link.
- **Where it runs:** migration `fashion 0015` (every database, like the other fashion content migrations; reversible) and
  `load_fashion_data` (which replaces the shops with the FA-9 rows, so it merges again at the end). Not from
  `load_initial_data`: fashion content has never loaded there.

**Import counts** (a fresh database, then a second run):

| Run | Prices | Shops |
|---|---|---|
| First (migration `0015`) | 64 created, 0 updated, 0 rejected | 12 merged (Aarong, Yellow, Ecstasy, Richman, Infinity Mega Mall, Sailor, Le Reve, Easy Fashion, Kay Kraft, Apex, Bata, Daraz), 14 added, 78 source URLs added, 0 rejected → 28 shops |
| Second (`load_fashion_prices`) | 0 created, 0 updated, 64 unchanged, 0 made inactive | 26 merged, 0 added, 0 sources added |

Added shops: Lubnan, Cats Eye, Twelve Clothing, Gentle Park, SaRa Lifestyle (incl. DHEU), Anjan's, Rang Bangladesh, Bay
Emporium (Bay), Fit Elegance, Top Ten / Raymond, the Elephant Road / Bata Signal tailors, Dapper Bespoke, Islampur /
Nawab Bari Gate, Local markets. Blucheez and Othoba are FA-9 shops the CSV doesn't list; they stay as they were.

**Display** (`fashion/prices.py`, pure; `_shop_price.html`):
- Needs Planner: each "Next to buy" card gets a "Shop prices:" line; the "What you own" table gets a "Shop price" column.
  The RS-4d planning range and the cost per wear stay as they were (decision: the fashion corpus pins them, and they
  cover every item); the checked price is an extra line, for the profile's clothing set and budget tier.
- Suit Studio: "What a suit costs in Dhaka" for the profile's tier (mid without a profile): cloth, stitching 2-piece and
  3-piece, the total, and a ready-made suit to compare. Also in `GET /api/v1/fashion/suit/` (`suit_prices`); the planner
  API items carry `shop_price`.
- Rules: "checked Dec 2026" from a plain YYYY-MM-DD or YYYY-MM, any other `date_observed` shown as written ("checked
  2021-2022"); the first source URL linked by its domain; "approximate, older price" when the earliest year written is before
  2025 or confidence is low or low-medium (medium-low is not); "about" for VAT-exclusive rows; no row → "price not checked
  yet" plus the shop search links (the existing FA-9 links; for suit items, verified shops' "men suit" search), never a
  number. Bangla digits in Bangla; "Tk" in English and "৳" in Bangla, as IC-10.
- **Item mapping (PROVISIONAL, `prices.CAPSULE_ITEMS`):** formal and casual shirt → Shirt; chinos, formal trousers, jeans →
  Trousers (men's rows only); sweater, hoodie; light jacket → Winter jacket (the rows include bombers and quilted jackets);
  abaya; both panjabis → Panjabi; kurti; both three-pieces → Salwar kameez 3-piece; both sarees → Saree; hijab; formal shoes;
  loafers and sneakers → Casual shoes / sneakers; women's flats; everyday sandal. A "men (unisex)" row also serves women when
  the item has no women's row; a "men" row never does.
- **No price row (says "price not checked yet"):** T-shirt, polo, vest, thermal inner, long dress, house dress, quick-dry
  trousers, ethnic trousers, leggings, men's blazer (the CSV blazer rows are women's), shawl, long cardigan, pajama, fatua,
  lungi, koti, blouse and petticoat, winter three-piece, orna, hijab cap, niqab set, muffler, belt, socks, sun cap, home
  slippers, rain footwear, umbrella, raincoat, bag cover; women's jeans. Suit Studio: stitching 2-piece premium, stitching
  3-piece budget and premium, ready-made suit budget and premium. CSV rows no screen names yet: women's blazer, women's
  formal shoes / heels.

## FA-13 gate

flake8 clean; `check` no issues; `makemigrations --check --dry-run` no changes. Targeted tests (N-17): `fashion`
(206, incl. the new `fashion.tests.test_fa13`, 31), `core.test_hd5.EmptyStatesTest`, `skin.tests.test_ic8c`. e2e
`FashionFlowTest` OK (the e2e service, the only container with Playwright).


## Fix pass (12 Dec 2026, architect)

- **Language leak in `core.test_i18n`.** LocaleMiddleware activates the request's language (cookie or Accept-Language)
  on the test thread and never deactivates it, so a Bangla request in `core.test_i18n` left "bn" active for later tests.
  `skin.tests.test_camera.JsParityTests.test_quality_messages` compares `camera.QUALITY_MESSAGES` (lazy strings) with
  measure.js and then saw Bangla. Proof, one process each: before, `test core.test_i18n skin.tests.test_camera --keepdb`
  FAILED (1 failure, test_quality_messages: English vs Bangla); with `skin.tests.test_df1` in the same run it passed only
  because DF-1's own English requests reset the language in between (order-dependent). Fixed at the source: the three
  test classes in `core.test_i18n` share `ResetLanguageMixin` (`addCleanup(translation.deactivate)`). After: both
  `core.test_i18n skin.tests.test_camera` (26) and `core.test_i18n skin.tests.test_camera skin.tests.test_df1` (45) OK.
  No camera or DF-1 test changed.
- **IC-9 seed duplicate.** `load_medicines` keyed rows by brand, form, strength and company, so after an admin edited
  one of those the next load created the seed row again; `test_an_admin_edit_is_kept` asserted that (2 Elocon rows).
  Failing test first (expectation replaced, reason in the test: "architect, 12 Dec 2026: duplicate on reload is a
  bug"): edit a row's company, load, expect 0 created and the edit kept (it failed: 1 created). Fix: `MedicineProduct.seed_key`
  (CharField 500, unique, non-editable, read-only in the admin), migration skin 0044 (add nullable, backfill, make
  unique; reversible). The CSV's `source_url` is the generic's brand-names page shared by many rows, so the key is each
  product's own MedEx brand page: a new `brand_url` column in both CSV copies, matched from the raw MedEx pages saved on
  12 Dec 2026 by brand + form + strength (+ company when needed; company cross-checked for every row): **379 of 379 rows
  matched, all unique, 0 fallback** (the five "N/A" strength rows, Fungistat x2, Monacom, Tetracomb x2, are the rows
  MedEx lists with no strength). Fallback key for a row without a brand page: `source_url#brand|form|strength`.
  Backfill: a row still as seeded gets its brand page; an edited row gets the one CSV row matching 4 of its 5 fields
  (brand, form, strength, company, source_url) if no other row claims it; anything else (edited further, or added in
  the admin) gets the fallback key from its own values (made unique with "|company", then "|#id"). Dev DB: 379 rows,
  379 brand-page keys. `load_medicines` now creates only missing seed keys (and never a row whose brand, form, strength
  and company already exist). Django reviewer: 0042 now imports a frozen copy of its loader
  (`skin/migrations/_medicines_2026_12_12.py`, same behaviour); 0042's reverse still deletes by brand, form, strength
  and company (the seed key is already gone when it runs), i.e. only rows still as seeded; edited rows are kept. Brand
  page not shown on the medicine page (the generic page stays the cited list source). Targeted tests:
  `skin.tests.test_ic9` (incl. 4 new: the admin edit, brand/form/strength edits, the backfill, the unique fallback) and
  `skin.tests.test_content_sync` (0044 appended to its content migrations): 39 OK. flake8 clean, `check` no issues,
  `makemigrations --check --dry-run` no changes; 0044 unapplied and reapplied on the dev DB; `load_initial_data` adds 0.

## IC-9 / IC-10 healthcare review follow-up (12 Dec 2026)

Texts in "Changed user-facing texts" rows 103-117; Bangla drafts PROVISIONAL (`docs/review/bangla-review.md`, last section);
dermatologist package updated (which texts stay PROVISIONAL). Each cited page was opened on 12 Dec 2026 (AAD, WHO and Cancer
Council by web fetch; PMC, EUR-Lex and the SCCS PDF in the built-in browser / the PDF text):

- **H2 two fingers.** AAD: "When applying sunscreen to your face, use at least 1 teaspoon (about the amount needed to cover
  the length of your index and middle fingers)." Taylor and Diffey, BMJ 2002;324:1526: two strips "on to both the index and
  middle fingers" for each of 11 "rule of nines" areas, area 1 "Head, neck, and face", approximating the 2 mg/cm² test dose.
  Both supported, so the line keeps both sources, reworded to what they say. PROVISIONAL.
- **H3 midday.** WHO: "The sun's UV rays are the strongest two hours before to two hours after solar noon." The page says
  nothing about hot or cloudy days, so neither does the line. PROVISIONAL.
- **H6 tinted.** AAD: "a tinted sunscreen with iron oxide, you better protect your skin from developing dark spots"; "Iron
  oxide protects your skin from the sun's visible light." Melasma is not named on the page: the reviewer's wording is used
  and stays PROVISIONAL.
- **L11 Cancer Council.** "For an adult, the recommended application is 5mL (approximately one teaspoon) for each arm, leg,
  body front, body back and face (including neck and ears)." No "at least", no "more than the tested amount", nothing about
  spreading thinly: the line says only "about 1 teaspoon (5 ml) for the face, including the neck and ears", named as theirs.
- **EU 2006/647/EC recital 14** (EUR-Lex): "sunscreen products have to be applied in quantities similar to the ones used for
  testing, i.e. 2 mg/cm2 … if the quantity applied is reduced by half, protection may fall by as much as two-thirds."
  Confirmed; TOO_LITTLE no longer PROVISIONAL.
- **SCCS/1647/22 Table 4** (page 29, "Mean exposed skin surface area per product category (Bremmer et al., 2006a; 2006b)"):
  "Face cream 565", "(+applied on neck) 320" cm² (a footnote marker follows the 320 in the PDF text). Confirmed.
- **H1** a fourth red-flag question (`face_or_child`; web, API and the e2e flow), any yes reads the doctor outcome; the API
  needs all four answers for "clear". **H7** eight steroid generic names in `rx_only.py` (STEROID_TERMS and RX_ONLY_TERMS);
  migration skin 0045 widens `SafetySubstance.reason` / `reason_bn` (1000 / 1200: the steroid reason is now 584 characters),
  updates the steroid reason only where it still holds the 0042 text, adds the eight restricted rows (missing only), then, as
  0040 did, lets `load_safety` create seed rows that did not fit the old column. Reversible, skips an empty database, in
  `test_content_sync.CONTENT_MIGRATIONS`.
- **L13 consent.** "that copy can't be traced back to me" -> "that copy is not linked to me". The meaning is the same (an
  anonymised copy kept after a deletion), but the project rule is "bump the version whenever the wording in skin_form.html
  changes", so `CONSENT_VERSION` is `2026-12-5`, added to `KEEP_CONSENT_VERSIONS` and `SCAN_KEEP_CONSENT_VERSIONS` (2026-12-4
  stays in both). The dashboard box (`2026-12-3d`) is unchanged.
- Tests: `skin.tests.test_ic_hc_review` (new, 12); `test_ic9`, `test_ic10`, `test_ic8_review` expectations changed by review
  (reason in each test).

## Sprint 10 security and django review follow-up (12 Dec 2026)

- **S1 consent per scan.** `save_scan` takes `consent` (the box ticked on this submission) and keeps nothing unless it is
  "yes" and the version is the current one; `_persist_skin_profile` passes `post.get("consent")`. The API already requires
  `consent: true` (`AnalyzeRequestSerializer.validate_consent`; a missing field is a 400 too). Tests: no scan without
  consent on the web confirm, the API (false or missing) or `save_scan` itself.
- **S2 race.** For a signed-in owner the count, the repeat check and the insert run in one transaction after
  `SELECT ... FOR UPDATE` on the user row (test: the lock comes before the insert). A session owner has no row to lock: two
  parallel requests could each keep one scan past the 60/hour limit; that relies on the per-IP camera throttle (S-12) and
  the anonymous save limit (documented in `save_scan`).
- **S3 key rotation.** `SECRET_KEY_FALLBACKS` now comes from `DJANGO_SECRET_KEY_FALLBACKS` (it was not configured);
  runbook in `docs/LAUNCH_CHECKLIST.md` ("Rotating the secret key"), a line in `docs/OWNER_GUIDE.md`, `.env.example`. Test:
  a link signed with the old key fails without the fallback and works (and opts out) with it.
- **S4 red-flag rate limit.** `checker_views.visitor_key` uses `skin.throttles.client_ident`, i.e. DRF's
  `get_ident` with `NUM_PROXIES` (`DJANGO_NUM_PROXIES`, 1 on Render): it does not trust `X-Forwarded-For` blindly. Not
  changed. Note: `rate_allowed` counts in the default cache; with locmem (dev, tests) that is per worker, production uses
  Redis or the database cache (launch checklist §1).
- **S5 staff CSV.** New permission `user.export_marketing` (migration user 0004); the view needs it (or a superuser) on top
  of `staff_member_required` (plain staff: 403, nothing logged), streams the rows (`StreamingHttpResponse`, `.iterator()`)
  and caps them at `MARKETING_CSV_MAX_ROWS` (default 50,000; the log records the rows sent). The `/staff/metrics/` link shows
  only with the permission. `user.test_df4.StaffCsvTest` grants the permission (security review).
- **S6 Vary.** The web checker pages already had `Vary: Cookie` (the session middleware adds it once `request.user` is
  read); `_cache_header` now adds it explicitly. The API twins had `Vary: Accept-Language, Cookie` but not `Authorization`
  while their Cache-Control depends on a token: `_no_store` adds `Cookie` and `Authorization`. Test on all four pages and the API.
- **D1 shops kept.** `load_capsule_content` no longer deletes the shops: it creates only seed shops whose key and normalised
  name are both missing (a deleted seed shop comes back). Admin edits and admin-added shops survive `load_fashion_data`;
  the RS-4e / S8-10 Apex corrections and the FA-13 merge still apply after it.
- **D2 CSV copies.** `core.test_s10_review.CsvCopiesTest` compares the sha256 (line endings folded) of each app copy with
  its `docs/data` source; skipped in the container (only `./app` is mounted), runs on a full checkout. On the host today all
  three pairs match.
- **D3** `price_data.import_prices` bumps the content version itself.
- **D4** `run_check` does not mutate the cached sunscreen profiles (it only reads them and builds new lists; test: a
  personal-verdict list leaves the cached rows identical). `service.tables()` is not cached as a whole, but every part is
  (`knowledge()` memo per content version, product categories in the versioned content cache, the ingredient db in
  db_access): a warm call makes 0 queries (test). No change.
- Test DB note: the kept `test_skinapp` had empty fashion tables (from an earlier flush, not from this change), so the
  fashion tests failed there; it was dropped and recreated, and `fashion.tests.test_fa9 test_fa13 test_fa11 test_s8_10` pass.
