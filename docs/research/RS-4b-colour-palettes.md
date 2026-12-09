# RS-4b: Colour palettes from skin tone

Research task RS-4b, the colour part of RS-4 (`docs/MASTER_PLAN.md` §7, Sprint 4), input to the Fashion pillar's palette rules.
Written 10 December 2026. Research only: no code was changed.

**How to read the confidence labels.** High = a primary or peer-reviewed source states it directly. Medium = a secondary summary or abstract states it, and I could not read the full text (several NCBI/PMC pages blocked automated access again). Low = a single non-peer-reviewed source, a fashion convention, or my own inference. **UNVERIFIED** = I could not find a source. **PROVISIONAL** = a number or rule we can ship as editable content, but that must be checked against our own users.

**Framing rule for all copy.** Every skin depth is described as a starting point for "colours that suit you". Nothing in the app says or implies that lighter is better. No colour is sold as making skin "look fairer" or "brighter". Use "flatters", "sits well with", "use with care", never "avoid because it makes you look dark".

---

## 1. Summary

- **Most colour advice is convention, not evidence.** There is very little research on clothing colour and skin. The best study (St Andrews, 2021) used 12 photos of white women. A 1990 study found people agreed with "expert" seasonal picks in 5 of 6 photo sets, but also that different colour systems contradict each other. Nothing tests seasonal or undertone systems on South Asian skin. Our palettes are a curated convention, and the app must say so lightly ("style suggestions").
- **Depth:** use 5 bands (light, wheatish, medium, tan, deep), anchored to the **Monk Skin Tone (MST) scale** for swatches and to **ITA°** for any camera maths. Fitzpatrick is a sun-burn scale and should not be used for colour.
- **Camera prefill:** the app has cheek L* but no b*, so it **cannot compute ITA**. L* alone can only give a rough depth guess. I give PROVISIONAL L* cut-offs derived from ITA with an assumed b*. Phone auto-exposure and white balance make these rough. Prefill only; the user always confirms.
- **Do not use a\* for undertone.** a* is mostly redness from blood (flushing, acne, irritation). Warmth sits mainly in b* (yellowness), which we don't have.
- **Undertone:** no home test has been validated. Use two quick swatch questions (white vs off-white cloth, gold vs silver) with a "not sure" option. Split or unsure answers → neutral. Offer warm / neutral / cool. Fold olive into neutral for v1.
- **Palettes:** 15 rows (5 depths × 3 undertones) in §5, each with 6–10 best colours, 3–5 neutrals and 3–5 use-with-care colours, all with hex values.
- **Cultural colours matter more than undertone for occasions.** White and black are mourning colours; red is the bride's colour; yellow is for gaye holud; red-and-white is Pohela Boishakh. These rules override the personal palette (§6).

---

## 2. Skin depth scales

| Finding | Source | Confidence |
|---|---|---|
| Fitzpatrick types I–VI were built to predict sunburn and tanning, not colour. They correlate poorly with measured colour (ITA) and fit darker and South Asian skin badly; most South Asians land in IV–V. | [Ware et al. 2020, Cutis](https://mdedge.com/content/racial-limitations-fitzpatrick-skin-type), [ITA vs Fitzpatrick, PubMed 34796498](https://pubmed.ncbi.nlm.nih.gov/34796498/), RS-11 §3.4 | High |
| The Monk Skin Tone scale has 10 tones, was developed by Ellis Monk with Google, is open (CC BY 4.0), and was designed to be easy to apply by eye. Google warns against equating tones with race. Hex values: MST-1 `#f6ede4`, 2 `#f3e7db`, 3 `#f7ead0`, 4 `#eadaba`, 5 `#d7bd96`, 6 `#a07e56`, 7 `#825c43`, 8 `#604134`, 9 `#3a312a`, 10 `#292420`. | [Wikipedia, Monk Skin Tone Scale](https://en.wikipedia.org/wiki/Monk_Skin_Tone_Scale), [Google blog](https://blog.google/products/search/monk-skin-tone-scale/) | Medium (hex values from Wikipedia; the official site did not render for me) |
| ITA° = arctan((L* − 50) / b*) × 180/π. Common 6-band scheme: very light > 55°, light 41–55°, intermediate 28–41°, tan 10–28°, brown −30 to 10°, dark < −30°. There is no consensus on the cut-offs. | [Kinyanjui et al., arXiv 1910.13268](https://arxiv.org/pdf/1910.13268), [arXiv 2504.04494](https://arxiv.org/html/2504.04494v2) | Medium |
| A 2025 study (789 people) found published ITA "dark" cut-offs are too light; about half its dark group had ITA < −50°. | [BJD 2025, summary via WUSTL profile](https://profiles.wustl.edu/en/publications/comparison-of-methods-for-characterizing-skin-pigment-diversity-i/) | Medium |
| ITA measures lightness and yellowness. It describes tone, not undertone. a* is redness (mainly haemoglobin). | [Cutaneous colorimetry, J Invest Dermatol, PubMed 31864431](https://pubmed.ncbi.nlm.nih.gov/31864431/) | High |
| Indian adults (Delhi, n = 714, upper arm, DSM II meter): L* range 25.0–51.6, mean 38.7. This is much darker than L* values from facial spectrophotometer studies, which shows L* depends heavily on site and instrument. | [J Indian Acad Forensic Med 2024](https://indianjournals.com/article/jiafm-46-1-019) | Medium |
| Indian malar (cheek) skin has been measured with ITA and CIELAB to build 24 shade tabs; the abstract numbers look garbled and I could not check the full text. | [J Indian Prosthodont Soc 2024, PMC10231713](https://pmc.ncbi.nlm.nih.gov/articles/PMC10231713) | Low |
| Phone cameras record in device-specific RGB. Without a colour chart, CIELAB from a phone is not standardised. Angle changes L*, a* and b*; distance changes L*. | [Canine teledermoscopy, PMC7662536](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7662536/), [Smartphone colorimetry review, PMC10304433](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10304433/), [arXiv 2512.21988](https://arxiv.org/pdf/2512.21988) | Medium |
| No study I found measures how phone **auto** exposure and **auto** white balance shift skin L*. Auto exposure tends to pull faces toward mid-grey (my inference), which squeezes light and deep skin toward the middle bands. | none | UNVERIFIED |

**Takeaway.** Use MST swatches in the picker (they are open and built for this). Use ITA bands only to explain the L* prefill. Split the wide ITA "brown" band in two, because most of our users sit in it.

### 2.1 How the L* prefill cut-offs were derived (PROVISIONAL)

We have L*, not b*. Rearranging ITA: **L* = 50 + b* × tan(ITA)**. I assumed **b\* = 17**, a typical value for brown facial skin (Low confidence, my inference from the colorimetry literature; real values vary roughly 12–25). That gives:

| ITA boundary | L* at b* = 17 |
|---|---|
| 41° | 64.8 |
| 28° | 59.0 |
| 10° | 53.0 |
| −10° | 47.0 |

Rules for the code (pure Python, `fashion/logic`-style, no model imports):

1. Prefill only when the Skin analysis stored a cheek L* from a photo that passed its own quality checks. Otherwise no prefill.
2. Map L* to a band with the table in §3 (lower bound inclusive). Store the cut-offs as data, not constants, so they can be tuned.
3. Show it as "Our guess from your photo: Medium. Tap your shade to change it." Never lock it. The user's tap always wins and is what we store.
4. Log pairs of (camera L*, confirmed band) with consent. After enough pairs, refit the cut-offs on our own users. This matters more than any number here.
5. Never prefill undertone from a*.

---

## 3. `depth_bands`

| depth_key | label | monk_scale_range | ita_range | cheek_l_star_prefill_range | notes |
|---|---|---|---|---|---|
| light | Light | MST 2–4 | > 41° | ≥ 65 | Swatch `#eadaba` (MST-4). Less common among our users. Some may have cool or neutral undertones. |
| wheatish | Wheatish | MST 4–5 | 28° to 41° | 59 to < 65 | Swatch `#d7bd96` (MST-5). "Wheatish" (gomer rong) is the everyday local word; use it in UI. Do not attach "fair" language. |
| medium | Medium | MST 5–6 | 10° to 28° | 53 to < 59 | Swatch midway, about `#bc9a73` (my blend of MST-5 and 6). Likely the largest group. |
| tan | Tan / brown | MST 6–7 | −10° to 10° | 47 to < 53 | Swatch `#a07e56` (MST-6) or `#825c43` (MST-7). Upper half of the ITA "brown" band. Call it "brown" or "tan"; both are neutral words. |
| deep | Deep | MST 8–10 | < −10° | < 47 | Swatch `#604134` (MST-8). Includes ITA "dark" (< −30°). Published dark cut-offs are too light, so keep this band open-ended. |

All L* ranges are **PROVISIONAL** (§2.1). They assume b* = 17 and a well-exposed cheek. A phone that over-exposes will push users up one band; under-exposure pushes them down. The user always confirms.

---

## 4. Undertone

| Finding | Source | Confidence |
|---|---|---|
| Undertone is usually classed as warm, cool, neutral, plus sometimes olive. It is described as the hue beneath the surface that stays when tone changes. | [ALS Global 2026](https://www.alsglobal.com/en/News-and-publications/2026/06/color-matching-and-skin-undertone), [arXiv 2505.14931](https://arxiv.org/html/2505.14931v1) | Low (industry and preprint) |
| **No peer-reviewed study validates the vein, jewellery or white-cloth tests.** Brand guides say lighting, skin depth and personal judgement all shift the answer. | [Perfect Corp](https://www.perfectcorp.com/business/blog/ai-skincare/undertone-test-skin-analysis), [Undertone Online](https://undertoneonline.com/how-to/test-your-skin-undertone) | Low |
| The vein test is harder on deeper skin, where vein colour is hard to see. Guides suggest looking for a golden or honey cast instead. | [Clarins guide](https://www.clarins.co.uk/beauty-expert-guide-uk/what-is-my-skin-tone.html) | Low |
| When undertone samples (Pantone SkinTone guide) were tested against colour-harmony models, the models matched people's visual judgement only 53% of the time. | [arXiv 2505.14931](https://arxiv.org/html/2505.14931v1) | Low (preprint) |
| Indian style guides say warm is the most common undertone in South Asian skin, with cool present in some Bengali and North and South Indian complexions. | [Aza Fashions](https://www.azafashions.com/blog/warm-skin-tone-fashion-guide-best-ethnic-wear-colours-indian-women/), [Marvelof](https://marvelof.com/fashion/best-colours-for-warm-and-cool-undertones-a-complete-styling-guide) | Low |
| No b*, a* or hue-angle cut-offs for warm, cool or olive exist in the literature I found. | none | UNVERIFIED |

**Home tests, ranked for our users (all Low confidence):**

1. **White vs off-white cloth** (hold a white shirt and a cream or off-white dupatta under the chin in daylight). Easy, works at every depth, uses things every home has. Skin looks better with off-white → warm; with pure white → cool; both fine → neutral.
2. **Gold vs silver jewellery.** Common in Bangladeshi homes. Gold looks better → warm; silver → cool; both → neutral. Weakened by habit: many women wear gold by custom, so "gold suits me" may be familiarity.
3. **Vein colour** (inner wrist, daylight). Green → warm, blue or purple → cool, mixed → neutral. Least useful on tan and deep skin. Offer it as an optional hint only.

**Rule for the code (exact):** ask tests 1 and 2 as SVG illustrations, each with answers `warm`, `cool`, `not_sure`. If both answers are `warm` → warm. Both `cool` → cool. One `warm` or `cool` plus one `not_sure` → that one. Anything else (split or both unsure) → `neutral`. The user can override on the result page.

**Olive:** in my reading it is a greenish-neutral cast common in South Asian skin, but there is no measurable definition. For v1, map olive to `neutral` and give neutral palettes a few earthy greens. PROVISIONAL.

---

## 5. `palettes`

Basis: these are **fashion conventions** (Low confidence), drawn from the style guides in Sources and checked against one rule I added: **no best colour sits close to the band's own skin swatch**, because colours near skin tone blend in and lose contrast. Several South Asian guides warn about browns, beiges and khakis for this reason; others list deep chocolate as flattering, so brown depends on depth ([Tamil Culture](https://tamilculture.com/the-best-colors-for-south-asian-men1), [Aza](https://www.azafashions.com/blog/warm-skin-tone-fashion-guide-best-ethnic-wear-colours-indian-women/)).

Common conventions behind the table: warm undertones → earthy, golden and spicy colours (rust, mustard, olive, terracotta), ivory over stark white. Cool → blue-based colours (sapphire, fuchsia, plum), pure white, silver-grey. Deeper skin → saturated jewel tones and high contrast; bright colours and clear pastels contrast well. Light skin → medium contrast; very pale pastels and beige can blend in ([Mr Porter](https://www.mrporter.com/en-hk/journal/fashion/ask-mrp-dark-skin-tone-style-clothes-bold-colour-matching-1825240), [Marvelof](https://marvelof.com/fashion/the-complete-indian-colour-guide-what-colours-to-wear-and-why)).

| depth_key | undertone | best_colours | neutrals | use_with_care | contrast_tip |
|---|---|---|---|---|---|
| light | warm | coral #FF7F50, terracotta #E2725B, rust #B7410E, mustard #E1AD01, olive green #708238, warm teal #00827F, tomato red #D7372E, turquoise #30D5C8 | cream #FFFDD0, camel #C19A6B, chocolate #5C3317, navy #1F2A44 | beige #E8D5B5, peach nude #F1C9A5, icy blue #D6ECEF, neon yellow #DFFF00 | Pair one mid-tone colour with a darker neutral instead of wearing two very pale colours together. |
| light | neutral | teal #008080, jade #00A86B, rose pink #E75480, cornflower blue #6495ED, soft red #C0392B, plum #8E4585, sage green #9CAF88, periwinkle #7B83EB | off-white #FAF9F6, taupe #8B8589, navy #1F2A44, mid grey #808080 | beige #E8D5B5, pale yellow #FFF5BA, pale pink #F8E1E7, neon orange #FF5F1F | Medium contrast works best: a clear colour with a soft neutral. |
| light | cool | sapphire #0F52BA, emerald #009473, raspberry #B3446C, lavender #B57EDC, fuchsia #C2185B, cobalt #0047AB, plum #673147, true red #BF0A30 | pure white #FFFFFF, charcoal #36454F, navy #1F2A44, cool grey #8C92AC | mustard #E1AD01, orange #FF8C00, camel #C19A6B, neon green #39FF14 | Blue-based colours with white or charcoal give a clean medium-to-high contrast. |
| wheatish | warm | rust #B7410E, burnt orange #CC5500, mustard #E1AD01, marigold #EAA221, olive green #708238, bottle green #006A4E, teal #008080, chilli red #C21807 | ivory #FFFFF0, chocolate #5C3317, navy #1F2A44, olive drab #6B6B3A | camel #C19A6B, beige #D9C7A7, lemon yellow #FFF44F, icy blue #D6ECEF, baby pink #F4C2C2 | Keep camel and beige away from the face; put a stronger colour near the face instead. |
| wheatish | neutral | teal #008080, jade #00A86B, coral red #E5484D, rose pink #E75480, royal blue #4169E1, berry #8E3A59, emerald #009473, aubergine #614051 | off-white #FAF9F6, navy #1F2A44, charcoal #36454F, taupe #8B8589 | beige #D9C7A7, khaki #C3B091, pastel yellow #FFF5BA, neon green #39FF14 | Medium contrast: a clear colour on top with a darker neutral below. |
| wheatish | cool | royal blue #4169E1, emerald #009473, magenta #C71585, berry #8E3A59, amethyst #9966CC, ruby #9B111E, sapphire #0F52BA, pine green #01796F | pure white #FFFFFF, charcoal #36454F, navy #1F2A44, cool grey #8C92AC | mustard #E1AD01, orange #FF8C00, khaki #C3B091, beige #D9C7A7 | Jewel tones with white or charcoal give enough contrast without looking harsh. |
| medium | warm | saffron #F4C430, marigold #EAA221, rust #B7410E, bottle green #006A4E, teal #008080, maroon #800000, chilli red #C21807, olive green #708238, peacock blue #005F69 | cream #FFFDD0, chocolate #4B3621, navy #1F2A44, olive drab #6B6B3A | camel #C19A6B, tan #D2B48C, khaki #C3B091, muddy brown #8B6F47, baby pink #F4C2C2 | Saturated warm colours stand out well; keep skin-like tans and camels below the waist. |
| medium | neutral | emerald #009473, teal #008080, royal blue #4169E1, raspberry #B3446C, true red #BF0A30, purple #6A0DAD, jade #00A86B, mustard #E1AD01 | off-white #FAF9F6, navy #1F2A44, charcoal #36454F, dark brown #4B3621 | tan #D2B48C, khaki #C3B091, beige #D9C7A7, neon yellow #DFFF00 | Medium-to-high contrast suits you: one rich colour with a crisp light or dark neutral. |
| medium | cool | sapphire #0F52BA, emerald #009473, fuchsia #C2185B, plum #673147, ruby #9B111E, royal purple #7851A9, cobalt #0047AB, pine green #01796F | pure white #FFFFFF, charcoal #36454F, navy #1F2A44, cool grey #8C92AC | orange #FF8C00, mustard #E1AD01, tan #D2B48C, khaki #C3B091 | Rich blue-based colours against white or charcoal give clear contrast. |
| tan | warm | mustard #E1AD01, saffron #F4C430, burnt orange #CC5500, tomato red #D7372E, coral #FF7F50, turquoise #30D5C8, bottle green #006A4E, teal #008080, cream yellow #F3E5AB | ivory #FFFFF0, cream #FFFDD0, navy #1F2A44, charcoal #36454F | mid brown #8B5A2B, copper #B87333, camel #C19A6B, dull khaki #A89F68 | Bright warm colours and ivory give strong, flattering contrast; keep mid browns away from the face. |
| tan | neutral | cobalt #0047AB, emerald #009473, true red #BF0A30, fuchsia #C2185B, saffron #F4C430, turquoise #30D5C8, purple #6A0DAD, jade #00A86B | white #FFFFFF, navy #1F2A44, charcoal #36454F, stone grey #928E85 | mid brown #8B5A2B, copper #B87333, khaki #A89F68, dusty beige #C8AD8D | High contrast works: pair a bright colour with white or a dark neutral. |
| tan | cool | cobalt #0047AB, sapphire #0F52BA, fuchsia #C2185B, magenta #C71585, emerald #009473, royal purple #7851A9, ruby #9B111E, icy pink #F4D3E0 | pure white #FFFFFF, charcoal #36454F, navy #1F2A44, cool grey #8C92AC | mid brown #8B5A2B, rust #B7410E, olive drab #6B6B3A, copper #B87333 | Bright blue-based colours and crisp white give high contrast; keep warm browns minimal. |
| deep | warm | saffron #F4C430, marigold #EAA221, coral #FF7F50, orange #FF8C00, turquoise #30D5C8, kelly green #4CBB17, tomato red #D7372E, gold yellow #FFD700 | ivory #FFFFF0, camel #C19A6B, navy #1F2A44, stone grey #928E85 | dark brown #4B3621, deep chocolate #3B2416, olive drab #4B5320, aubergine #3B0910 | High contrast suits you: bright warm colours and ivory stand out beautifully. |
| deep | neutral | cobalt #0047AB, emerald #009473, fuchsia #C2185B, saffron #F4C430, true red #BF0A30, turquoise #30D5C8, lavender #B57EDC, jade #00A86B | white #FFFFFF, light grey #D3D3D3, navy #1F2A44, camel #C19A6B | dark brown #4B3621, aubergine #3B0910, olive drab #4B5320, black head to toe #111111 | Lean into high contrast: bright colours, clear pastels and white all stand out well. |
| deep | cool | cobalt #0047AB, fuchsia #C2185B, magenta #C71585, emerald #009473, sapphire #0F52BA, lavender #B57EDC, orchid #DA70D6, icy pink #F4D3E0 | pure white #FFFFFF, light grey #D3D3D3, cool grey #8C92AC, navy #1F2A44 | dark brown #4B3621, deep chocolate #3B2416, rust #B7410E, olive drab #4B5320 | High contrast: jewel tones, icy pastels and crisp white sit very well on you. |

**Notes for the code and content:**

- Store each colour as (name_en, name_bn, hex) rows in the DB, linked to a palette row (depth_key, undertone). Logic picks; content lives in the DB.
- "Use with care" means "keep it away from the face, or break it up with a contrasting colour near the face". It is never a ban. Copy: "These can work. Try them as trousers, or add a contrasting dupatta or collar."
- **Neons** are use-with-care on light and wheatish skin (they can overpower) and fine as accents on deep skin. This is convention (Low).
- **Pastels:** icy or chalky pastels are use-with-care on warm light-to-medium skin (guides say they can look sallow) and are listed as good on deep skin for contrast ([Marvelof](https://marvelof.com/fashion/best-colours-for-warm-and-cool-undertones-a-complete-styling-guide)). Low.
- **Black:** fine for everyone. On deep skin, head-to-toe black is low contrast, so suggest a lighter accent. Low.
- **Skin-close check** (PROVISIONAL rule if the owner wants it automated): drop any candidate whose ΔE (CIE76) from the band's skin swatch is under 15. I chose 15 by eye; it needs checking.
- Hex values are standard web or Pantone-style approximations. Fabric colour on screen will differ; show swatches, not promises.

---

## 6. `occasion_colours`

Cultural rules come first: when an occasion has a cultural colour, show it, then use the person's palette to choose the **shade** (for example, a warm-deep user's wedding red is a tomato or chilli red, a cool-light user's is a ruby or raspberry).

| occasion | colours | note |
|---|---|---|
| wedding | Bride: red #BF0A30, maroon #800000, with gold #D4AF37. Gaye holud: turmeric yellow #E3A018, marigold #EAA221, orange #FF8C00, green #006A4E. Guests: jewel tones, pastels, gold. Groom: off-white or cream sherwani #FFFDD0, gold, maroon. | Red is the bride's colour; guide guests away from all-red outfits. Yellow is the gaye holud colour. Strong convention (Medium: several Bangladeshi and wedding sources agree). |
| eid | White #FFFFFF and off-white #FAF9F6 panjabis, pastels (powder blue #B0E0E6, blush pink #F4C2C2, mint #98E0B0, lilac #C8A2C8), plus black, navy #1F2A44, grey, and earthy tones (terracotta #E2725B, deep green #01796F). | No fixed Eid colour. White stays the anchor for men's panjabi; pastels and earthy tones trend by year. Make this content editable per season (Medium: Bangladeshi press). |
| pohela_boishakh | White #FFFFFF with red #C21807 (red-bordered white saree, white or red panjabi), plus orange #FF8C00 and yellow accents; gamcha checks. | Red-and-white is the defining look. Some people now choose other colours; offer palette alternatives as "a modern take" (Medium: Bangladeshi press). |
| office | Navy #1F2A44, charcoal #36454F, white #FFFFFF, light blue #ADD8E6, grey #808080, muted maroon #6D2E3A, plus one palette colour as an accent. | General business-dress convention, not Bangladesh-specific evidence (Low). Keep loud neons for off-duty. |
| funeral | White #FFFFFF, off-white #FAF9F6, black #111111, dark grey #36454F, navy #1F2A44. Plain, no shine, no bright colours. | White and black are both mourning colours in Bangladesh. White is traditional for Hindu mourners and widows; black is common in the city (Low to Medium: sources are thin and partly Indian). Never apply the personal palette here beyond these colours. Also use for Ekushey February (black and white) and Shaheed Dibosh. |
| everyday | The person's own `best_colours` and `neutrals`, favouring light cotton fabrics in hot months. | Palette-driven. Climate and fabric rules come from RS-4. |

---

## 7. Neutrals (suits, trousers, shoes)

| Garment | Warm undertone | Neutral undertone | Cool undertone | Confidence |
|---|---|---|---|---|
| Suit or blazer | navy, chocolate brown, olive | navy, charcoal, mid grey | navy, charcoal, black | Low (menswear convention) |
| Trousers | navy, khaki or camel (lighter depths only, not near skin), olive, cream | navy, charcoal, taupe, stone | navy, charcoal, grey, black | Low |
| Shoes | brown, tan, cognac #9A463D, dark brown | brown or black | black, dark grey, burgundy #800020 | Low |
| Panjabi / kameez base | ivory, cream | off-white | pure white | Low |

Rule of thumb: the closer a neutral is to the person's skin swatch, the further from the face it should sit (trousers and shoes are fine; a top is not).

---

## 8. Open questions

1. 🟨 Accept **5 depth bands** with these labels? "Wheatish" is the local word but carries matrimonial-ad baggage in South Asia; the alternative is plain numbers (Tone 1–5) with swatches.
2. 🟨 Show the L* prefill at all in v1, or wait until we have (camera L*, confirmed band) pairs to calibrate? A wrong guess may feel personal.
3. 🟨 Add **olive** as a fourth undertone later, or keep it folded into neutral?
4. Should the Skin pipeline also store cheek **b\***? With b* we could compute ITA properly and get a weak undertone hint. This is a small change in the camera code, but the Skin pillar owns it.
5. Who reviews the palettes? A Bangladeshi stylist or designer should read all 15 rows before launch. This is taste, not clinical, so `healthcare-reviewer` is not needed.
6. Eid and wedding trend colours change each year. Make the `occasion_colours` rows admin-editable with a season tag?
7. Bangla names for each colour (e.g. "সরিষা হলুদ" for mustard) need a native writer, not machine translation.

## 9. PROVISIONAL

- All `cheek_l_star_prefill_range` values (65 / 59 / 53 / 47) and the b* = 17 assumption behind them.
- The ITA split of the "brown" band at −10° between tan and deep.
- The MST ranges assigned to each band, and the medium swatch `#bc9a73` (my blend, not an MST tone).
- The undertone vote rule (two tests, split → neutral) and folding olive into neutral.
- Every row of `palettes`: these are fashion convention, not evidence.
- The skin-close ΔE < 15 rule.
- The funeral colour rule's Bangladesh specifics (white vs black by community).
- Eid colours (trend-driven, change yearly).

---

## 10. Sources

Several NCBI/PMC pages blocked automated reading. Claims from those rest on abstracts and search summaries and are marked Medium or Low.

**Skin depth and colour measurement**
- Monk Skin Tone Scale. https://en.wikipedia.org/wiki/Monk_Skin_Tone_Scale and https://blog.google/products/search/monk-skin-tone-scale/ and https://skintone.google/get-started
- Kinyanjui et al., Estimating skin tone (ITA bands). https://arxiv.org/pdf/1910.13268
- Skin colour measurement from dermatoscopic images (ITA cut-offs). https://arxiv.org/html/2504.04494v2
- ITA and Fitzpatrick are not equivalent. https://pubmed.ncbi.nlm.nih.gov/34796498/
- Comparison of methods for characterising skin pigment diversity (BJD 2025). https://profiles.wustl.edu/en/publications/comparison-of-methods-for-characterizing-skin-pigment-diversity-i/
- ITA overview. https://www.emergentmind.com/topics/individual-typology-angle-ita
- Research Techniques Made Simple: Cutaneous colorimetry. https://pubmed.ncbi.nlm.nih.gov/31864431/
- Ware OR et al. 2020, racial limitations of Fitzpatrick. https://mdedge.com/content/racial-limitations-fitzpatrick-skin-type
- Delhi skin colour study, J Indian Acad Forensic Med 2024. https://indianjournals.com/article/jiafm-46-1-019
- Indian facial skin shade tabs, J Indian Prosthodont Soc. https://pmc.ncbi.nlm.nih.gov/articles/PMC10231713
- Skin pigment and ITA review. https://pmc.ncbi.nlm.nih.gov/articles/PMC11614129
- Smartphone teledermoscopy colour accuracy. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7662536/
- Smartphone-enabled colorimetry review. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10304433/
- Region-specific calibration for smartphone dermatology (preprint). https://arxiv.org/pdf/2512.21988

**Undertone**
- ALS Global, colour matching and skin undertone (2026). https://www.alsglobal.com/en/News-and-publications/2026/06/color-matching-and-skin-undertone
- Skin undertone preprint. https://arxiv.org/html/2505.14931v1
- Perfect Corp, undertone tests. https://www.perfectcorp.com/business/blog/ai-skincare/undertone-test-skin-analysis
- Undertone Online, how to test. https://undertoneonline.com/how-to/test-your-skin-undertone
- Clarins, what is my skin tone. https://www.clarins.co.uk/beauty-expert-guide-uk/what-is-my-skin-tone.html

**Colour and clothing**
- Clothing aesthetics: consistent colour choices to match fair and tanned skin tones (2021). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8597069/
- St Andrews news on the clothing-colour studies. https://news.st-andrews.ac.uk/?p=23618
- Radeloff 1990, seasonal colour analysis study. https://www.gwern.net/doc/design/visualization/1990-radeloff.pdf
- Colour analysis overview. https://en.wikipedia.org/wiki/Color_analysis
- Tamil Culture, best colours for South Asian men. https://tamilculture.com/the-best-colors-for-south-asian-men1
- Aza Fashions, warm skin tone guide for Indian women. https://www.azafashions.com/blog/warm-skin-tone-fashion-guide-best-ethnic-wear-colours-indian-women/
- Marvelof, warm and cool undertone colours. https://marvelof.com/fashion/best-colours-for-warm-and-cool-undertones-a-complete-styling-guide
- Marvelof, Indian colour guide. https://marvelof.com/fashion/the-complete-indian-colour-guide-what-colours-to-wear-and-why
- Mr Porter, colours for dark skin. https://www.mrporter.com/en-hk/journal/fashion/ask-mrp-dark-skin-tone-style-clothes-bold-colour-matching-1825240

**Bangladeshi occasions**
- Financial Express, why red and white rule Pohela Boishakh. https://thefinancialexpress.com.bd/lifestyle/culture/why-does-the-red-white-rule-the-festival-of-pohela-boishakh
- Financial Express, alternatives to red and white. https://thefinancialexpress.com.bd/lifestyle/culture/what-to-try-instead-of-traditional-red-and-white-in-this-years-pohela-boishakh
- Pohela Boishakh. https://en.wikipedia.org/wiki/Pohela_Boishakh
- Gaye holud. https://en.wikipedia.org/wiki/Gaye_holud
- Bengali Muslim wedding. https://en.wikipedia.org/wiki/Bengali_Muslim_wedding
- Remitly, wedding traditions in Bangladesh. https://www.remitly.com/blog/lifestyle-culture/wedding-traditions-in-bangladesh/
- TBS, Eid Panjabi 2026. https://www.tbsnews.net/node/1379291
- Daily Star, Eid fashion. https://www.thedailystar.net/news-detail-106365
- Daily Star, why black is the colour of mourning. https://www.thedailystar.net/life-living/news/why-black-the-colour-mourning-3252181
- USC Folklore, wearing white at Indian funerals. https://folklore.usc.edu/funeral-tradition-wearing-white-at-indian-funerals/
- National Clothing, Bangladesh attire (widows in white). https://nationalclothing.org/asia/84-bangladesh/1002-top-4-shocking-facts-about-the-traditional-attire-of-bangladesh.html
- Banglapedia, customs and traditions. https://en.banglapedia.org/index.php/Customs_and_Traditions
