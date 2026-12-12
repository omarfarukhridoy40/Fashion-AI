# Design: the ingredient checker (Sprint 9, IC-1 … IC-7)

**Status:** build note, 11 December 2026. Research and sources: `docs/research/RS-20-ingredient-checkers.md`. Spec: `docs/plans/run-sprint-9.md` ("What Sprint 9 builds", "Items"). Anything marked **PROVISIONAL** is a default the owner or the dermatologist can change. Migration numbers are "the next free one"; `0024_ic0b_anonymised_month` already exists.

**Rules that carry over:**
- The new pure modules never import models. Content comes only through `skin/db_access.py`, as for `logic.py`, `routine.py`, `goals.py` and `masks.py`.
- One verdict engine: the Sprint 6 TR-1 `parse_inci()` / `verdict()` in `skin/trends.py` is **removed** and its callers use the new one (§3.7).
- Clinical content is data migrations plus a matching `load_initial_data` update, reviewed by healthcare-reviewer.

---

## 1. Data model

### 1.1 `Ingredient`: extend it, don't add a parallel table (IC-1)
Today there are 18 rows, the engine's "routine ingredients" (`niacinamide`, `retinol`, `spf` …). The ~800 checker rows go into the same table.

**Must not change** (the engine, `content_sync` and the corpus depend on these):
- the 18 existing `key` values and every existing field: `label`, `label_bn`, `why`, `why_bn`, `targets`, `sensitivity_safe`, `dehydrated_safe`, `phase_min`, `product_type`, `time`, `is_active`, `pregnancy_safe`, `caution`, `caution_bn`;
- `get_ingredient_db()`: its row keys and **its row set** (still only the 18 routine rows), and `INGREDIENT_DB_CACHE_KEY = "ingredient_db_v2"`;
- `pregnancy_unsafe_keys()` and `unsafe_word_pattern()`. Both read `get_ingredient_db()`. If 800 rows leaked in, the pregnancy sentence filter would start removing sentences that name checker-only words;
- `content_sync._INGREDIENT_FIELDS` (the new fields stay out of it, so `load_initial_data --update` never touches checker data);
- `PREGNANCY_UNSAFE_FLOOR`, `PREGNANCY_UNSAFE_FLOOR_WORDS` and `PREGNANCY_FLOOR_NAMES` in `logic.py`.

**Migration `0025_ic1_ingredient_knowledge` (schema):**

| Field | Type | Notes |
|---|---|---|
| `is_routine` | `BooleanField(default=True, db_index=True)` | The existing rows stay True. Checker rows are False. `get_ingredient_db()` adds `.filter(is_routine=True)`. |
| `inci_name` | `CharField(200, blank=True, db_index=True)` | Canonical INCI, e.g. "Sodium Hyaluronate". |
| `family_key` | `CharField(100, blank=True)` | The routine key this belongs to: "Retinyl Palmitate" → `retinol`, "Sodium Hyaluronate" → `hyaluronic_acid`. Blank = no family. Routine rows point to themselves. This replaces `INCI_KEYS`, `FAMILY_KEYS` and `PREFIX_KEYS` in `trends.py`. |
| `functions` | `JSONField(default=list)` | CosIng function words: `["humectant", "skin conditioning"]`. |
| `what_it_does`, `what_it_does_bn` | `TextField(blank=True)` | One or two plain sentences: function first, no claims. BN can be blank (falls back to EN, I18N-2 rule). |
| `cosing_ref` | `CharField(40, blank=True)` | CosIng ref no. Each row's source = EU CosIng plus its URL (RS-20 §2.1). |
| `is_base` | `BooleanField(default=False)` | Recognised, nothing to say (water, glycerin-type base). Replaces `BASE_NAMES`. |

`product_type`, `time`, `why` and `targets` get `blank=True` (AlterField; no DB change) so checker rows can leave them empty. `targets` **is** the concern-targets mapping (comma-separated concern keys, same vocabulary as today: `acne`, `pigmentation` …). Checker rows fill it only when evidence is decent (healthcare-reviewer).

**New model `IngredientAlias`** (same migration):
- `ingredient` FK (CASCADE, related_name `aliases`);
- `alias` `CharField(200)`, as written;
- `norm` `CharField(200, unique=True)`, from `parse.norm()`;
- `lang` choices `en | bn | banglish`;
- `kind` choices `inci | common | ci | marketing | misspelling`.

Examples: Aqua / Water / Eau; Parfum / Fragrance / Perfume; "CI 77891" / Titanium Dioxide; Vitamin B3 → niacinamide; "নায়াসিনামাইড" (bn); "niasinamid" (banglish); পারদ / "parod" → mercury. `unique=True` on `norm` makes one name map to one ingredient. A clash is an admin validation error, never a silent overwrite.

**New model `IngredientFlag`** ("flags each with a source"):
- `ingredient` FK (CASCADE, related_name `flags`);
- `flag` choices:
  - `pregnancy_avoid`, `pregnancy_ask_doctor`;
  - `reactive_irritant`;
  - `eu_fragrance_allergen`, `fragrance` (undisclosed parfum), `essential_oil`;
  - `exfoliant`, `strong_active`;
  - `drying_alcohol`, `may_clog_pores` (**PROVISIONAL**, RS-20 §1.1);
  - `uv_filter`, `eu_strength_limit` (Annex III strength limits, e.g. retinol, arbutin, kojic acid);
- `source_name` (`CharField(200)`), `source_url` (`URLField`), `checked_on` (`DateField`), `note` + `note_bn` (`CharField(300, blank)`);
- `unique_together = (ingredient, flag)`.

**The pregnancy floor stays in code.** The verdict treats an item as pregnancy-unsafe when any of these holds:
- it has `pregnancy_avoid`;
- its `family_key` is in `pregnancy_unsafe_keys()` (the code floor plus DB rows);
- its name matches `PREGNANCY_UNSAFE_FLOOR_WORDS`;
- it is on the restricted list with `pregnancy_unsafe=True` (§1.2).

The DB can add pregnancy-unsafe ingredients, never remove these (same contract as Follow-up 1). A test proves it: deleting every `pregnancy_avoid` flag still flags retinyl palmitate, salicylic acid, arbutin and tranexamic acid.

**Content:**
- Data migration `0026_ic1_ingredient_content` reads the frozen constants in `skin/migrations/_content_2026_12_ic1_ingredients.py` (the existing `_content_*.py` pattern): ~800 rows, aliases, flags and a seed taken from today's `trends.py` sets, so no TR-1 name is lost.
- `load_initial_data` imports the same module.
- Write with `bulk_create`, then `clear_all_caches()`.
- Add `IngredientAlias` and `IngredientFlag` to `CONTENT_MODELS` in `skin/apps.py`.
- Admin: `IngredientAdmin` gets the two inlines, a "Checker" fieldset, a `list_filter` on `is_routine` and `flags__flag`, and `search_fields += ["inci_name", "aliases__norm"]`.

### 1.2 Safety lists (IC-2)
**`SafetySubstance`** (migration `0027_ic2_safety_lists`, schema plus seed):

| Field | Type |
|---|---|
| `level` | choices `banned` (🔴) / `restricted` (🟠) |
| `term` | `CharField(120)`, `term_bn` `CharField(200, blank)`; matched as a whole word on the normalised label |
| `ingredient` | FK to `Ingredient`, null, SET_NULL (when the substance has a row) |
| `rx_only` | bool: medicine-only (prescription) |
| `pregnancy_unsafe` | bool |
| `reason`, `reason_bn` | `CharField(300)` |
| `source_name`, `source_url`, `source_date` | where it is listed, e.g. "EU Reg. 1223/2009 Annex II, entry N", "Minamata Convention Annex A", "S8-6 prescription list (RS-2)" |
| `annex_ref` | `CharField(40, blank)` |
| `is_active` | bool |

`unique_together = (level, term)`.

**One list shared with `rx_only.py`:**
- `skin/rx_only.py` stays the **code floor**, exactly as it is (`doctor/rules.py` keeps calling `rx_terms_in()`; no behaviour change there).
- The seed creates one `restricted, rx_only=True` row per `term_key(t)` in `RX_ONLY_TERMS`, with `pregnancy_unsafe = term in PREGNANCY_UNSAFE_TERMS`, plus "oral tranexamic acid".
- The checker uses `rx_terms_in(text)` **and** the DB rows. The DB can add terms (and BN reasons), never remove the floor.
- A test fails if any `RX_ONLY_TERMS` entry has no active row, so admin and code can't drift.
- **Banned seed:** mercury and its compounds (mercury, mercuric, mercurous, calomel, "hydrargyri", "ammoniated mercury", পারদ), source Minamata Annex A plus EU Annex II.
- **Restricted seed** (besides the rx list): hydroquinone (EU Annex III; rx in BD, already in rx list); topical corticosteroids (already in the rx list, so `trends.NEVER_NAMES` folds into this table).
- Annex entry numbers are filled at import from CosIng (RS-20 §2.2, **PROVISIONAL** until checked).

**`BannedProduct`** (BSTI by name):
- `brand` `CharField(120, blank)`, `name` `CharField(200)`, `aliases` `JSONField(list)`, `norm` `CharField(300, db_index)`;
- `regulator` (default "BSTI"), `reason`, `reason_bn`, `source_url`, `source_date`, `is_active`.

Seed only from the two notices in RS-20 §3.1 (13 Jul 2022 and 4 Aug 2026), with names as published. **Never add a name without a regulator source.**

Add `SafetySubstance` and `BannedProduct` to `CONTENT_MODELS`. Admin: list filters on level, `rx_only` and `source_date`; `clean()` requires a URL and a date.

### 1.3 Extend the catalogue `Product` (IC-5)
Migration `0028_ic5_product_checker`:

| Field | Type / notes |
|---|---|
| `brand`, `variant` | `CharField(120, blank)` |
| `aliases` | `JSONField(list)`: other names, including Banglish ("ponds white beauty", "পন্ডস") |
| `category` | choices `cleanser, toner, serum, moisturiser, sunscreen, whitening_cream, beauty_cream, soap, mask, other` |
| `inci_raw` | `TextField(blank, max_length=5000)`: as printed |
| `inci_list` | `JSONField(list)`: the split names, in order (from `parse.split_label`) |
| `has_inci` | bool, computed on save (`bool(inci_list)`) |
| `source_url` | `URLField(blank)`; `source_kind` choices `brand_site / retailer / label_photo / user_suggestion` |
| `confidence` | choices `high / medium / low` |
| `bd_version` | choices `bd / import / unknown`: the Bangladesh-made or locally sold version, or the imported one |
| `checked_on` | `DateField(null)` |
| `dedupe_key` | `CharField(400, unique, null)`: `norm(brand)|norm(name)|norm(variant)`. Null for the old curated rows |
| `search_text` | `TextField(blank)`: `norm` of brand + name + variant + aliases, set in `save()` and by the importer |
| `is_recommendable` | `BooleanField(default=True)`. The importer sets False |

- `ingredient_key` gets `blank=True` (checker-only rows have none).
- **Callers that must filter `is_recommendable=True`:** `skin/views.py::_attach_product_matches` (line ~71) and `db_access.get_product_db()`. Otherwise imported products would appear as routine suggestions; a test proves they don't.
- `Product` is already a content model: the importer uses `bulk_create` / `bulk_update` and then calls `clear_all_caches()` once.

### 1.4 Suggestion queue (IC-6)
**`ProductSuggestion`** (migration `0029_ic6_suggestions_search`):
- `kind` (`suggest` | `correction`);
- `product` FK, null (for corrections);
- `brand`, `name` `CharField(200)`, `inci_text` `TextField(max_length=5000, blank)`, `note` `CharField(500, blank)`;
- `user` FK, null, SET_NULL;
- `status` (`new / added / duplicate / rejected`, db_index), `created_at`, `reviewed_at`.

No email, phone or free personal fields. Add it to `NOT_CONTENT`. Admin: a list filtered by `status` and an "open as product" action that pre-fills a `Product` add form.

---

## 2. Parser and matcher (IC-3): `app/skin/ingredients/`
A package of pure modules (no models, no settings): `__init__.py`, `parse.py`, `match.py`, `verdict.py`, `wording.py`. `service.py` is the only module that touches `db_access` or the cache.

### 2.1 `parse.py`
`norm(name) -> str`:
- NFKC; casefold;
- `–`, `—` and `‐` become `-`; curly quotes become straight ones;
- Bangla digits become ASCII;
- collapse whitespace; strip `.*†‡` and spaces at the ends.

`split_label(text) -> {"items": [{"raw", "forms", "position", "strength", "may_contain"}], "truncated", "count"}`, in this order:
1. Cap: `MAX_INCI_CHARS = 5000`, `MAX_TOKENS = 300`, `MAX_TOKEN_CHARS = 100` (the TR-1 limits; anything cut sets `truncated`).
2. Drop a leading label word within the first 40 characters: `ingredients`, `inci`, `composition`, `contains`, `উপাদান`, `উপকরণ`, followed by `:`, `-` or `/`.
3. Drop footnote lines: a line starting with `*` or `†` ("*organic").
4. **"May contain":** split once on `may contain`, `+/-`, `[+/-`, `(+/-)` or `±`. Everything after it gets `may_contain=True`.
5. **Separators:** `,` unless between digits (`1,2-hexanediol`), `;`, newline, `•`, `·`, `|`, full-width `，`, and the danda `।`.
6. **Strengths:** `\d{1,4}([.,]\d{1,3})? ?%` is removed and kept as `strength` (display only).
7. **Brackets** `()` and `[]`: `forms = [outer, inner…, both joined]`, the TR-1 `_forms()` rule. "Water (Aqua)" is one item with two forms. An unbalanced bracket is dropped.
8. **Slashes:** the whole token is tried first ("caprylic/capric triglyceride"). If it doesn't match, each slash part becomes another *form* of the same item (Aqua/Water/Eau is one position).
9. **CI numbers:** `\bc\.?\s?i\.?\s?(\d{5})\b` becomes `ci NNNNN`, as its own form.

### 2.2 `match.py`
`match(split, kb) -> profile` (the shape is in §3.1). For each item, try its forms in order:
1. **exact:** `kb["names"][form]` (canonical INCI names and every `IngredientAlias.norm`);
2. **family rule:** the TR-1 substring families move here unchanged (`retin` → retinol, `trifarotene` → retinol, `salicyl` → salicylic_acid except `benzyl salicylate` and the UV-filter salicylates, `arbutin`, `tranexam`, prefix `ceramide`, contains `peptide`). That way the pregnancy floor is never under-applied;
3. **fuzzy** (typos), stdlib `difflib`. `rapidfuzz` is not in `requirements.txt`; don't add it.
   - Only forms of 6 or more characters, and at most 40 fuzzy attempts per list.
   - Candidates come from `kb["buckets"][(form[0], len(form) // 4)]` plus the neighbouring length bucket (about 50 names), via `difflib.get_close_matches(form, candidates, n=1, cutoff=FUZZY_CUTOFF)`.
   - `FUZZY_CUTOFF = 0.88` (**PROVISIONAL**, tune on the corpus).
   - A fuzzy hit is `how="fuzzy"` and the page shows "read as X".

Two further rules:
- **Safety scan on the whole text,** independent of splitting: `rx_terms_in(text)`, plus a word-boundary regex built from active `SafetySubstance.term`s (`kb["safety_pattern"]`, compiled once per content version). A banned or restricted word inside an unknown token ("mercurous chloride 2%") is still found. Fuzzy hits count for safety only at cutoff ≥ 0.92, and their finding says "looks like" (`possible=True`).
- **Unknown:** an item no form matched (and not `is_base`) goes to `unknown` (raw text, cut to 80 characters).

The order is the list order. Duplicate keys keep their first position.

### 2.3 Profile cache (`service.py`)
- **Catalogue product:** `versioned_key(f"ic_profile:{product.pk}")` via `content_get` / `content_set`.
  - Every save of `Product`, `Ingredient`, `IngredientAlias`, `IngredientFlag`, `SafetySubstance` or `BannedProduct` bumps the content version (ARC-1), so profiles go stale with no extra code.
  - The importer warms nothing. The first view computes the profile.
- **Pasted list:** `versioned_key("ic_paste:" + sha256(norm(text))[:32])`. These are cached in the shared cache only (`cache.set`, 1 hour), not in the local per-process memo. Nothing personal is stored; a pasted list is not personal data.
- **The knowledge base:** `db_access.get_ingredient_kb()` returns `{"names": {norm: key}, "rows": {key: {...flags, family_key, targets, labels}}, "buckets": {...}, "safety": [...], "banned_products": {norm: row}}` under `versioned_key("ingredient_kb_v1")`.
  - It is roughly 300–500 KB, larger than ARCHITECTURE §3's "about 100 KB of content".
  - `content_get` unpickles from the local memo on every call. If that costs more than 5 ms, add a module-level memo keyed by `content_version()` (no pickle).
  - The compiled regex is built in `service.py`, never pickled.

---

## 3. Verdict engine (IC-4): `skin/ingredients/verdict.py`, pure

### 3.1 Inputs
**`profile`** (from `match.py`):
- `items`: `[{raw, key|None, family|None, position, weight, how, may_contain}]`;
- `keys`: family keys in order;
- `flags`: `{flag: [ingredient keys]}`;
- `safety`: `[{level, term, raw, rx_only, pregnancy_unsafe, source_name, source_url, source_date, possible}]`;
- `unknown`, `count`, `truncated`, `has_list`;
- `product`: `{category, name_norm}` or None;
- `banned_product`: a row or None.

**`user`** (or None): built by `service.checker_user(result, raw_input)` from the engine result, the same facts `trend_views.trend_user()` builds today. That function moves into `service.py`, and `trend_user` calls it.
- `skin_type` ← `result["skin_type"]`;
- `concerns` ← `result["top_concerns"]`;
- `pregnant` ← `result["pregnancy_filter"]`;
- `reactive` ← `result["reactive_filter"]` or a raw `reaction` in `REACTIVE_REACTIONS`;
- `sensitive` ← `_user_is_sensitivity_restricted(result)` (moves next to it);
- `red_flag` ← `result["red_flag"]`;
- `phased` ← `result["phased_reason"]`;
- `am`, `pm` ← `recommendation["morning_keys"]` and `["night_keys"]`. For a phased plan, the union over `recommendation["phases"][*]`.

**`tables`:** `ingredient_db` (the 18 routine rows) and `unsafe_keys` (`pregnancy_unsafe_keys()`), passed in as TR-1 does.

### 3.2 Position weight
- `weight = 1.0` for positions 1–5, `0.7` for 6–10, `0.4` for 11 and after.
- After the "1 % line" the weight is `0.2`. The line is the first of `phenoxyethanol` (EU Annex V maximum 1 %), `parfum`/`fragrance` or `ethylhexylglycerin` (**PROVISIONAL** heuristic).
- `may_contain` items weigh `0.1`.

Weight affects only "how it helps", duplicates and drying alcohol. **Safety and pregnancy ignore weight:** any amount counts.

### 3.3 Safety level (everyone)
The headline is the worst level found.

| Level | Rule |
|---|---|
| 🔴 `banned` | `banned_product` is set (the checked product's name or alias matches a `BannedProduct.norm`), **or** a safety hit with `level="banned"` |
| 🟠 `restricted` | a safety hit with `level="restricted"` (rx list, hydroquinone, steroids, Annex III items we list as restricted) |
| 🟡 `good_to_know` | any of: pregnancy-unsafe item; `reactive_irritant`; `eu_fragrance_allergen`; `fragrance`; `essential_oil`; `exfoliant`; `strong_active`; `eu_strength_limit` |
| `none` | nothing above, `has_list` is True, and `unknown` is empty → "No banned or restricted ingredients found." |
| `partial` | as `none`, but some names were not recognised → "No banned or restricted ingredients found in the names we recognised (N not recognised)." |
| `no_list` | `has_list` is False → the "no ingredient list" warning. When `category in {whitening_cream, beauty_cream}`, or the name matches `WHITENING_WORDS` (whitening, fairness, fair, beauty cream, glow cream, ফর্সা, ফেয়ারনেস), it gets the stronger `no_list_whitening` text. Never "No banned … found". |

Every 🟡 finding says who it matters for. Every 🔴/🟠 finding carries `source_name`, `source_url` and `source_date`.

### 3.4 Personal verdict (only with a saved skin profile)
Precedence: **Not for you > Use with care > Not needed > Good fit.** Every rule adds a reason `{level, code, text, args}`, and the verdict is the highest level with a reason. Codes are stable strings for tests.

**Not for you:**
- `N1 banned`: safety level 🔴.
- `N2 medicine_only`: safety level 🟠. "Use only with a doctor's advice." This replaces TR-1's `NEVER_NAMES` rule.
- `N3 red_flag`: `user.red_flag`. Text: "see a dermatologist first", with a link to `doctor_list`.
- `N4 pregnancy`: `user.pregnant` and any pregnancy-unsafe item (§1.1 rule, including rx `pregnancy_unsafe`).
- `N5 reactive_strong`: `user.reactive` and (`exfoliant` or `strong_active` or the `retinol` family). Keeps S8-11 C15.
- `N6 phased`: `user.phased` and a strong active (`phase_min > 1` or `STRONG_DEFAULT`, or exfoliant). Keeps the TR-1 barrier and concern-conflict texts.

**Use with care:**
- `C1 pregnancy_ask`: pregnant and `pregnancy_ask_doctor` or `essential_oil`.
- `C2 fragrance_sensitive`: (sensitive or reactive) and (`fragrance`, `eu_fragrance_allergen`, `essential_oil` or `reactive_irritant`).
- `C3 strong_for_sensitive`: sensitive and a routine-family key with `sensitivity_safe=False`.
- `C4 drying_alcohol`: a `drying_alcohol` item with weight ≥ 0.7, and (Dry or sensitive). TR-1 ignored position; reason noted for the corpus.
- `C5 may_clog`: a `may_clog_pores` item with weight ≥ 0.7, and (acne or comedones in concerns, or Oily). **PROVISIONAL.**
- `C6 clash` (§3.5).
- `C7 double_strong`: a strong active already in the routine (retinoid twice, two exfoliants). "Don't double up."
- `C8 unchecked`: unknown names or truncated. "Cannot call it a good fit" (TR-1 H1).
- `C9 pregnant_unchecked`: pregnant and unknowns and no N reason (TR-1 rule).
- `C10 no_list`: no ingredient list.

**Not needed:**
- `D1 duplicate`: every active family in the product with weight ≥ 0.4 (not in `NO_DOUBLING_NEEDED`, not strong) is already in `am ∪ pm`, **and** it adds no concern target the routine lacks. Text: "You already have niacinamide in your routine (%(step)s)."
  - TR-1 returned "Use with care" for any double; the strong-active doubles stay care (C7), and the gentle ones become Not needed. The corpus reason is "IC-4 owner spec: duplicates = do I need it".

**Good fit:** no reasons above.
- The `good` list: for each family key with weight ≥ 0.4 whose `targets ∩ concerns` is non-empty, "It has %(name)s, often used for %(concerns)s". Weight 0.2 adds "(low in the list)".
- `uv_filter` adds the TR-1 SPF line.
- Empty `good` adds the neutral line `nothing_targeted`.

### 3.5 Clashes (AM/PM aware; only well-evidenced pairs)
| Pair | Evidence | Message |
|---|---|---|
| retinoid × exfoliating acid (AHA/BHA/PHA) | Irritation when layered; dermatologists advise alternate nights (RS-20 §5 sources; [GoodRx](https://www.goodrx.com/health-topic/dermatology/can-you-use-salicylic-acid-with-retinol)) | "Use them on different nights." |
| benzoyl peroxide × tretinoin-type retinoid | BP plus light degrades tretinoin; adapalene is stable ([Martin et al. 1998, PubMed 9990414](https://pubmed.ncbi.nlm.nih.gov/9990414/)) | "Use them at different times of day." |
| vitamin C × retinoid, vitamin C × AHA/BHA | Kept from TR-1 `CLASHES` and S8-11 C9 (vitamin C in the morning). **PROVISIONAL:** weak evidence (irritation, pH), so the dermatologist confirms | "Your routine has X at night: use this in the morning." |

- **Not flagged:** niacinamide × vitamin C (an outdated myth); peptides × acids.
- **Rule:** if the product brings A and the routine has B in slot S, then:
  - when A's `Ingredient.time` allows the other slot, the message names the slot to use ("use it in the morning");
  - otherwise it is "different days/times".

### 3.6 Output
```
{"safety": {"level", "findings": [{level, code, text, args, source_name, source_url, source_date, possible}], "label_note": true},
 "personal": null | {"verdict": "not_for_you|use_with_care|not_needed|good_fit", "reasons": [...], "good": [...]},
 "ingredients": [{raw, key, how, position, weight, flags, may_contain}],   # the explanations are joined in by service.py
 "unknown": [...], "truncated": bool, "count": int}
```
Texts are `gettext_noop` msgids with named args, the TR-1 convention. `service.render()` translates them; list args holding concern keys become `skin_label()`.

### 3.7 Replacing the Sprint 6 trends verdict
- **`skin/trends.py`:** delete `parse_inci`, `verdict` and the name sets (they move to the KB data and `match.py`). Keep `item_fits` and the `GOOD`, `CARE`, `NOT_FOR_YOU` constants (re-exported from `verdict.py`, plus `NOT_NEEDED`).
- **`skin/trend_views.py`:**
  - `check()` calls `service.check_profile(profile, user)`;
  - `item_parsed()` becomes `service.profile_for_text(item.inci_text, extra_keys=item.as_dict()["keys"])`;
  - `picks_for()` skips `not_for_you` **and** `not_needed`;
  - `trend_user()` delegates to `service.checker_user`.
- **`api/views.py::TrendCheckView`:** imports from `service` instead of `skin.trends`. Same body and response keys, plus `safety`.
- `VERDICT_LABELS` gains "Not needed".
- **`skin/tests/test_tr1.py`:** keep every expectation that still holds. Each change (hydroquinone non-pregnant care → Not for you; gentle doubles → Not needed; drying alcohol position) gets a written reason in the test and in the corpus `changed` field.

---

## 4. Wording (EN msgids; Bangla drafted later via `engine_msgids.py` and `locale/bn`)
| Key | English |
|---|---|
| `label_note` | We judge only what's printed on the label. |
| `none_found` | No banned or restricted ingredients found. |
| `partial` | No banned or restricted ingredients found in the names we recognised. We could not read %(count)s. |
| `no_list` | We have no ingredient list for this product, so we can't check it. Look for the list on the pack. |
| `no_list_whitening` | This looks like a whitening or beauty cream with no ingredient list. BSTI has found mercury in creams like this, and mercury is never printed on the label. Don't use a cream whose ingredients you can't see. |
| `banned_product` | BSTI named this product on %(date)s for %(reason)s. Source: %(source)s. |
| `banned_substance` | It contains %(name)s, which is on the %(list)s. |
| `restricted_rx` | It contains %(name)s, a medicine in Bangladesh. Use it only with a doctor's advice. |
| `possible` | We think this says %(name)s ("%(raw)s"). Check the label. |
| `gtk_pregnancy` | %(names)s: this app never suggests it during pregnancy or breastfeeding. Matters if you are pregnant. |
| `gtk_reactive` | %(names)s can sting or redden skin that reacts easily. |
| `gtk_allergen` | %(names)s can cause allergy in some people; the EU requires it to be named on the label. |
| `gtk_fragrance` | It has added fragrance (the exact mix isn't listed). |
| `gtk_exfoliant` | %(names)s exfoliates (removes dead skin). Use sunscreen by day. |
| `gtk_strength` | %(names)s is limited in strength in the EU; the strength isn't on this label. |
| `ing_unknown` | We don't know this name yet. |
| `ing_fuzzy` | Read as %(name)s. |
| `verdict_*` | Good fit / Not needed / Use with care / Not for you |
| `n_*`, `c_*` | The TR-1 texts, reused word for word where the rule is unchanged |
| `d_duplicate` | You already have %(names)s in your routine (%(slot)s). You don't need another. |
| `c_clash_slot` | Your routine has %(other)s at %(slot)s. Use this one at %(other_slot)s. |
| `nothing_targeted` | It doesn't have an ingredient aimed at your top concerns, and nothing in it conflicts with your result. |
| `report_mistake` | Is something wrong here? Tell us. |
| `source_footer` | Ingredient names and functions: European Commission CosIng database (no legal value). Plain explanations are ours. |

Banned words in any text: safe, toxic, chemical-free, clean, dirty, non-toxic (RS-20 §4). A test greps the msgids and the BN `.po` for them (BN: নিরাপদ, বিষাক্ত).

---

## 5. Search (IC-6)
- **Migration `0029`:**
  - `TrigramExtension()` (`django.contrib.postgres.operations`). pg_trgm is a trusted extension since PG 13, so the DB owner can create it; Render Postgres supports it;
  - `GinIndex(fields=["search_text"], name="product_search_trgm", opclasses=["gin_trgm_ops"])`;
  - the same index on `IngredientAlias.norm`.
  - Add `"django.contrib.postgres"` to `DJANGO_APPS`.
- **Query** (`service.search_products(q)`):
  - `q` = `norm(q)`, capped at 80 characters; fewer than 2 characters → no query;
  - Postgres: `annotate(sim=TrigramWordSimilarity(q, "search_text")).filter(Q(sim__gte=0.3) | Q(search_text__icontains=q), is_active=True).order_by("-sim", "brand", "name")[:20]`;
  - also run the query against `BannedProduct.norm` (exact or trigram ≥ 0.5), so a banned cream is found even when it is not in the catalogue. Its page shows 🔴 with the BSTI source and no ingredient list.
- **Bangla:** pg_trgm only builds trigrams from characters the DB locale counts as letters. With the alpine image's locale, Bengali may give no trigrams (**PROVISIONAL**, check on CI Postgres). If `q` has Bengali code points (U+0980–U+09FF), use `icontains` on `search_text` (which holds the Bangla aliases) plus an exact alias match. Banglish is ordinary Latin text, so trigram matching works.
- **Fallback when `connection.vendor != "postgresql"`:** `icontains` on `search_text`, then ranked with `difflib.SequenceMatcher` in Python over at most 200 rows. Tests and CI use Postgres 16 (`core/settings.py` hard-codes the postgresql engine; `ci.yml` runs `postgres:16`). The fallback only exists so the code never crashes elsewhere, and it gets one unit test with `connection.vendor` patched. `CreateExtension` already skips non-Postgres backends.
- **Not found:** "We don't have this product yet. Paste its ingredient list, or suggest it." Both links are always shown under the results.
- **Cache:** results `versioned_key("ic_search:" + sha1(q))`, 10 minutes.

---

## 6. Routes, API, caching and performance (IC-7)
**Web** (`skin/urls.py`). Search, product, paste and ingredient pages are open to everyone. The personal verdict appears only when signed in with a saved profile; otherwise a "take the quiz" prompt.

| URL | name | |
|---|---|---|
| `/skin/check/` | `ingredient_search` | search box + results (GET `q`) |
| `/skin/check/p/<int:pk>/` | `product_check` | product page: safety, personal verdict, every ingredient explained |
| `/skin/check/paste/` | `ingredient_paste` | GET form, POST check (5000 characters; CSRF) |
| `/skin/check/i/<slug:key>/` | `ingredient_detail` | one ingredient: function, plain text, flags with sources |
| `/skin/check/suggest/` | `product_suggest` | login required; the `?product=<pk>` form becomes a correction |
| `/skin/trends/check/` | `trend_check` (kept) | same engine |

**API** (`api/urls.py`, `api/ingredient_views.py`, the doctor/fashion split pattern, `extend_schema` on each):

| URL | name | auth / throttle scope |
|---|---|---|
| `GET products/search/?q=` | `api_product_search` | AllowAny, `ic_search` 120/hour |
| `GET products/<int:pk>/check/` | `api_product_check` | AllowAny (personal only with a token), `ic_check` 60/hour |
| `POST ingredients/check/` `{"inci": str, "name": str?}` | `api_ingredient_check` | AllowAny, `ic_check` |
| `GET ingredients/<slug:key>/` | `api_ingredient_detail` | AllowAny |
| `POST products/suggest/` | `api_product_suggest` | IsAuthenticated, `ic_suggest` 10/day (**PROVISIONAL**) |
| `POST trends/check/` | `api_trend_check` (kept) | unchanged |

- **Web throttle:** `rate_allowed()` (skin/throttles.py), keyed per user or per IP for anonymous visitors.
- **Language:** `Accept-Language` / `?lang=bn`, as the other endpoints.
- **Logging:** `record("ic_check")` counts only; never log the list or the verdict.
- **HTTP caching:** responses with a personal verdict get `Cache-Control: no-store`. Anonymous product pages get `private, max-age=300`.

**Performance targets:**
- `verdict()` takes under **50 ms per product**, with parse + match + verdict on a 60-ingredient list with a warm KB. The pure part targets < 10 ms.
- **Measured by** `skin.tests.test_ic_perf`:
  - builds the KB from the fixtures;
  - runs the 100+ corpus labels 5 times with `time.perf_counter()`;
  - asserts p95 < 50 ms and prints the median.
  - Fuzzy matching is the risk; the 40-attempt cap and the buckets bound it.
- **Query budgets** (`assertNumQueries`, warm content cache): product page ≤ 8, search ≤ 3, paste ≤ 5, API product check ≤ 6. These fit ARCHITECTURE §2 (p95 page < 200 ms, API < 300 ms).
- **Locust:** add `/skin/check/?q=` and the product page to the perf profile's task set.

---

## 7. Test plan
**Corpus:** `app/skin/tests/fixtures/ingredient_corpus.json`, run by `skin.tests.test_ingredient_corpus`. It is diagnostic like the engine corpus: triage failures, never "fix to green".
- **Format:** `{"id": "IC-001", "category", "intent", "label": "<raw text>" | null, "product": {"name", "category"} | null, "user": null | {skin_type, concerns, pregnant, reactive, sensitive, red_flag, phased, am, pm}, "expected": {"safety_level", "findings_include": [codes], "verdict", "reasons_include": [codes], "reasons_exclude": [codes], "keys_in_order": [...], "unknown_count", "no_list"}, "notes", "changed": [{"date", "reason"}]}`.
- **Rule:** only the expected keys that are present are checked.

**Categories (at least 100 cases):**
| Category | Min |
|---|---|
| A. Tricky labels: brackets, slashes, "may contain", CI numbers, percentages, line breaks, "Ingredients:" prefix, danda, full-width commas, footnotes, 1,2-hexanediol | 20 |
| B. Typos and aliases: fuzzy hits and misses, Bangla/Banglish names, marketing names (Vitamin B3), unknown words listed | 12 |
| C. Banned: mercury compounds (named, inside a token, misspelt), BSTI product names and aliases, a banned product with no list | 10 |
| D. Restricted / medicine-only: every rx family (steroid, hydroquinone, tretinoin, antibiotics), oral tranexamic acid versus a 3 % serum, adapalene not flagged | 10 |
| E. Pregnancy: the floor families, with the floor proved when DB flags are deleted; ask-doctor items; unknowns while pregnant | 12 |
| F. Reactive / sensitive: acids, retinoids, fragrance allergens, essential oils, drying alcohol by position | 10 |
| G. Duplicates and Not needed: gentle doubles → Not needed, strong doubles → care, a product adding a new target is not "Not needed" | 8 |
| H. Clashes: each pair in §3.5 by AM/PM slot; niacinamide + vitamin C **not** flagged | 8 |
| I. Position weighting: an active after the 1 % line, may_contain colours, top-5 targets | 6 |
| J. No list / whitening wording; none vs partial headline | 6 |
| K. Red flag, phased plans (barrier, concern conflict), no profile (safety only) | 6 |
| L. TR-1 carry-over: the old test_tr1 cases with the same or a reasoned expectation | 10 |

**Other tests:**
- `test_ic_models`: alias uniqueness; the rx floor ↔ `SafetySubstance` drift; `get_ingredient_db()` still returns exactly the 18 routine keys; `is_recommendable=False` products never reach `_attach_product_matches`.
- `test_ic_parse` (pure): `SimpleTestCase`.
- `test_ic_import`: the made-up fixture CSV only; dedupe; `unknown-ingredients.md` written; the whitening-without-list flag; a bad row stops all.
- `test_ic_search`: trigram, Banglish, Bangla icontains, banned-only product, and the fallback with the vendor patched.
- `test_ic_views` / `api.tests.test_ic_api`: anonymous versus profile; throttles; `no-store`; query budgets; the CSRF paste.
- `test_ic_wording`: forbidden words in EN msgids and BN `.po`; `label_note` on every result.
- e2e (phone size): search → product → verdict; paste → result; not found → suggest.

---

## 8. Open questions (PROVISIONAL defaults in place)
1. `FUZZY_CUTOFF` 0.88, and 0.92 for safety "looks like" hits: tune on the corpus.
2. The 1 % line heuristic (phenoxyethanol, parfum, ethylhexylglycerin) and the weights 1.0 / 0.7 / 0.4 / 0.2 / 0.1.
3. Keep `may_clog_pores` (C5) at all? The dermatologist decides (RS-20 §1.1).
4. The vitamin C clash pairs (kept from TR-1 and S8-11 C9 for continuity; weak evidence).
5. Suggestions from signed-in users only, 10 a day.
6. Whether pg_trgm makes trigrams from Bengali in the production locale. If not, the icontains path is the only Bangla search.
7. CosIng reuse under Decision 2011/833/EU, with the attribution footer (RS-20 §2.1); 🟨 lawyer check, with the wording review.
8. Annex II/III entry numbers on the seed rows: filled from CosIng at import, and checked by hand.
9. A product found only on the BSTI list (not in the catalogue) shows a 🔴 page: the owner confirms that the wording names BSTI and the notice date only.
10. Phased users: we use the union of all phases' keys for duplicates and clashes; a later-phase active could say "Not needed" too early.

---

## Data refresh, 12 Dec 2026 (IC-8: 1,005 products in 14 groups)

Folded from the IC-8 spec written by the review chat on 12 Dec 2026 (it lived in `docs/data/incoming/`, excluded from
git, until this item). The spec's text is kept here; "Built" notes say what the code does.

### What arrived
`docs/data/skincare-products-2026-12-11.csv` was replaced by the new file (same name, same 15 columns), and
`docs/data/SOURCES.md` by the new sources note.
- 1,005 rows, 0 bad rows, 0 duplicate brand + name + variant keys, 0 bad prices.
- A superset of the 371-row file: all 371 rows present, 8 updated (Daraz cross-check on 6, one confidence high → medium
  with a note, one list's last sentence).
- 409 with a list, 596 without; 126 rows say `FLAG:`.
- 6 lists contain zero-width or non-breaking spaces (B3 handles them), 1 uses full-width commas.
- 5 brands appear in two spellings (Medicube/MEDICUBE, Ribana/RIBANA, NIOR/Nior, BioAqua/Bioaqua, Palmer's/PALMER'S). Left
  as printed; search is case-insensitive.

Sprint 9's importer rejected the file: 470 of 1,005 rows failed `category` (11 new group names), and the import is all
or nothing.

### Categories as data (owner decision D1)
Fashion AI is a one-stop lifestyle app, so the checker covers every personal-care and cosmetic product, not only face
skincare. A `ProductCategory` table replaces the hard-coded `CATEGORIES` / `PRODUCT_CATEGORIES` / `LEAVE_ON_CATEGORIES`
/ `CATEGORY_NAMES` / `WHITENING_CATEGORIES`, so a new research group is a row, not a code change.

| Research group | App category | Application | Personal verdict |
|---|---|---|---|
| face wash, cleanser | `cleanser` | rinse-off | yes |
| moisturiser, body lotion, night cream | `moisturiser` | leave-on | yes |
| fairness/whitening/beauty cream | `whitening_cream` | leave-on | yes |
| face mask | `mask` | either | yes |
| sunscreen, serum, toner | as before | leave-on | yes |
| lip care | `lip_care` (new) | leave-on | no |
| baby skincare | `baby` (new, under 3) | leave-on | no |
| hair oil, hair serum | `hair` (new) | leave-on | no |
| makeup base: … (any `makeup base:` prefix) | `makeup` (new) | leave-on | no |

Built:
- `ProductCategory` (key, `name_en`, `name_bn`, `application`, `personal_verdict`, `under_3`, `whitening`,
  `research_groups`), in the admin. The seed is `app/skin/ingredient_data/categories.py`, frozen in migration 0035 and
  loaded by `load_initial_data` (missing rows only, so admin edits are kept). `soap`, `other` and `beauty_cream` stay as
  rows (Sprint 9 rows and tests name them); `other` keeps its Sprint 9 behaviour (either, personal verdict on).
- A research group name that ends in `*` matches as a prefix (`makeup base:*`). A category key is always accepted.
  An unknown group is an import error that says to add it to a category's research groups in the admin.
- `whitening` is a column too (it replaces `WHITENING_CATEGORIES`).
- `Product.category` is a foreign key to the category's key (`product.category_id` is the key): migrations 0036 (new
  column), 0037 (copy the text; reversible), 0038 (drop the text column, rename).
- The pure modules (`importer.py`, `verdict.py`, `parse.py`, `match.py`) never import models: `service.tables()` and
  `product_import` pass the rows in from `db_access.get_product_categories()` (cached per content version; saving a
  category or a rule bumps the version).
- A category with no personal verdict shows "Personal fit is worked out for face skincare only." instead of the verdict
  or the quiz prompt. A children's (`under_3`) product with a list also shows "Checked against the EU rules for children
  under 3." English and Bangla (Bangla PROVISIONAL, `docs/review/bangla-review.md`).

### Bugs (tests first: `skin.tests.test_ic8`)
- **B6: a list that starts with `*` disappeared.** `split_label` dropped every line starting with `*`/`†`/`‡` as a
  footnote, so a one-line list whose first name carries an organic marker read as no list (real case: *Cos De Baha
  Niacinamide Facial Toner (NT), 200ml*). Built: a marked line is a footnote only if it is not the first non-empty line
  and has no list separator. That list now reads 13 names; `"Water, Glycerin\n*organic"` still drops the footnote.
- **B7: the US drug-facts layout.** `Active Ingredient(s) … Purpose … Inactive Ingredients:` was read as one long first
  name (Porcelana Day and Night: hydroquinone caught only by the whole-text scan, octyl methoxycinnamate and Water lost;
  Neutrogena Ultra Sheer Dry-Touch SPF 45: `Avobenzone 3% (sunscreen)Homosalate 10% …` ran together). Built: the text is
  split at the two headings; in the active part each `Name N%` is a name with its strength, and the purpose words
  ("Purpose", "Skin Lightener", "Sun Screen", "(sunscreen)", "U.S.P.", "...") are dropped. Without an "Inactive" heading
  the text is read as printed (we can't tell where the actives end). Porcelana Day reads hydroquinone 2% (restricted, from
  the list) and octyl methoxycinnamate 2.5% (a UV filter), then Water; Neutrogena SPF 45 reads five UV filters with their
  strengths.
- **W1: `WHITENING_WORDS`** gains "lightening" and "lightener" (Kozicare Skin Lightening Cream, Lilac 3X Spot Lightener,
  the two Porcelana creams).

### Safety content (clinical: data migration + `load_initial_data`; healthcare-reviewer)
Children's rules, keyed on `ProductCategory.under_3`, in a `ChildSafetyRule` table (code, terms, reason EN/BN, source,
date, Annex reference; admin-editable). Each shows as a good-to-know note "<names>: <reason>" with its source. Wording
PROVISIONAL for the reviewer; Annex references PROVISIONAL until checked against CosIng.

| Rule | Reason (EN) | Source |
|---|---|---|
| propylparaben, butylparaben and their sodium salts | in the EU, leave-on products for children under three that contain it must say 'Do not use on the nappy area', and nappy-area leave-on products may not contain it. | EU Regulation 1004/2014 (Annex V entry 12a), https://eur-lex.europa.eu/eli/reg/2014/1004/oj, 18 Sep 2014 |
| salicylic acid and its salts | in the EU, it must not be used in products for children under three, except shampoos. | EU Regulation 2019/1966 (Annex III entry 98; Annex V entry 3), https://eur-lex.europa.eu/eli/reg/2019/1966/oj, 27 Nov 2019 (the regulation's date; PROVISIONAL) |
| iodopropynyl butylcarbamate | in the EU, it must not be used in products for children under three, except bath products, shower gels and shampoo. | EU Regulation 1223/2009 (Annex V entry 56), https://eur-lex.europa.eu/eli/reg/2009/1223/oj, 30 Nov 2009 |

- Pasted lists have no category, so these rules apply only to catalogue products and to a paste the user marks "for a
  baby" (one optional box on the paste page; `for_baby: true` in `POST /api/v1/ingredients/check/`). A baby paste has no
  personal verdict either (the quiz is about the user's own face).
- The notes are good-to-know, not restricted: the rules carry exceptions (shampoos, bath products) that the category
  "baby skincare" can't tell apart. The reviewer may raise them for leave-on baby products (PROVISIONAL).
- Salt and name matching is by the printed name or the ingredient's INCI name: an ester such as butyloctyl or ethylhexyl
  salicylate is not salicylic acid for this rule.
- Real cases: Johnson's 24 Hour Moisture Soft Cream 200ml and Johnson's Baby Soothing Naturals Intense Moisture Cream
  100ml (propylparaben). None of the nappy creams in the file contains either paraben. Salicylic acid and IPBC: no real
  case; fixture tests.
- Addendum §3 sources checked (12 Dec 2026): EU 2016/1198 bans MI in leave-on products from 12 Feb 2017; EU 1003/2014
  limits the MCI/MI mix to rinse-off products (placed on the market from 16 Jul 2015). The seed dates match; the reviewer
  can drop "PROVISIONAL" on these two references (the wording review stands).
- **Not seeded, for the reviewer: triclosan.** The EU allows it only in a short list of product types (Annex V entry 25,
  tightened by EU 2024/996 for products placed on the market from 31 Dec 2024). 7 lists here: 5 cleansers, Innsaei
  Hyaluronic Sunscreen 50ml (leave-on) and Aarong Earth Aloe Vera Face Mask 200ml. The reviewer confirms the allowed
  product types before any seed.
- Checked, no rule: CI 60725 and CI 61565 in two Swiss Beauty lip balms are allowed in all cosmetics (Annex IV column 1).
- No brand matching: BSTI's 2022 notice named "Chinese Dr Rashel Night Cream". The two Dr. Rashel night creams in this
  file are different products: no banned-product finding; they get the no-list whitening warning.

### Import numbers (dev database, 12 Dec 2026)
`import_products docs/data/skincare-products-2026-12-11.csv`: "Imported 1005 product(s): 634 new, 371 updated; 409 with a
list, 596 without (126 flagged whitening/beauty), 7942 of 9328 listed names recognised, 880 unknown name(s)." The
safety counts come from running the checker on every product.

| Check | Expected | Got |
|---|---|---|
| Products / rejected | 1,005 / 0 | 1,005 / 0 |
| With a list / without | 409 / 596 | 409 / 596; the checker reads all 409 (B6) |
| Flagged in the report (`FLAG:` or whitening) | 126 | 126 |
| Whitening no-list warning (mercury text) | 54 | 54 |
| Banned finding | 25 | 25 (the 21 from Sprint 9 + Superdrug Vitamin E Nourishing Night Cream, Guerniss Alpha-Arbutin Whitening Facial Cream, Missha M Perfect Cover BB Cream SPF 42, Guerniss BB Cream (Shade 20)) |
| Restricted finding | 3 | 3 (Cos De BAHA 2% Hydroquinone Brightening Serum by name; Porcelana Day and Night from the list) |
| Baby paraben note | 2 | 2 (the two Johnson's creams) |
| Unknown names (distinct) | about 880 | 880 (`docs/review/unknown-ingredients.md`) |

The new banned and restricted cases, the two Porcelana creams and the B6/B7 lists are in the IC corpus (IC4-131 to
IC4-138). Imported products are still never routine suggestions, and a CSV row still never overwrites a curated or demo
product (Sprint 9 review H1).

## Batch 2, 12 Dec 2026 (IC-12: 574 personal-care products in 10 groups)

Written 12 Dec 2026 by the review chat. Planned for **Sprint 11**, after Sprint 10's `ProductCategory` table (IC-8), the under-3 rules (IC-8) and N-15/N-16 (IC-8c) are merged. Until then this folder (`docs/data/incoming/`) is excluded from git on the owner's PC. The Sprint 11 run file points here.

### 0. What arrived (checked by the review chat)
- `personalcare-products-2026-12-12.csv`: 574 rows, the same 15 columns as the skincare file, header exact.
  - 0 bad rows, 0 duplicate brand + name + variant keys.
  - 0 bad prices or dates; 0 lists without a URL; 0 rows with neither a list nor `sold_at`.
- 168 with a list, 406 without, 18 `FLAG:`, 105 "medicated claim".
- 37 Square Toiletries brand-page rows have no price (allowed).
- 5 lists use the "Active Ingredient(s):" layout (B7 from Sprint 10 must read them). 3 lists are in Bangla script.
- One brand appears in two spellings (CeraVe/Cerave); leave it as printed.
- **Overlap with the skincare file:** one key, Kodomo Baby Lotion Powder 180ml. The import dedupes on brand + name + variant (later row wins); check which category it ends up with and say so in the report.
- `SOURCES-personalcare-section.md`: append it to `docs/data/SOURCES.md`.

**Today's importer would reject the whole file** (all or nothing):
- 478 rows have a group name with no category;
- one row (Arogga's "Prickly Heat Soap", 75gm) has an empty brand.

### 1. Move the files
1. Move the CSV to `docs/data/personalcare-products-2026-12-12.csv`. It is a separate file, not merged into the skincare one; `import_products docs/data/*.csv` reads both.
2. Append the SOURCES section.
3. Fold this spec into `docs/design/ingredient-checker.md` and remove `docs/data/incoming/`. The `.git/info/exclude` line can stay for future batches.

### 2. New `ProductCategory` rows (data, no code)

| Research group | Category | Application | Personal verdict | Under 3 |
|---|---|---|---|---|
| shampoo | `shampoo` | rinse-off | no | no |
| conditioner | `conditioner` | rinse-off | no | no |
| soap | `soap` | rinse-off | no | no |
| body wash | `body_wash` | rinse-off | no | no |
| hand wash | `hand_wash` | rinse-off | no | no |
| deodorant | `deodorant` | leave-on | no | no |
| talc/prickly heat powder | `powder` | leave-on | no | no |
| (same group, name says baby or kids) | `baby_powder` | leave-on | no | **yes** |
| baby wash/shampoo | `baby_wash` | rinse-off | no | **yes** |
| nappy cream | `nappy_cream` | leave-on, nappy area | no | **yes** |
| shaving | `shaving` | either (foam rinses off, aftershave stays on) | no | no |

**Name rule for baby powders.** In a group with a baby counterpart, a product whose name contains "baby", "kids" or "infant" goes to the baby category. This is the only name-based mapping. Keep the word list in the `ProductCategory` row, not in code. Today it matches 12 baby powders.

**Under-3 rules must respect their exceptions** (Sprint 10 IC-8):
- the salicylic-acid rule excludes shampoos;
- the IPBC rule excludes bath products, shower gels and shampoos;
- so neither fires on `baby_wash` (rinse-off);
- the nappy-area paraben rule applies to `nappy_cream`.

### 3. Importer changes (tests first)
- **Empty brand → "Unbranded"**, with a warning in the import report. Never guess a brand (the skincare file already uses "Unbranded" for such rows).
- **Medicated claim:** `notes` containing "medicated claim: …" → a new `Product.medicated_claim` (the text after the colon, up to the first "." or ";", max 120 characters).

### 4. Checker changes (N-15 / N-16 wording)
- **A medicated product** gets a good-to-know note: "Sold as a medicated product (%(claim)s). Medicines follow different rules from cosmetics: follow the pack, or a doctor's advice if one prescribed it." English + Bangla, healthcare-reviewer.
- **When a medicated product also has a cosmetic finding,** keep the factual EU-cosmetics line and add the medicated note. Real cases: Zelso and Platina shampoos (ketoconazole 2% + zinc pyrithione 1%, named on the pack). They must not read as "a banned product".
- **New under-3 rule, talc** (EU Annex III entry 59): talc in a powdery product for children under 3 → good-to-know "In the EU, talc powders for children under 3 must say 'Keep powder away from children's nose and mouth'." Source: EU Regulation 1223/2009 Annex III entry 59 (as amended), with its date. Real case: Meril Baby Powder 100 gm (the other 11 baby powders have no list).
- **Questions for the healthcare-reviewer** (don't seed until answered):
  - Are ketoconazole 2% shampoos/soaps and permethrin soaps prescription-only in Bangladesh? Today they are not on the restricted list, so they get only the medicated note.
  - Coal tar in 2 products (the EU bans coal tars in cosmetics; these are sold as medicated).
  - Boric acid in 3 shaving products.
  - DMDM hydantoin in Woman's World No Tear Baby Shampoo (formaldehyde releaser; the EU requires a label warning above a threshold, no ban).
- **Already right, no change:**
  - triclosan in 5 hand washes (the EU allows it in hand soaps);
  - MI/MCI in 20 rinse-off products (allowed rinse-off);
  - aluminium salts in 10 deodorants.

### 5. Expected numbers
Offline run by the review chat with the Sprint 9 checker, using the category application above:

| Check | Expected |
|---|---|
| Products from this file / rejected | 574 / 0 |
| Catalogue total with the skincare file | 1,578 (1,005 + 574 − 1 overlap) |
| With a list / without | 168 / 406 |
| Flagged | 18 |
| Medicated notes | 105 |
| "Not allowed in EU cosmetics" findings | **9** products (below) |
| Restricted (prescription) | **0** |
| Talc under-3 note | 1 |
| Unknown names | about 250 distinct (249 offline, before Sprint 10's knowledge additions) |

If a number differs, explain it in the report. Don't change code to hit it.

The 9 findings:
- **Lilial**, all from Shajgoj pages, so the retailer wording "The list on shop.shajgoj.com (checked 2026-12-12) … check the label on your pack" matters:
  - Dove Deeply Nourishing Body Wash 500ml;
  - Dove Go Fresh Pomegranate & Lemon Verbena Deodorant 150ml;
  - Nivea Body Spray Protect & Care 150ml;
  - Dove Invisible Dry Deodorant 150ml (also Lyral);
  - Dove Go Fresh Grapefruit & Lemongrass Anti-Perspirant 150ml.
- **Zinc pyrithione:**
  - Hair Got Right Scalp-Clarifying Anti-Dandruff Shampoo 85ml (list);
  - Zelso Shampoo 75ml and Platina Anti-Dandruff Shampoo 100ml (named on the pack; medicated).
- **Quaternium-15:** Earth Beauty & You Argan Oil + Keratin Hydrasilk Conditioner 350ML (Daraz seller page).

### 6. Corpus and IC-11
- Add the 9 findings, the medicated note (Zelso), the talc note (Meril Baby Powder) and the empty-brand import case to the IC corpus. Existing expectations stay.
- **IC-11** (both-sides content) adds the medicated actives seen here: ketoconazole, permethrin, coal tar, zinc pyrithione, triclosan and salicylic acid in shampoo. Each gets what it does, how fast, side effects and the pregnancy point, with sources.

### As built (Sprint 11)
- **Categories:** the ten rows are seed data (`skin/ingredient_data/categories.py`) and migration skin 0047 adds them to seeded databases. The batch's `soap` group maps to the **existing** IC-8 `soap` row, which keeps its personal verdict (the table above says "no"); changing it would change Sprint 10 results, so it is left for the owner (report, owner list).
- **Name rule:** `ProductCategory.name_words` (`baby_powder`: baby, kids, infant; whole words). `category_lookup` lets a row with name words take a product of a shared group only when the name has one of them.
- **Under-3 rules:** `ChildSafetyRule.categories` limits a rule to categories (talc: `baby_powder` only). The IPBC rule is now leave-on only, so a rinse-off baby wash or shampoo (the EU exception) doesn't get it; 0047 changes the seeded row where it was unchanged. The salicylic-acid rule already skips rinse-off products in its under-3 form; its general good-to-know note on rinse-off products is unchanged and is a question for the healthcare reviewer.
- **Wording (N-15):** the medicated note reads "Sold as a medicated product (%(claim)s). Medicines follow different rules from cosmetics; the pack, or the doctor who prescribed it, gives the directions." The talc note reads "In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'." (no "must" and no "warning", both N-15 words).
- **Importer:** an empty brand imports as "Unbranded" with a warning; `Product.medicated_claim` holds the claim. The healthcare questions above are not seeded.
- **Numbers:** in `docs/reports/sprint-11.md` (IC-12).
