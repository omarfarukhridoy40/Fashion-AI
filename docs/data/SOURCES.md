# docs/data: where the product data comes from

## skincare-products-2026-12-11.csv

Bangladesh skincare and cosmetics ingredient database. Collected on 11 Dec 2026 by a separate Claude research chat for the owner. It holds facts only (names, sizes, prices, ingredient lists). No descriptions, reviews or photos were copied.

- **Contents:** 1,005 product variants (one row per size or shade) in 14 groups. 409 of them have an ingredient list.
- **History:** the first delivery had 371 products in 7 groups. This file replaces it. All 371 rows are still here; 8 of them were updated when Daraz was cross-checked (shops and sales figures added on 6, one confidence lowered with a note, one list's trailing sentence changed).
- **Batch files:** the research chat also delivered 12 batch files (batch_01 … batch_12). They are earlier snapshots of the same rows (14 rows were updated after them), so they are not stored here. Loading both would import every product twice.

| Research group | Rows | With a list |
|---|---|---|
| moisturiser | 130 | 51 |
| baby skincare | 102 | 31 |
| sunscreen | 94 | 60 |
| face wash | 82 | 44 |
| body lotion | 75 | 15 |
| serum | 72 | 34 |
| hair oil | 64 | 12 |
| fairness/whitening/beauty cream | 54 | 15 |
| face mask | 52 | 16 |
| lip care | 45 | 18 |
| toner | 44 | 21 |
| cleanser | 38 | 30 |
| makeup base: foundation / compact / primer / BB/CC cream | 100 | 42 |
| night cream | 28 | 15 |
| hair serum | 25 | 5 |

Kids and tinted sunscreens are filed under `sunscreen` (the notes say so).

### How products were chosen
- **Batches 1–10:** Shajgoj category listings ranked by Shajgoj's own sales data (weekly sales figure, "Top Selling" tag, category rank). Makeup-base groups use Shajgoj's default listing order (first 2–4 pages), which tracks popularity.
- **Batch 11:** Daraz bestsellers (category pages sorted by popularity) that Shajgoj does not sell.
- **Batch 12:** Shajgoj Top Selling items not yet covered, plus Beauty Booth "Best Selling" skincare not sold on Shajgoj.
- A check against Shajgoj's Top Selling list found every in-scope item with weekly sales of 3 or more already in the file.

### Columns
- **`ingredients_exact`:** copied character for character from the source page and checksum-verified against the page text.
  - Typos, odd spacing, full-width commas, formula codes (e.g. "FIL B162919/3", "[PR-017060]") and invisible characters are kept as printed.
  - When a page had a "Key Ingredients" blurb plus a full list, only the full list was copied. Key-ingredient-only text, ingredient/benefit tables and descriptive prose were never stored.
  - A few lists were cut where non-ingredient text starts (usage directions, "Caution", label claims); each cut is noted.
  - Shade variants that share one list carry the identical list (verified per shade).
  - Three lists use the US "drug facts" layout ("Active Ingredients … Purpose … Inactive Ingredients:").
- **`source_type`:**
  - `retailer` = a retailer product page (Shajgoj; Daraz seller listings for batch 11)
  - `brand_site` = the brand's official page
  - empty = no list was found
- **`bangladesh_version`:**
  - `yes` = made in Bangladesh, a Bangladeshi brand, or an explicit BD variant
  - `unknown` = imported or not stated
  - `no` = known non-BD version
- **`confidence`:**
  - `high` = a complete-looking INCI list from a clear page
  - `medium` = complete, but with trade or common names, typos, or a Daraz seller listing
  - `low` = partial, garbled, or no list found
- **`popularity_signal`:** Shajgoj weekly sales, Top Selling tag, rank and rating; Daraz units sold and ratings where seen; Beauty Booth "Best Selling" page; "listed on N sites" counts the shops in `sold_at`.
- **`sold_at`:** the shops where the same product and size were seen during collection. This is not a full availability check.
- **`price_bdt_range`:** low to high of the sale and regular price on the collection date (Beauty Booth rows: listed price only). A single number means both prices were the same.
- **`notes`:** every row without a list says so (596 rows). Products sold with whitening, fairness, brightening or beauty claims and no list carry `FLAG:` (126 rows).

### Sites and rules
- **Lazz Pharma:** not used. Its robots.txt blocks ClaudeBot and reserves AI use.
- **Daraz:** its robots.txt disallows /catalog/ (search), so only category, brand and product pages were used.
- **Beauty Booth and Arogga:** product pages generally show no full ingredient list; used for `sold_at` and popularity only.
- **Kablewala:** unreachable. **Chaldal:** page loads timed out; not covered. **Shwapno:** category URLs not found; not covered.
- Pages were visited one at a time in a normal browser session. There was no bulk crawling.

### Known gaps
- Mass Bangladeshi brands whose packs print a list but whose web pages do not (Glow & Lovely, Pond's BD, Parachute, Meril, Kumarika, Vaseline lotions) have no list yet; a pack-photo pass would fill most of them.
- Golden Pearl, Faiza, Tibet, Olay and Lakmé creams were not found on the reachable shops' listing pages.

## fashion/ (Sprint 10, not read by the skincare importer)
- `fashion/fashion-shops.csv`: 26 shops, brands, tailors and markets.
- `fashion/fashion-item-prices.csv`: 64 rows of budget / mid / premium BDT ranges (collected 11 Dec 2026).
- FA-13 imports both with `load_fashion_prices` from dated copies in `app/fashion/data/` (the container sees only `./app`). These files stay the source of truth: update them first, then add a new dated copy.
