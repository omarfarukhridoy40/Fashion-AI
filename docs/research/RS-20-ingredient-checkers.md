# RS-20: Ingredient checkers (research for Sprint 9, IC-0a)

**Status:** desk research, 11 December 2026. Every source below was accessed on 11 Dec 2026. Anything marked **PROVISIONAL** is weakly sourced or a judgement call, and needs the owner (and, for clinical points, the dermatologist) to check it before launch. This is not legal advice.

The build note that follows from this is `docs/design/ingredient-checker.md`.

## 1. Global apps

| App | What it shows | How it scores | Criticism | What we copy |
|---|---|---|---|---|
| **Yuka** | Scan or search; a product score out of 100 and a coloured dot per ingredient. | Four risk levels per ingredient (green, yellow, orange, red) for endocrine disruption, cancer, allergy, irritation and pollution. **The worst ingredient caps the score**: one red ingredient keeps it under 25/100, one orange under 50 ([Yuka help: cosmetic evaluation](https://help.yuka.io/l/en/article/2t20ixn5y5-evualuation-cosmetic-products), [Yuka help: ingredient classes](https://help.yuka.io/l/en/article/vt1zfwxjxb-classification-cosmetic-ingredients)). | Yuka says it applies the precautionary principle even where regulators accept an ingredient at permitted levels ([Beauty Independent](https://www.beautyindependent.com/yuka-beauty-industry-insiders-question-product-ratings/)). Industry and some writers call this "ingredient anxiety" ([Marie Claire UK](https://www.marieclaire.co.uk/beauty/skincare/beauty-scanning-apps)). **Legal:** French courts found Yuka liable for disparagement and misleading practice over its **food** (charcuterie, nitrites) entries in 2021; it later won on appeal in at least one case ([Next.ink](https://next.ink/brief-article/lapplication-yuka-condamnee-pour-pratique-commerciale-deloyale-et-trompeuse/), [Réussir](https://www.reussir.fr/nitrites-yuka-gagne-une-troisieme-fois-en-appel)). We found **no cosmetics case**. | The "worst finding decides the headline" rule, but only for **regulatory** facts (banned, restricted), never for hazard opinions. |
| **INCIDecoder** | Paste or photo a list; each ingredient with its function and a plain explanation; "skim through" view; highlights key actives ([INCIDecoder](https://incidecoder.com/comedogenic-rating)). | No product score. Shows comedogenic and irritancy numbers with a warning that they are rough. | Reproduces comedogenic ratings (see §1.1). | **Plain, function-first explanations**; the order of the list kept; "what it does" before "is it bad". |
| **EWG Skin Deep** | A 1–10 hazard score per ingredient and product, with a "data availability" level. | Hazard-based, weighted by evidence; EWG publishes the method and says brands cannot pay for a better score ([EWG response](https://oembed.ewg.org/news-insights/news/2022/04/addressing-misinformation-internet-about-ewgs-ratings-systems)). | **Hazard, not exposure**: scores lean on high-dose and animal data ([CEI](https://cei.org/?p=65820)); similar ingredients get very different scores and some rest on little data ([Chemists Corner](https://chemistscorner.com/?p=16379)); stale formulations in the database ([Research Square preprint](https://researchsquare.com/article/rs-917383/v1)). Much of the criticism is industry-aligned. | Show **how much we know** (our "not recognised" list), never a number. |
| **SkinSort** | Product pages, ingredient checker, routine builder, dupes, "pore clogging" and "fungal acne" checkers. | No single safety score; tags (e.g. fragrance-free, contains acids). Routine conflict details appear to be a paid feature (one user comment; **PROVISIONAL**) ([SkinSort routine page](https://skinsort.com/routine/ela7vno)). | Pore-clogging lists inherit the comedogenic-rating problem; its own blog explains the limits ([SkinSort blog](https://skinsort.com/blog/comedogenic-irritancy-ratings-explained)). | **Routine-clash and duplicate checks**; product tags. |
| **CosDNA** | One of the oldest databases; per-ingredient function, acne (comedogenic) and irritancy numbers, a safety column ([Healthline overview](https://www.healthline.com/health/skin/skincare-ingredient-checker)). | Numeric 0–5 ratings per ingredient. | Same comedogenic problem; dated sources. | Nothing beyond the function field. |
| **Think Dirty** | A "Dirty Meter" 0 (clean) to 10 (dirty) per product ([App Store](https://apps.apple.com/app/id687176839)). | Carcinogenicity, developmental toxicity, allergy. Marks many perfumes "dirty" because fragrance is undisclosed. | Monetises "clean" brand sales; criticised for greenwashing and fear-based labels ([Dazed](https://www.dazeddigital.com/beauty/article/46890/1/product-ingredients-apps-think-dirty-greenwashing-clean-parabens-hormones-talc)). | Nothing; we avoid "clean/dirty" language entirely. |
| **COSMILE Europe** | ~30,000 ingredients in 14 languages, launched by Cosmetics Europe on 16 Feb 2023; search by INCI or common name; an app (Nov 2023) to track ingredients you are allergic to ([Cosmetics Europe](https://cosmeticseurope.eu/?p=589), [CosmeticsDesign](https://www.cosmeticsdesign-europe.com/Article/2023/02/21/Cosmetics-Europe-launches-COSMILE-Europe-database-for-information-on-30-000-ingredients-in-14-languages)). | No score; functions come from CosIng ([cosmileeurope.eu](https://cosmileeurope.eu/)). | Industry-run, so seen as favourable to industry. | **Multilingual plain descriptions** and an allergy watch-list idea (later, not now: no extra user questions). |

### 1.1 Comedogenic ratings: we don't use them
- They come from the 1970s–80s rabbit-ear model (Kligman, Fulton). The model gives many false positives, and reviewers found strikingly contradictory results, with Fulton's lists as the most extreme ([J. Soc. Cosmet. Chem. via SCC library](https://library.scconline.org/v047n01/40), [Lab Muffin](https://labmuffin.com/fact-check-how-to-use-comedogenicity-ratings/)).
- A 1989 consensus called it a screening tool that cannot mimic human acne ([SCC library](https://library.scconline.org/v040n06/13)).
- The owner's run file already says **no comedogenic ratings**. The existing Sprint 6 `PORE_CLOGGING` set in `skin/trends.py` is a small, named list ("an oil or butter that can clog pores"), not a rating. **PROVISIONAL:** keep it as a 🟡 note for acne-prone users only, worded "may", and let the dermatologist decide whether to drop it.

### 1.2 The lessons
1. **Regulation, not hazard.** Our red and orange levels come only from published lists (EU, BSTI, Minamata, our prescription list). We never score "toxicity".
2. **The worst regulatory finding sets the headline** (Yuka's rule, applied only to facts).
3. **Explain every ingredient** by function, in plain words (INCIDecoder, COSMILE).
4. **Personal fit and routine clashes** are the real value for our users (SkinSort), and we already know their routine.
5. **Say what we could not check.** A list we only partly read is never "Good fit" (already the TR-1 rule).

## 2. Data sources

### 2.1 EU CosIng
- The Commission's database of cosmetic substances: INCI names, functions, Annex entries and SCCS opinions ([European Commission, CosIng](https://single-market-economy.ec.europa.eu/sectors/cosmetics/cosmetic-ingredient-database_en)).
- **It is "a non-legally binding information database" and "has informative purpose and no legal value".** Being listed does not mean an ingredient is approved; only Regulation 1223/2009 and its Annexes decide that (same page).
- **Reuse:** Commission documents are reusable under Decision 2011/833/EU, without individual application, as long as the source is acknowledged and the meaning is not distorted; it excludes logos and trademarks ([EUR-Lex 2011/833/EU](https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng)). The CosIng page itself shows no separate reuse notice. **PROVISIONAL:** we treat CosIng under 2011/833/EU, i.e.:
  - we may copy INCI names, functions and Annex references;
  - every row we take carries `source = "EU CosIng"` and the CosIng URL;
  - the ingredient page footer says: "Ingredient names and functions: European Commission, CosIng database. CosIng has no legal value; we may have shortened the text.";
  - our plain-language text is our own, not a copy of CosIng descriptions;
  - no EU logo.
- The INCI list behind CosIng and COSMILE comes from the US Personal Care Products Council. We copy **names and functions only**, not PCPC monographs.

### 2.2 EU Cosmetics Regulation 1223/2009
- **Annex II:** substances prohibited in cosmetics. **Annex III:** substances allowed only within limits (concentration, product type, label warnings). Both are in CosIng.
- **Annex entry numbers:** look up the entries for mercury compounds, corticosteroids, retinoic acid (tretinoin) and hydroquinone in CosIng at import time and store the entry number with each row. We do not quote entry numbers here because we have not checked them one by one (**PROVISIONAL**).
- **Recent Annex III changes** (Reg. (EU) 2024/996, OJ 4 Apr 2024): limits on vitamin A (retinol, retinyl acetate, retinyl palmitate), alpha-arbutin (2 % face cream), arbutin (7 % face cream) and kojic acid (1 %) ([EUR-Lex 2024/996](https://eur-lex.europa.eu/eli/reg/2024/996), [UL summary](https://UL.COM/news/eu-updates-annexes-ii-iii-v-and-vi-cosmetics-regulation)). The summaries disagree on the dates; the EUR-Lex text decides. These are EU limits on strength. We can't see strength on most labels, so these become 🟡 "good to know" notes, not 🟠.

### 2.3 Fragrance allergens
- The EU required 24–26 fragrance allergens to be named on the label above 0.001 % (leave-on). **Reg. (EU) 2023/1545** extends this to 80+ substances ([EUR-Lex 2023/1545](https://eur-lex.europa.eu/eli/reg/2023/1545), [European Commission page](https://single-market-economy.ec.europa.eu/sectors/cosmetics/cosmetic-products-specific-topics/fragrance-allergens-labelling_en)).
- New products must comply from **31 July 2026**; older products may be sold until **31 July 2028** ([HPRA](https://www.hpra.ie/regulation/cosmetics/labelling-and-claims/cosmetic-products-labelling/labelling-of-cosmetic-fragrance-allergens)).
- Use: the `eu_fragrance_allergen` flag, source "Reg. (EC) 1223/2009 Annex III as amended by Reg. (EU) 2023/1545". "Parfum/Fragrance" itself is flagged as undisclosed fragrance, not as an allergen.

### 2.4 Mercury: Minamata Convention
- Annex A of the Convention phased out mercury-added cosmetics (including skin-lightening creams and soaps) by **2020**. COP-5 removed the old 1 ppm threshold, so **no mercury may be added at all**; trace contamination is not covered ([Minamata: mercury in cosmetics](https://minamataconvention.org/en/topics/mercury-cosmetics), [amendments](https://minamataconvention.org/amendments)).
- **Bangladesh** ratified on 18 April 2023; in force for Bangladesh from 17 July 2023 ([Dhaka Tribune](https://www.dhakatribune.com/bangladesh/foreign-affairs/309366/bangladesh-becomes-party-to-minamata-convention-on), [Minamata parties](https://minamataconvention.org/parties)). In Sept 2025 Bangladesh asked to extend some Annex A exemptions ([COP-6 INF44](https://minamataconvention.org/sites/default/files/documents/information_document/UNEP-MC-COP6-INF44-Extension-exemption-Bangladesh_English.pdf)). **PROVISIONAL:** whether that request covers cosmetics; we assume not, and it doesn't change our rule (mercury = 🔴).

## 3. Bangladesh context

### 3.1 BSTI actions on whitening creams
- **13 July 2022:** BSTI banned import, sale and marketing of **17 whitening creams** for mercury (40–222 ppm against a 1 ppm limit); two of them, Aneeza Gold Whitening Cream (30.25 ppm) and Gold Whitening Cream (8.20 ppm), also for hydroquinone (limit "under 5 ppm" as reported). The report's lead pairs both substances for all 17, but its product figures give hydroquinone for those two only (checked 13 Dec 2026). The list as published: Goree Whitening Cream, Chandni Whitening Cream, New Face Whitening Cream, Due Cream, Golden Pearl Cream, Faiza Cream, Noor Herbal Beauty Cream, Noor Herbal Gold Cream, White Pearl plus Whitening Cream, Pax Whitening Cream, Fresh and White Whitening Cream, Face lift Whitening Cream, Face fresh Whitening Cream, Chinese Dr Rashel (Night) Cream, 4k Plus Whitening Cream, Aneeza Gold Whitening Cream, Gold Whitening Cream. Fourteen were reported as Pakistani ([TBS News, 13 Jul 2022](https://www.tbsnews.net/bangladesh/bangladesh-bans-17-pakistani-face-creams-dangerous-levels-mercury-457510)).
- **4 August 2026:** BSTI warned the public not to buy, sell or use **8 whitening creams** with mercury of 44.7–123.4 ppm against the 1 ppm limit of **BDS 1382**: Chandni Whitening Cream, New Face Beauty Cream, Navia Beauty Cream, Navia Whitening Cream, Noor Whitening Cream, Dew Beauty Cream, Goree Beauty Cream, Natural Pearl Screen Cream. BSTI said they are **not legally imported** and arrive in luggage or other illegal channels ([UNB, 4 Aug 2026](https://unb.com.bd/category/Bangladesh/bsti-finds-dangerously-high-mercury-levels-in-eight-skin-whitening-creams-warns-consumers/192341); also [Financial Express](https://thefinancialexpress.com.bd/national/bsti-finds-dangerously-high-mercury-in-8-whitening-creams)).
- **19 June 2025:** an ESDO / EEB study found mercury above 1 ppm in **22 of 26** skin-lightening creams bought in Bangladesh; three of them were already banned by BSTI and still on sale in shops and online ([TBS News, 19 Jun 2025](https://www.tbsnews.net/bangladesh/health/study-finds-alarming-mercury-levels-popular-skin-creams-sold-bangladesh-1169246)). ESDO is an NGO, not a regulator: **we name a product as banned only when BSTI says so**, not from this study.
- **Mercury is never printed on these labels**, so an ingredient check alone can't catch it. That is why the BSTI product-name list matters more than the ingredient list for this category ([Personal Care Insights](https://www.personalcareinsights.com/news/mercury-cosmetics-bangladesh-crisis.html)).

### 3.2 Counterfeits and unlabelled products
- Mobile courts regularly seize fake branded cosmetics, many with **no manufacturing date, expiry date or price** (Bangshal, Dhaka, Feb 2025) ([UNB](https://unb.com.bd/category/Bangladesh/fake-cosmetics-seized-at-old-dhaka/153839)); fake Garnier, Pond's and Dabur sold with fake logos and without BSTI approval, beside a banned "4K Plus" cream (Chattogram) ([TBS News](https://www.tbsnews.net/bangladesh/crime/fake-cosmetics-renowned-brands-seized-ctg-1-held-681862)); refilled foreign bottles at Chawkbazar ([Dhaka Tribune](https://www.dhakatribune.com/bangladesh/court/222381/fake-cosmetics-worth-3.5c-seized-at-chawkbazar-5)).
- Some traders print **counterfeit BSTI stickers and holograms** ([UNB](https://www.unb.com.bd/category/special/dhaka-emerges-as-a-hub-for-counterfeit-products/154534)). So a BSTI mark on a pack is not proof, and we never say "BSTI approved" from what a user tells us.
- **PROVISIONAL:** BSTI's mandatory-certification list covers some cosmetics (e.g. skin creams). We did not find the current list online and don't claim which products need a BSTI licence.

### 3.3 What this means for us
- The **product we show** may not be the product the user holds (fakes, refills, different country versions). Hence "we judge only what's printed on the label" and a `bd_version` field.
- A **whitening or beauty cream with no ingredient list** is the highest-risk pattern in Bangladesh. It gets its own warning, not a neutral "unknown".

## 4. Wording rules (fair and legally safer)
1. **Never** "safe", "toxic", "chemical-free", "clean", "dirty", "non-toxic", "poison" or a numeric hazard score. In Bangla, never নিরাপদ (safe) or বিষাক্ত (toxic) as a verdict.
2. When nothing is found: **"No banned or restricted ingredients found."** Always followed by: **"We judge only what's printed on the label."**
3. Every 🔴/🟠 finding **names the list and links the source**: "On the EU list of substances banned in cosmetics (Regulation 1223/2009, Annex II)", "Named by BSTI on 4 Aug 2026 for mercury above the BDS 1382 limit".
4. A product is called banned **only** when a BSTI notice (or a news report quoting one) names it. Our engine says "**contains** an ingredient on the EU banned list", never "this product is banned", for ingredient hits.
5. **No brand disparagement:** no rankings, no "worse than", no comparison with competitors, no adjectives about the brand. The verdict is about fit for this user.
6. Describe ingredients by **function**, factually ("a humectant: holds water in the skin"). No claims that a product treats, cures or fixes anything (TR-1 rule); "often used for" is the strongest phrase.
7. For 🟡 flags, say who it matters for: "Matters if you are pregnant", "Matters if your skin reacts easily".
8. Fragrance allergens: "**can** cause allergy in some people; the EU requires it to be named on the label", not "allergen" as a verdict.
9. Hedge what we can't see: strength, pH, fakes. "Strength isn't on the label."
10. A correction route on every product page ("Is this wrong? Tell us"), into the same admin queue as suggestions. **PROVISIONAL:** this is the main legal mitigation; the owner's lawyer should read the result page before launch (add to `LAUNCH_CHECKLIST.md`).

## 5. Recommendations
1. Build **one engine** with three regulatory levels (🔴 banned, 🟠 restricted or medicine-only, 🟡 good to know) and a separate personal verdict. Replace the Sprint 6 TR-1 verdict with it.
2. Ingredient knowledge from **CosIng names and functions**, with our own plain text EN + BN, flags each with a source. No comedogenic or hazard scores.
3. Safety lists in the database, admin-editable, each row with source URL and date: EU Annex II subset, mercury compounds, the S8-6 prescription list (one list), BSTI-named products.
4. A **"no ingredient list"** warning that is stronger for whitening/beauty creams.
5. Seed the BSTI list only from the two notices above (25 names, some repeated across notices), linking each row to its notice. Re-check BSTI news monthly (owner task).
6. Show "not recognised" names openly; never "Good fit" with unknowns.
7. Lawyer review of the result-page wording before the market launch (🟨 owner).

## Open questions for the owner
1. 🟨 Lawyer review of the wording and of naming BSTI-listed products (the names come straight from BSTI notices).
2. Keep or drop the small "may clog pores" note (dermatologist).
3. Which EU Annex III restrictions (retinol, arbutin, kojic acid strengths) to show as 🟡 notes, given labels rarely state strength.
4. Whether to ask BSTI for its current banned-product list directly (a letter), instead of relying on news.
