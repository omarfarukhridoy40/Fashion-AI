# RS-4a: Body shape from measurements, or from a picker

Research task RS-4a (Sprint 4, Fashion v1). Input to the body-shape step of the Fashion pillar.
Written 10 December 2026. Research only: no code was changed.

**How to read the confidence labels.** High = a primary or peer-reviewed source states it directly. Medium = a secondary summary, abstract or a faithful copy of the formulas states it, and I could not read the full primary text (the JTATM, NCSU and ITAA pages blocked automated access during this research). Low = a single non-peer-reviewed source (style blogs, retailers) or my own inference. **PROVISIONAL** = our own convention, not research; it needs an owner or stylist decision.

---

## 1. Summary

- **Women:** use the **FFIT for Apparel** formulas (Simmons, Istook & Devarajan 2004), in the formula form published by Lee, Istook, Nam & Park (2007). They need four girths: bust, waist, hip and high hip. High hip only matters to split *bottom hourglass* from *spoon*.
- Add the **Sokolowski & Bettencourt (2020)** fix: FFIT assumed the waist is smaller than bust and hips. When it isn't, the old formulas mislabel or drop the body. Their fix adds **diamond** and **oval** rules and "≥ 0" floors. We test those two first.
- FFIT is **fragile to tape placement**: moving the waist and hip lines changed the shape for up to **40%** of 1,679 scans (Parker et al. 2021). A home tape is less precise than a scanner. So: always show the result as "closest shape", let the user change it, and give a clear measuring hint for each field.
- **Men:** there is no published, threshold-based men's rule set I could find. Research (SizeUSA, India) finds trapezoid, inverted trapezoid, rectangle and oval clusters, but publishes no cut-offs. Our men's rules use the **suit "drop"** (chest minus waist) that tailors and retailers use: 4 = portly, 6 = regular, 8 = athletic. **All men's thresholds are PROVISIONAL conventions.**
- **South Asian data:** a 12,492-woman 3D survey of India found four main clusters (hourglass, rectangle, trapezoid, bottom hourglass); a 12,546-man survey found rectangle, inverted trapezoid and trapezoid. No percentages or cut-offs are public. Bangladesh has **no national body-measurement database** (2024 review).
- **Fallback:** if bust, waist or hip (women) or chest or waist (men) is missing, skip the formulas and show a **5-silhouette picker**. If only high hip is missing, ask one yes/no question.
- Advice per shape is style convention, not science (Low). Keep the tone neutral: shapes are "how clothes sit", never "problems to fix".

---

## 2. Women: FFIT for Apparel

### 2.1 Evidence

| Finding | Source | Confidence |
|---|---|---|
| FFIT sorts women into nine shapes from 3D scans of North American women (SizeUSA): hourglass, bottom hourglass, top hourglass, spoon, triangle, inverted triangle, rectangle, diamond, oval. | [Simmons, Istook & Devarajan 2004, Part I, JTATM 4(1)](https://www.researchgate.net/publication/286985579_Female_Figure_Identification_Technique_FFIT_for_apparel_part_I_Describing_female_shapes); Part II (shape-sorting software) cited in [Sokolowski & Bettencourt 2020](https://proc.3dbody.tech/papers/2020/2022sokolowski.pdf) | High (that the shapes exist); Medium (I read Part I's abstract only) |
| The inch formulas for seven shapes (hourglass to rectangle), with the 1.193 high-hip/waist split. Two independent copies agree word for word. They cite Lee et al. 2007. | [Calculator.net](https://www.calculator.net/body-type-calculator.html) citing [Lee, Istook, Nam & Park 2007, IJCST 19(5)](https://doi.org/10.1108/09556220710819555); [Wikipedia, Female body shape](https://en.wikipedia.org/wiki/Female_body_shape) | Medium |
| The 2007 formulas assumed waist < bust and waist < hip. Plus-size scans were misclassified or matched no shape. The fix adds diamond (waist bigger than both), oval (waist bigger than hip, not bust) and a waist-larger-than-bust branch for triangle. | [Sokolowski & Bettencourt 2020, 3DBODY.TECH, doi 10.15221/20.22](https://proc.3dbody.tech/papers/2020/2022sokolowski.pdf) (worked examples read directly, formula table via [bodyshapetest.org](https://bodyshapetest.org/)) | Medium |
| The same body falls into different, non-compatible shapes in up to 40% of cases when waist and hip are placed by FFIT's versus SizeUK's rules (1,679 scans). FFIT also ignores shoulders, which matter for garment construction. | [Parker et al. 2021, Ergonomics, doi 10.1080/00140139.2021.1902572](https://informahealthcare.com/doi/full/10.1080/00140139.2021.1902572); [Loughborough news](https://www.lboro.ac.uk/news-events/news/2021/may/you-might-not-be-the-body-shape-you-think/) | High |
| Some bodies match no shape. The order of tests decides overlaps (first match wins). Published orders differ between implementations. | [bodyshapetest.org](https://bodyshapetest.org/); [Calculator.net](https://www.calculator.net/body-type-calculator.html) | Medium (that order matters); Low (on any one "official" order) |
| India (INDIAsize, 12,492 women aged 15–70, 3D scans): four clusters nationally and in every region: hourglass, rectangle, trapezoid, bottom hourglass. No percentages or cut-offs on the public page. "Trapezoid" is not an FFIT shape. | [Tiwari & Anand, AHFE, doi 10.54941/ahfe1004915](https://openaccess.cms-conferences.org/publications/book/978-1-964867-10-6/article/978-1-964867-10-6_6) | Medium |
| Bangladesh relies mainly on Western size charts and has no population-specific body-measurement database. | [Review: Future of Bangladeshi garments sizing system (2024)](https://library.kab.ac.ug/Record/doaj-art-2f04376f76a24af1932e30c25a0b261d/Description) | Medium |
| An earlier FFIT comparison found US and Korean women most often "rectangle". US women had larger waist and hip girths. | [Lee et al. 2007](https://doi.org/10.1108/09556220710819555) (via search summary) | Low |

**Takeaway:** FFIT is the only published, rule-based system with exact numbers. Use it, with the 2020 plus-size fix, and be honest that it's a sorting aid. No Bangladeshi validation exists. The Indian data suggest bottom hourglass, hourglass and rectangle will be common for our users (Low, inference).

### 2.2 Our test order and why

1. **Diamond** and **oval** first. They are the only rules that handle a waist bigger than bust or hip. Without them first, the old triangle and inverted-triangle rules (which have no lower bound) grab those bodies. This follows Sokolowski's intent; putting them first is our choice (PROVISIONAL).
2. **Hourglass** next, so a body that also meets spoon is called hourglass (the usual reading of FFIT).
3. Then bottom hourglass, top hourglass, spoon, triangle, inverted triangle, rectangle.
4. If nothing matches: `w_unclassified` → show the picker (§4).

All values in **inches**. If the user entered cm, divide by 2.54 first. Round to one decimal before testing.

### 2.3 Sanity checks before testing (PROVISIONAL)

- Each girth between 20 and 70 in (51–178 cm). Otherwise ask the user to check the unit.
- `high_hip` must be ≤ `hip` + 2 and ≥ `waist` − 2. Otherwise treat high hip as missing.
- If bust and hip differ by more than 20 in, ask "Did you measure in inches or cm?" before classifying.

---

## 3. Men: a practical typology

### 3.1 Evidence

| Finding | Source | Confidence |
|---|---|---|
| A SizeUSA study of US men aged 26–35 found four clusters: oval, rectangle, trapezoid, inverted trapezoid. Some men fit none. No public cut-offs. | Wilson 2016, NC State dissertation, and [Wilson & Istook, ITAA 2019](https://www.iastatedigitalpress.com/itaa/article/id/8805/) (via search summary; pages blocked) | Medium (labels); UNVERIFIED (any numbers) |
| India (12,546 men aged 15–70, 3D scans): rectangle, inverted trapezoid and trapezoid are the most common shapes nationally and in every region. Inputs: height, chest, waist, upper hip and hip girths. No cut-offs on the public page. | [Tiwari & Anand, AHFE, doi 10.54941/ahfe1004914](https://openaccess.cms-conferences.org/publications/book/978-1-964867-10-6/article/978-1-964867-10-6_5) | Medium |
| Suit "drop" = chest minus waist. Regular suits are drop 6 (some 7), athletic cuts drop 8, portly or executive cuts drop 4–5. | [Wessi, "The Drop explained"](https://www.wessi.com/blogs/male-fashion-advices/the-drop-explained-how-to-read-suit-sizes-like-a-pro); [SuitUSA athletic cut](https://suitusa.com/mens-athletic-cut-suits.aspx); [Men's Wearhouse fit guide](https://www.menswearhouse.com/blog/weddings/which-suit-fit-should-you-get-slim-vs-modern-vs-classic-or-athletic/) | Medium (industry convention, consistent across retailers) |
| Style guides describe trapezoid, inverted triangle, rectangle, triangle and oval in words only. One says plainly it is not a scientific classification. | [Medical News Today](https://www.medicalnewstoday.com/articles/body-types#male-shapes); [Gentleman's Gazette](https://www.gentlemansgazette.com/how-to-dress-for-your-body-type/); [FashionBeans](https://www.fashionbeans.com/article/mens-body-shapes-guide/) | Low |

**Takeaway:** keep the five popular labels because users recognise them, and cut them with the tailoring drop, because that is the number off-the-peg jackets are built on. **Every men's threshold below is a convention, not research (PROVISIONAL).**

### 3.2 Rules (PROVISIONAL)

- `drop = chest - waist`.
- Oval: waist ≥ chest (drop ≤ 0). Belly is the widest part.
- Triangle: hip at least 2 in bigger than chest. Needs `hip`; if missing, skip this rule.
- Inverted triangle: drop ≥ 8 (athletic-cut territory).
- Trapezoid: 4 ≤ drop < 8 (regular cut, drop 6, sits in the middle).
- Rectangle: everything else (0 < drop < 4, the portly band).
- **Shoulder** is not in the rules. No source ties shoulder width to these labels with numbers. Collect `shoulder` (width across the back) for jacket and panjabi fit only. See Open questions.

---

## 4. Fallback when measurements are missing

| What's missing | What to do |
|---|---|
| Women: any of bust, waist, hip | Don't guess. Show the picker. |
| Women: only high hip | Run the rules. If the body reaches the bottom-hourglass/spoon split, ask: "Below your waist, do your hips curve out straight away, like a shelf (spoon), or gradually lower down (bottom hourglass)?" No answer → `w_bottom_hourglass` (PROVISIONAL default). |
| Men: chest or waist | Show the picker. |
| Men: only hip | Run the rules without the triangle rule. |
| Result is `w_unclassified` | Show the picker with "closest match" wording. |
| User disagrees with the result | Let them pick a silhouette. The user's pick wins; store both (`shape_source = measured / picked / overridden`). |

### 4.1 The visual picker: 5 silhouettes per presentation

Plain SVG outlines, front view, no face, no skin tone, same height and same line weight. Draw them from simple trapezoid paths so the differences are only in the shoulder, bust/chest, waist and hip widths. Let the user choose which set to see ("Show women's / men's silhouettes"), not their sex.

**Women's set** (labels are friendly names; each maps to a rule key):

| Picker card | Maps to | What the outline shows |
|---|---|---|
| Hourglass | `w_hourglass` | Shoulders and hips about the same width. Waist clearly narrower. |
| Pear (wider hips) | `w_triangle` | Hips clearly wider than shoulders and bust. Waist moderately defined. |
| Inverted triangle (wider shoulders) | `w_inverted_triangle` | Shoulders and bust clearly wider than hips. Little waist curve. |
| Rectangle (straight) | `w_rectangle` | Shoulders, waist and hips nearly the same width. Straight sides. |
| Apple (fuller middle) | `w_oval` | Middle is the widest part. Slimmer legs and hips. |

**Men's set:**

| Picker card | Maps to | What the outline shows |
|---|---|---|
| Trapezoid | `m_trapezoid` | Shoulders a little wider than waist. Gentle taper. |
| Inverted triangle | `m_inverted_triangle` | Broad shoulders and chest, narrow waist. Strong V. |
| Rectangle | `m_rectangle` | Shoulders, waist and hips nearly the same width. |
| Triangle | `m_triangle` | Narrow shoulders. Hips and lower body wider. |
| Oval | `m_oval` | Middle is the widest part. Shoulders and hips narrower. |

Source for the five-card idea: style guides grouping FFIT shapes into five common names ([bodyshapetest.org](https://bodyshapetest.org/): pear = triangle + spoon, apple = oval + diamond, hourglass = top + bottom hourglass). Confidence: Low (convention).

---

## 5. Output tables

### 5.1 `shape_rules`

Lower `test_order` runs first; first match wins. Conditions are Python expressions over floats in inches.

| gender | shape_key | label | test_order | condition | source |
|---|---|---|---|---|---|
| female | w_diamond | Diamond | 10 | `(bust - waist) < 0 and (hip - waist) < 0` | Sokolowski & Bettencourt 2020 |
| female | w_oval | Oval | 20 | `(hip - waist) < 0 and (bust - waist) >= 0` | Sokolowski & Bettencourt 2020 |
| female | w_hourglass | Hourglass | 30 | `(bust - hip) <= 1 and (hip - bust) < 3.6 and ((bust - waist) >= 9 or (hip - waist) >= 10)` | Simmons et al. 2004; Lee et al. 2007 |
| female | w_bottom_hourglass | Bottom hourglass | 40 | `3.6 <= (hip - bust) < 10 and (hip - waist) >= 9 and (high_hip / waist) < 1.193` | Simmons et al. 2004; Lee et al. 2007 |
| female | w_top_hourglass | Top hourglass | 50 | `1 < (bust - hip) < 10 and (bust - waist) >= 9` | Simmons et al. 2004; Lee et al. 2007 |
| female | w_spoon | Spoon | 60 | `(hip - bust) > 2 and (hip - waist) >= 7 and (high_hip / waist) >= 1.193` | Simmons et al. 2004; Lee et al. 2007 |
| female | w_triangle | Triangle (pear) | 70 | `((hip - bust) >= 3.6 and 0 <= (hip - waist) < 9) or ((bust - waist) < 0 and (hip - waist) >= 0)` | Lee et al. 2007 + Sokolowski & Bettencourt 2020 |
| female | w_inverted_triangle | Inverted triangle | 80 | `(bust - hip) >= 3.6 and (bust - waist) < 9 and (hip - waist) >= 0` | Lee et al. 2007 + Sokolowski & Bettencourt 2020 |
| female | w_rectangle | Rectangle | 90 | `abs(bust - hip) < 3.6 and 0 <= (bust - waist) < 9 and 0 <= (hip - waist) < 10` | Lee et al. 2007 + Sokolowski & Bettencourt 2020 |
| female | w_unclassified | No clear match | 999 | `True` | Our fallback (PROVISIONAL) |
| male | m_oval | Oval | 10 | `waist >= chest` | Convention: drop ≤ 0 (PROVISIONAL) |
| male | m_triangle | Triangle | 20 | `hip is not None and (hip - chest) >= 2` | Convention (PROVISIONAL) |
| male | m_inverted_triangle | Inverted triangle | 30 | `(chest - waist) >= 8` | Convention: athletic drop 8 (PROVISIONAL) |
| male | m_trapezoid | Trapezoid | 40 | `(chest - waist) >= 4` | Convention: regular drop 6, portly 4 (PROVISIONAL) |
| male | m_rectangle | Rectangle | 50 | `True` | Convention: drop 0–4 (PROVISIONAL) |

Implementation notes:
- Rules needing `high_hip` (40, 60) evaluate to "unknown", not False, when it is missing. Then use the §4 question.
- Don't `eval()` the condition column. Store it for review and docs; code each rule as a small pure function keyed by `shape_key`, and add a test that each function matches its row on boundary values (e.g. hip − bust = 3.6 exactly).

### 5.2 `shape_advice`

All Low confidence (style convention). Women's sources: saree and style guides in Sources §C. Men's: §D. Kurta, kameez and panjabi lines are my inference from those general cut principles (Low).

| shape_key | garment | advice |
|---|---|---|
| w_hourglass | tops | Choose tops that follow the waist, such as wrap or darted styles, rather than boxy cuts that hide it. |
| w_hourglass | bottoms | Mid- or high-rise straight or bootcut trousers and A-line skirts keep top and bottom balanced. |
| w_hourglass | kurta_kameez | A fitted, waist-shaped kameez at knee length or just below suits you; side slits keep it easy to move in. |
| w_hourglass | saree | Most drapes work; a neat Nivi drape with a fitted blouse shows your waist. |
| w_bottom_hourglass | tops | Add detail at the neckline or shoulders, such as boat necks or puff sleeves, to balance fuller hips. |
| w_bottom_hourglass | bottoms | Straight or bootcut trousers and A-line skirts skim the hips; avoid very tight pencil cuts with stiff fabric. |
| w_bottom_hourglass | kurta_kameez | An A-line or Anarkali kameez fitted at the waist and flaring over the hips, ending at or below the knee, works well. |
| w_bottom_hourglass | saree | A Nivi or seedha pallu with a structured or detailed blouse draws the eye up and balances the hips. |
| w_top_hourglass | tops | V or scoop necks and softly fitted tops keep a fuller bust from looking boxy. |
| w_top_hourglass | bottoms | Wide-leg trousers or flared skirts add some volume below to match the bust. |
| w_top_hourglass | kurta_kameez | A kameez with a V or keyhole neck, shaped at the waist and flaring slightly, balances the bust. |
| w_top_hourglass | saree | A pleated pallu worn flat over the bust, with a V-neck blouse, keeps the top streamlined. |
| w_spoon | tops | Brighter colours or details on top, like yokes, collars and sleeves, balance a hip shelf below the waist. |
| w_spoon | bottoms | Flat-front, mid-rise trousers and A-line skirts glide past the high hip; avoid pleats or pockets at the hip. |
| w_spoon | kurta_kameez | An A-line kameez that starts flaring at the waist, not the hip, and falls below the knee looks smooth. |
| w_spoon | saree | Keep pleats flat and tucked firmly; soft fabrics like chiffon or georgette fall better than stiff cotton over the hip. |
| w_triangle | tops | Add width on top with boat necks, light colours or shoulder detail to balance wider hips. |
| w_triangle | bottoms | Darker, plain trousers in straight or bootcut legs and A-line skirts keep the lower half simple. |
| w_triangle | kurta_kameez | An A-line kameez falling to the knee or longer, with detail at the neck, balances wider hips. |
| w_triangle | saree | The Gujarati seedha pallu or a pallu pinned to add volume at the shoulder balances the hips. |
| w_inverted_triangle | tops | Plain or darker tops with V necks and simple shoulders soften broad shoulders. |
| w_inverted_triangle | bottoms | Wide-leg trousers, palazzos and flared or pleated skirts add volume below the waist. |
| w_inverted_triangle | kurta_kameez | A kameez with a flared or panelled hem and a V or round neck, at knee length or longer, balances the shoulders. |
| w_inverted_triangle | saree | Let the pallu fall loose and long, and choose a saree with a heavier border or print at the hem. |
| w_rectangle | tops | Peplums, belts or wrap tops create a waistline if you want one. |
| w_rectangle | bottoms | Pleated or flared skirts and paperbag-waist trousers add curve at the hip. |
| w_rectangle | kurta_kameez | A kameez with a defined waist seam, belt or Anarkali flare adds shape; a straight cut also suits a clean look. |
| w_rectangle | saree | Crisp fabrics and many pleats add volume; a belted saree defines the waist. |
| w_oval | tops | Tops that skim, not cling, with V necks and some length below the waist look easy and comfortable. |
| w_oval | bottoms | Straight-leg trousers with a flat front and a comfortable waistband show off slimmer legs. |
| w_oval | kurta_kameez | A straight or gently A-line kameez below the knee, without a tight waist seam, falls cleanly. |
| w_oval | saree | Let the pallu fall loose and long to make a vertical line; firmer fabrics drape better than clingy ones. |
| w_diamond | tops | Structured shoulders and open V necks balance a fuller middle. |
| w_diamond | bottoms | Straight or slightly wide trousers with a smooth, flat front balance the middle. |
| w_diamond | kurta_kameez | A straight or empire-line kameez that flows from under the bust, at knee length or longer, is comfortable and flattering. |
| w_diamond | saree | A loose, long pallu and a blouse with some shoulder structure draw the eye up and down. |
| w_unclassified | tops | Choose by fit: tops should sit flat at the shoulder seam and move freely at the bust and waist. |
| w_unclassified | bottoms | Choose trousers and skirts that fit the fullest part of your hips first, then take in the waist if needed. |
| w_unclassified | kurta_kameez | Ask your tailor to fit bust, waist and hip separately rather than using one standard size. |
| w_unclassified | saree | A classic Nivi drape works on every body; adjust pleat depth and pallu length to taste. |
| m_trapezoid | tops | Regular or slim-fit shirts usually fit off the peg; most styles work. |
| m_trapezoid | trousers | Straight or slim trousers with a mid rise keep the balanced line. |
| m_trapezoid | panjabi | A regular-fit panjabi that follows the body without pulling, ending at or just below the knee, suits you. |
| m_trapezoid | jacket | Standard drop-6 jackets usually fit; single- or double-breasted both work with a mid button stance. |
| m_inverted_triangle | tops | Choose shirts that fit the shoulders and chest, then have the waist taken in; avoid very tight sleeves. |
| m_inverted_triangle | trousers | Straight or relaxed trousers, not skinny ones, balance broad shoulders. |
| m_inverted_triangle | panjabi | Pick a panjabi that fits the shoulders and tapers slightly, with a longer length to balance the chest. |
| m_inverted_triangle | jacket | Look for athletic-cut (drop 8) jackets with soft, unpadded shoulders; avoid short, cropped styles. |
| m_rectangle | tops | Slim-fit shirts, layers and horizontal details at the chest add some shape. |
| m_rectangle | trousers | Straight or slightly tapered trousers keep proportions neat. |
| m_rectangle | panjabi | A slightly fitted panjabi with a yoke or chest detail adds shape; a koti (vest) over it works well. |
| m_rectangle | jacket | A structured shoulder and a jacket slightly suppressed at the waist add a gentle V; double-breasted can look boxy. |
| m_triangle | tops | Structured or patterned tops, layers and chest pockets widen the upper body. |
| m_triangle | trousers | Darker, plain, straight-leg trousers with a flat front keep the lower half quiet. |
| m_triangle | panjabi | A panjabi with shoulder or yoke detail that falls straight past the hips, below the knee, balances the shape. |
| m_triangle | jacket | Choose single-breasted jackets with structured shoulders that cover the seat. |
| m_oval | tops | Shirts that skim the middle, in darker or vertically patterned fabric, with an open collar, look clean. |
| m_oval | trousers | A mid or slightly higher rise with a flat front sits better under the belly than low-rise styles. |
| m_oval | panjabi | A straight, not tight, panjabi falling below the knee creates a long, smooth line. |
| m_oval | jacket | Single-breasted, one- or two-button jackets with a slightly lower button stance and a portly (drop 4) cut fit best. |

### 5.3 `measure_hints`

Women's and men's forms share rows. Unit: the form accepts in or cm; store cm and convert. General hint for all fields: stand straight, breathe out normally, keep the tape flat and level, snug but not tight. Measure over thin clothes or a bra, not over a kameez or jacket.

| measurement | how_to |
|---|---|
| bust | Wear a non-padded bra. Wrap the tape around the fullest part of your bust and across your shoulder blades, level all round. |
| chest | Lift your arms, wrap the tape under them around the fullest part of your chest, then lower your arms and read. |
| waist | Find your narrowest point, usually 2–3 cm above your navel. Measure there, relaxed, without pulling in your stomach. |
| high_hip | Measure about 8–10 cm (3–4 in) below your waist, across the top of your hip bones, keeping the tape level. |
| hip | Stand with feet together. Measure around the fullest part of your bottom, usually 18–23 cm (7–9 in) below your waist. |
| shoulder | Ask someone to measure across your back, from the bony tip of one shoulder to the other, following the shoulder curve. |

Sources for the placements: [Cashmerette](https://blog.cashmerette.com/2020/10/how-to-measure-yourself-for-sewing.html), [Sew Guide](https://sewguide.com/how-to-measure-body/), [Grainline Studio](https://grainlinestudio.com/pages/measurement-best-practices). Confidence: Medium for bust, waist and hip; Low for high hip (guides disagree, and FFIT's own placement differs from SizeUK's, which is exactly what shifts results in Parker et al. 2021).

---

## 6. Cut principles per shape (short version)

These sit behind the advice table. All Low confidence.

- **Balance:** add visual width or detail where the body is narrower, keep the wider part plain (sources §C, §D).
- **Waist:** show it if it's defined (hourglass shapes); create one with belts, seams or flare if you want (rectangle); skim past it if the middle is fullest (oval, diamond, men's oval).
- **Length:** a long vertical line (long pallu, below-knee kameez or panjabi) lengthens any shape. Broad horizontal borders cut height on petite frames.
- **Saree:** seedha (Gujarati) pallu suits pear shapes; a loose, long pallu suits fuller middles; hourglass shapes suit most drapes. Sources disagree on fabric (chiffon is both recommended and warned against), so don't make fabric a hard rule.
- **Jacket (men):** match the jacket drop to the body drop (athletic 8, regular 6, portly 4). Soft shoulders for broad frames, structured shoulders for narrow ones. **Button stance:** I found no source tying button height to body shape with any numbers. The oval row's "slightly lower stance" is common tailoring folklore (Low, PROVISIONAL).

---

## 7. Open questions

1. **Men's thresholds.** The drop bands (≤ 0, 4, 8) and the triangle rule (hip ≥ chest + 2) are conventions. Do we accept them, or ask a Dhaka tailor to check them against 20–30 real customers?
2. **Shoulder for men.** Users expect "broad shoulders" to drive inverted triangle, but no source gives a number. Option: add a self-report question ("Are your shoulders wider than your hips?") as a tie-break between trapezoid and inverted triangle.
3. **Test order.** We put diamond and oval first. Published orders differ. Accept ours?
4. **Default when high hip is missing.** Bottom hourglass or spoon? (Default proposed: bottom hourglass.)
5. **Labels in Bangla and in the UI.** "Apple", "pear" and "spoon" can read as judgements. Show neutral labels (e.g. "Balanced curves", "Fuller hips") and keep the FFIT names internal? Needs owner input and Bangla wording review.
6. **Validation.** FFIT was built on US scans. Can we collect a small anonymised sample (with consent) to check how often users override the measured shape?
7. **Picker vs measured weight.** If the measured shape and a later pick disagree, which one feeds the outfit engine? (Proposal: the pick.)
8. **Bottom hourglass vs triangle copy.** India's common "trapezoid" women's cluster has no FFIT match. Do we need a sixth women's picker card?

## 8. PROVISIONAL

- Diamond and oval tested before all other women's rules (§2.2).
- `w_unclassified` fallback and the picker routing (§4).
- Sanity ranges: 20–70 in per girth; high hip within hip + 2 and waist − 2; the 20-in bust/hip unit check (§2.3).
- All men's rules and thresholds (§3.2, `shape_rules` rows m_*).
- The high-hip yes/no question and its bottom-hourglass default (§4).
- The five-card picker grouping and the picker-to-key mapping (§4.1).
- Every row of `shape_advice` (style convention, not research), especially the men's button-stance line.
- The high-hip placement hint (8–10 cm below waist).

---

## Sources

**A. Women's shape formulas and critiques**
- Simmons, Istook & Devarajan 2004, FFIT Part I, JTATM 4(1): https://www.researchgate.net/publication/286985579_Female_Figure_Identification_Technique_FFIT_for_apparel_part_I_Describing_female_shapes
- Lee, Istook, Nam & Park 2007, IJCST 19(5): https://doi.org/10.1108/09556220710819555
- Calculator.net body type calculator (formulas citing Lee et al. 2007): https://www.calculator.net/body-type-calculator.html
- Wikipedia, Female body shape (FFIT formulas): https://en.wikipedia.org/wiki/Female_body_shape
- Sokolowski & Bettencourt 2020, 3DBODY.TECH, plus-size FFIT modification: https://proc.3dbody.tech/papers/2020/2022sokolowski.pdf
- bodyshapetest.org (rule order, diamond/oval rules, common-name groupings): https://bodyshapetest.org/
- Parker et al. 2021, Ergonomics, FFIT reliability: https://informahealthcare.com/doi/full/10.1080/00140139.2021.1902572
- Loughborough University news on the same study: https://www.lboro.ac.uk/news-events/news/2021/may/you-might-not-be-the-body-shape-you-think/

**B. South Asian and men's shape data**
- Tiwari & Anand, Indian female body shapes (AHFE): https://openaccess.cms-conferences.org/publications/book/978-1-964867-10-6/article/978-1-964867-10-6_6
- Tiwari & Anand, Indian male body shapes (AHFE): https://openaccess.cms-conferences.org/publications/book/978-1-964867-10-6/article/978-1-964867-10-6_5
- Review, Future of Bangladeshi garments sizing system (2024): https://library.kab.ac.ug/Record/doaj-art-2f04376f76a24af1932e30c25a0b261d/Description
- Wilson & Istook, ITAA 2019 (men's SizeUSA shapes): https://www.iastatedigitalpress.com/itaa/article/id/8805/
- Wessi, suit drop explained: https://www.wessi.com/blogs/male-fashion-advices/the-drop-explained-how-to-read-suit-sizes-like-a-pro
- SuitUSA, athletic cut drop 8: https://suitusa.com/mens-athletic-cut-suits.aspx
- Men's Wearhouse, suit fits: https://www.menswearhouse.com/blog/weddings/which-suit-fit-should-you-get-slim-vs-modern-vs-classic-or-athletic/

**C. Women's styling (saree, general)**
- Lashkaraa, saree draping by body type: https://www.lashkaraa.com/blogs/lashkaraa/saree-draping-by-body-type-5-styles-video-tutorial
- StyleCraze, saree for your body type: https://www.stylecraze.com/trending/how-to-choose-a-perfect-saree
- Manyavar & Mohey, saree styling by body type: https://www.manyavar.com/en-in/blog-net-saree-styling-tips-to-flatter-every-body-type.html

**D. Men's styling**
- Medical News Today, body types: https://www.medicalnewstoday.com/articles/body-types#male-shapes
- Gentleman's Gazette, dressing for your body type: https://www.gentlemansgazette.com/how-to-dress-for-your-body-type/
- FashionBeans, men's body shapes: https://www.fashionbeans.com/article/mens-body-shapes-guide/
- Complex, inverted triangle build: https://www.complex.com/style/2015/04/how-to-dress-for-your-body-type-men/inverted-triangle-build

**E. Measuring at home**
- Cashmerette, how to measure yourself: https://blog.cashmerette.com/2020/10/how-to-measure-yourself-for-sewing.html
- Sew Guide, taking body measurements: https://sewguide.com/how-to-measure-body/
- Grainline Studio, measurement best practices: https://grainlinestudio.com/pages/measurement-best-practices
