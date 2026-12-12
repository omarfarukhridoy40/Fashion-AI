# Sprint 9 addendum: the real product data (IC-5) and five checker fixes

Written 11 Dec 2026 by Claude (architect/reviewer), after the owner delivered the product research. It applies to the Sprint 9 run that is in progress. Do it **before** IC-6 and IC-7, as part of IC-5 / IC-3. Every rule in `docs/plans/run-sprint-9.md` and `CLAUDE.md` still holds: tests first for bugs, data migrations for content, healthcare-reviewer on flags and wording, and no invented products, URLs or lists.

## 0. What arrived
- `docs/data/skincare-products-2026-12-11.csv`: 371 real products in 7 categories, from 103 brands. 221 rows have an ingredient list; 150 have no list.
- `docs/data/SOURCES.md`: how the data was collected and what each column means. Read it first.
- `docs/data/fashion/` belongs to Sprint 10. The skincare importer must keep reading only `docs/data/*.csv`.

Right now `import_products docs/data/*.csv` treats this file as an L-4 catalogue file, because its header has no `ingredients` column, and stops with "Missing columns". Nothing breaks, but nothing gets loaded either.

## 1. IC-5: make the importer read this file as it is
The research format is the real format, and future research batches will use it too. Don't convert the file; teach the importer.

**Column mapping** (accept both the research names and the current IC-5 names):

| Research column | Product field / rule |
|---|---|
| `brand` | brand |
| `product_name` | name |
| `variant_or_size` | variant (keep the text as printed; dedupe on brand + name + variant as now) |
| `category` | `face wash` → cleanser, `body lotion` → moisturiser; the other five already match |
| `ingredients_exact` | inci_raw (as printed) |
| `ingredients_source_url` | source_url |
| `source_type` | source_kind (empty is allowed when there is no list) |
| `bangladesh_version` | `yes` → bd, `no` → import, `unknown` → unknown |
| `date_collected` | checked_on |
| `confidence` | confidence |
| `made_in` | **new field**, text, may be empty |
| `sold_at` | **new field**, list of shop names (split on `;`) |
| `price_bdt_range` | **new fields** `price_min_bdt` / `price_max_bdt` (a single number = both) |
| `popularity_signal` | **new fields**: the raw text, plus `weekly_sales` parsed from "Shajgoj weekly sales N" (null if absent) |
| `notes` | **new field**, text (admin only) |

**Validation changes**
- `source_url` is required **only when the row has an ingredient list**.
- A row without a list must have a non-empty `sold_at`, which is the evidence that the product exists. **Never fill in a URL.**
- A row counts as "whitening/beauty with no list" when `looks_whitening()` is true **or** its notes contain `FLAG:`. There are 35 such rows; list them in the import report.

**Search**
- Use `weekly_sales` as the tie-breaker in IC-6 search ranking: popular products first when the trigram scores are close.

**Display**
- Show the price range and where it's sold on the product page.
- Imported products stay `is_recommendable=False`, as now.

**Expected result:** 371 products imported, 0 rejected, 150 "no ingredient list" (35 flagged). Report the unknown-ingredient count. Claude's offline run of the current dictionary gives about **84% of 5,252 listed names recognised**.

## 2. Checker bugs found by running the real lists (tests first, `/ecc:orch-fix-defect`)
Claude ran `split_label` and `match_label` with the IC-1/IC-2 seed data over all 221 lists. Each bug below has a real failing input.

**B1 (HIGH): banned terms with a hyphen are never reported**
- **Cause:** `load_safety` stores banned terms with `norm()`, which keeps the hyphen, but `_safety_hits` looks them up with `term_key()`, which turns hyphens into spaces.
- **Effect:** Lyral ("hydroxyisohexyl 3-cyclohexene carboxaldehyde") matches the regex and is then dropped. It is in 4 real products (The Face Shop ×2, Astral ×2).
- **Fix:** one normaliser for storing and looking up terms. Add a test that every BANNED seed term is found in a label that contains it.

**B2 (HIGH): a banned term spelled differently slips past the safety check**
- **Cause:** a banned or restricted substance that the matcher resolves to a known ingredient (exact alias or fuzzy) is no longer "unknown", so the fuzzy safety pass never sees it.
- **Real cases:**
  - "Butylphenylmethylpropional" (Christian Dean sun cream) → matched to Lilial by fuzzy, but no banned finding.
  - "Methylch loroisothiazolinone" (Nior sunscreen) → same.
- **Fix:** after matching, any item whose key (or its INCI name) is a safety term raises that hit. Use `possible=True` when the match was fuzzy.

**B3 (MEDIUM): zero-width characters are not removed**
- **Cause:** `norm()` keeps zero-width characters (U+200B…U+200F, U+FEFF). 6 real lists contain them (e.g. "DMDM ​​Hydantoin"). These names only match through the fuzzy budget, which fails for short names.
- **Fix:** strip Unicode category `Cf` in `norm()`.

**B4 (MEDIUM): the product name is never checked**
- **Case:** "Cos De BAHA 2% Hydroquinone Brightening Serum" has no list, so it shows "no ingredient list", while its own name names a prescription-only substance.
- **Fix:** also run the safety pattern over brand + name + aliases. Word the finding as "The product name mentions hydroquinone…", using the restricted level and the source of the matching term.

**B5 (LOW): blends stay unknown**
- **Cause:** blends joined with `(and)`, `[and]`, ` & ` or a joining " and " stay unknown. Examples:
  - "Benzyl Alcohol (and) Ethylhexylglycerin (and) Tocopherol" (5 lists)
  - "Methylchloroisothiazolinone & Methylisothiazolinone" (5)
  - "Propyl Paraben and Methyl Paraben" (4)
- **Fix:** split these into separate items, keeping the position of the first one. Don't split " and " inside a known name: try the whole token first.
- **Related cleanup:** drop formula codes from the unknown report. Examples: `[PR-017060]`, `FIL B162919/3`, `(Code F.I.L. D213768/2)`.

## 3. Safety seed additions (data migration + `load_safety` update; healthcare-reviewer)
These substances are in the real data and missing from `BANNED`. The sources were checked on 11 Dec 2026.

- **Isopropylparaben, isobutylparaben, phenylparaben, benzylparaben, pentylparaben:** banned, EU Regulation 358/2014 (Annex II entries 1374–1378), https://eur-lex.europa.eu/eli/reg/2014/358/oj. Found in Nivea Soft Light Moisturising Cream 100 ml (isobutylparaben).
- **4-Methylbenzylidene Camphor (4-MBC):** banned, EU Regulation 2024/996 (Annex II entry 1730, possible endocrine disruptor). EU products containing it could not be placed on the market from 1 May 2025 and must be off the shelves from 1 May 2026. https://eur-lex.europa.eu/eli/reg/2024/996/oj. Found in 4 sunscreens (3W Clinic ×2, Jigott, DABO).
  - In one of them it is split by a comma ("4-Methylbenzylidene, Camphor"). Match "4-methylbenzylidene" on its own too.
- **Methylisothiazolinone, and the MCI/MI mixture, in leave-on products:** the EU bans them in leave-on products and allows them in rinse-off products up to a limit. This needs a **leave-on rule**:
  - The finding applies when the product's category is moisturiser, sunscreen, serum or toner. Cleanser and soap don't count.
  - For a pasted list with no category, give a good-to-know note ("not allowed in EU leave-on products").
  - Real cases: Neutrogena Ultra Sheer Dry Touch Sunblock, Nior Aqua Splash Sunscreen.
  - Healthcare-reviewer to confirm the Annex entries (Regulation 2016/1198 for MI, 1003/2014 for MCI/MI) before seeding. If they can't be confirmed, ship it as PROVISIONAL.

## 4. Wording rule for banned findings on imported lists (healthcare-reviewer)
**The problem:**
- Many imported products have `bd_version=unknown`: the retailer may have copied an old or foreign list.
- Example: UK Superdrug and Boots creams whose Shajgoj lists still show Lilial, which is banned in the UK/EU since 2022. A red "banned" result on a well-known product, based on a stale copy, would be unfair and inaccurate.

**The rule:**
- A substance finding names the **jurisdiction**. Today's text says "banned in cosmetics"; make it "banned in the EU since <date>". Say "banned in Bangladesh" only with a BSTI source.
- For a product whose list came from a retailer, the finding also says where the list came from and when: "The list on Shajgoj (checked 11 Dec 2026) includes Lilial, banned in the EU since March 2022. Check the label on your pack: newer packs may differ."
- Keep the BANNED level. Run the personal verdict text ("Don't use it") past the healthcare-reviewer for **EU-only** bans on rinse-off products. Recommendation: "We'd choose another product", plus the pack-check line.

**After this addendum, 21 of the 221 products with a list get a banned finding:**
- 19 from the substance list: Lilial 12 (with B2), Lyral 4, 4-MBC 4, isobutylparaben 1. Two products have two hits each.
- 2 more from the MI leave-on rule.

## Done when
- [ ] The research file imports with 0 problems, in a dry run and then for real. The numbers are in the Sprint 9 report: products, with list, no list, flagged, and unknown names.
- [ ] B1–B5 each have a failing test first, then the fix. The checker corpus gets one case per bug, built from the real rows above.
- [ ] The new safety rows are seeded by a data migration and by `load_initial_data` (a fresh database and a migrated one end the same). Each row has its source and date.
- [ ] The wording change is reviewed (healthcare-reviewer) and translated (bn).
- [ ] Nothing invented: no URLs, products, lists or prices that aren't in the file.
