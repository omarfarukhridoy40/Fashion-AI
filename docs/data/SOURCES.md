# docs/data: where the product data comes from

## skincare-products-2026-12-11.csv

Bangladesh skincare and cosmetics ingredient database. Collected on 11 Dec 2026 by a separate Claude research chat for the owner. It holds facts only (names, sizes, prices, ingredient lists). No descriptions, reviews or photos were copied.

- **Contents:** 371 products in 7 categories: face wash, cleanser, moisturiser, body lotion, sunscreen, serum, toner. 221 of them have an ingredient list.
- **Per-category files:** the research chat also delivered one file per category. Those four files are exactly this one split up, so they are not stored here. Loading both would import every product twice.

### How products were chosen
The popularity ranking comes mainly from Shajgoj's own sales data: the weekly sales figure, the "Top Selling" tag and the category rank on each listing. It was cross-checked against Daraz "units sold" counts and against presence on Arogga, Beauty Booth and Chaldal listing pages.

### Columns
- **`ingredients_exact`:** copied character for character from the source page. The lists were extracted programmatically, and each one was checksum-verified against the page text after saving.
  - Typos, odd spacing, formula codes (e.g. "FIL B162919/3", "[PR-017060]") and invisible characters are kept as printed.
  - When a page had a "Key Ingredients" marketing blurb plus a full list, only the full list was copied.
- **`source_type`:**
  - `retailer` = a Bangladeshi retailer's product page
  - `brand_site` = the brand's official page
  - `label_photo` = transcribed from a pack photo
- **`bangladesh_version`:**
  - `yes` = made in Bangladesh, a Bangladeshi brand, or an explicit "BD variant"
  - `unknown` = an imported product where the retailer may have copied an international list
  - `no` = the list is known to come from a non-Bangladesh version
- **`confidence`:**
  - `high` = a complete-looking INCI list from a clear source page
  - `medium` = complete, but uses trade names, abbreviations or typos, or an unusual order
  - `low` = partial, garbled or merged, or no list found
- **`popularity_signal`:**
  - "bestseller" = Shajgoj's Top Selling tag
  - weekly sales and rank are Shajgoj figures
  - "top-rated" = a Shajgoj rating of 4.0 or more
  - the Daraz sold count is given where the product matched a Daraz listing
  - "listed on N sites" counts the shops in `sold_at`
- **`sold_at`:** the shops where the same product and size were seen on a category listing page during collection. This is not a full availability check.
- **`price_bdt_range`:** the Shajgoj sale price to the regular price on the collection date. A single number means both prices were the same.
- **Rows with no ingredient list** (150): they have no source URL and no source type. Their notes say "NO INGREDIENT LIST FOUND", and 35 also say "FLAG: sold with whitening/brightening/beauty claim and no ingredient list".

### Sites and rules
- **Lazz Pharma:** not used. Its robots.txt blocks ClaudeBot and reserves AI use.
- **Kablewala:** the site could not be reached.
- **Chaldal:** intermittent 502 errors, so it is only partly covered.
- **Shwapno:** its robots.txt allows category pages, but it is not covered yet.
- Pages were visited one at a time in a normal browser session. There was no bulk crawling.

## fashion/ (Sprint 10, not read by the skincare importer)
- `fashion/fashion-shops.csv`: 26 shops, brands, tailors and markets.
- `fashion/fashion-item-prices.csv`: 64 rows of budget / mid / premium BDT ranges (collected 11 Dec 2026).
