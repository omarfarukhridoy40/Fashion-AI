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

Every text IC-8c changed. English shown; the Bangla drafts changed with each (PROVISIONAL, `docs/review/bangla-review.md`).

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

## IC-8c gate

flake8 clean; `check` no issues; `makemigrations --check` no changes; `test skin` 634 OK (13 new in `test_ic8c`); `test ai api
core doctor fashion growth metrics user` 736 OK; `node --test` 36 OK. Checker corpus expectations unchanged. e2e not run (no
e2e assertion uses the changed wording; `e2e_flows` checks `data-level="banned"`, an unchanged key).
