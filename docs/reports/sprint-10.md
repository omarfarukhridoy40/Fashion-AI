# Sprint 10 report: data, steroid check, sunscreen coach, progress

**Branch:** `sprint-10/data-and-checker`. **Run file:** `docs/plans/run-sprint-10.md`, plus `docs/plans/run-sprint-10-addendum.md`
(owner decisions N-15 "awareness, not alarm" and N-16 "both sides, for everyone", 12 December 2026). Started with IC-8c;
later items append their sections.

## Items

| Item | Commit | Notes |
|---|---|---|
| IC-8 | `b2189f6` | Product data refresh (1,005 products), categories as data (D1), children's rules, B6/B7/W1. |
| IC-8c | this commit | Awareness, not alarm (N-15, N-16): labels, texts, the calm look; engine levels, verdict keys and corpus expectations unchanged. Migration `skin 0039`. |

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

Every text IC-8c changed, then (rows 26-48) the IC-8 / IC-8c review follow-up (healthcare-reviewer H1-H4, M5-M10, L11-L13, the red-flag banner under N-15; django-reviewer D2, D3), then (rows 49-69) IC-9, the steroid check (rows marked "(new)" are new texts). English shown; the Bangla drafts changed with each (PROVISIONAL, `docs/review/bangla-review.md`).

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

## IC-8c gate

flake8 clean; `check` no issues; `makemigrations --check` no changes; `test skin` 634 OK (13 new in `test_ic8c`); `test ai api
core doctor fashion growth metrics user` 736 OK; `node --test` 36 OK. Checker corpus expectations unchanged. e2e not run (no
e2e assertion uses the changed wording; `e2e_flows` checks `data-level="banned"`, an unchanged key).
