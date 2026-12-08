# RS-11: Better skin questions

Research task RS-11 (`docs/MASTER_PLAN.md` §7), input to SA-3 (Sprint 1) and FC-4 (Sprint 2).
Written 9 December 2026. Research only: no code was changed.

**How to read the confidence labels.** High = a primary or peer-reviewed source states it directly. Medium = a secondary summary or abstract states it, and I could not read the full text (several NCBI/PMC pages blocked automated access during this research). Low = a single non-peer-reviewed source or my own inference. **UNVERIFIED** = I could not find a source.

---

## 1. Summary

- The current form asks 12 inputs over 11 steps. Most items are behavioural and map cleanly to the engine, which is a good base. The problems are wording, not structure: the "2–3 hours later, still no products" item is not something a Bangladeshi user can actually do; the sensitivity item mixes irritation with breakouts; the age bands overlap at 35; and the engine's default age `adult_25_35` is not a real option (E-8).
- There is **no validated, free, short self-assessment** that covers everything we need. The best-known all-in-one instrument, the Baumann Skin Type Indicator, is copyrighted and licensed commercially, so we must not copy it. We can borrow *constructs* (oil, sensitivity, pigment tendency) from published research, but not its wording.
- **Oiliness:** a midday blotting check is a better behavioural anchor than "2–3 hours later with no products". Self-reported oiliness only roughly tracks measured sebum, and humid, hot weather raises sebum, so the question should name the time of day and season.
- **Sensitivity:** the international expert definition is about *unpleasant sensations* (stinging, burning, itch) from things that should not cause them. Our options should ask about sensations, not about breakouts.
- **Skin tone:** a Fitzpatrick (burn/tan) question is a poor fit for our users. It was built to predict sunburn, most South Asians fall into types IV–V, and clinicians report that even fair South Asian skin tends to develop dark marks. **A behavioural "what's left after a pimple heals" question measures dark-mark risk directly.** I recommend it instead of a Fitzpatrick item (🟨 owner decision, because SA-3 names "Fitzpatrick-style").
- Proposed questionnaire: **12 items**. It adds dark-mark tendency and the optional pregnancy/breastfeeding item (D-3). It drops sleep (weak signal) and moves skin goals to the result page. Most changes are wording only and keep the existing POST values, so stored `raw_input` and the 206-case corpus keep working.
- **Camera-only mode essentials:** after-wash feel, sensitivity (sensations), and pregnancy/breastfeeding. A camera cannot sense any of the three.

---

## 2. Current questionnaire audit

Sources: `app/templates/skin_profile/skin_form.html`, `app/skin/logic.py`, brief §7.1.

| # | Field (POST name) | Current wording, in short | What it feeds in `logic.py` | Problems |
|---|---|---|---|---|
| 1 | `after_wash` (required) | How the face feels right after washing: tight / normal / oily | Dry or oil score (weight 2). Dehydrated state (tight + oily later). Override 1 (tight + oily later → Oily). | Bar soap and harsh face washes are common, so "tight" may reflect the cleanser rather than the skin. Nothing asks the user to separate the two. |
| 2 | `after_hours` (required) | How the face looks 2–3 hours later, "still no products" | Strongest oil/dry signal (weight 3). Overrides 2–4. Congested state. | Unrealistic: few users go 2–3 hours with no sunscreen or moisturiser, especially outdoors. Sweat in humid heat looks like shine. AC rooms versus outdoors give different answers. "Comfortable – no change" is the only route to balanced skin, and the engine still never returns Normal (D-4). |
| 3 | `pores` | Pore visibility on nose and cheeks | Oil score (+1 or +2). Acne and comedones (+1). Congested state. | Fine. Users may confuse pores with blackheads; a hint helps. |
| 4 | `flaky` | Flaky patches: no / winter or AC only / sometimes / often | Dry score (ignored when oil ≥ 3). Dryness concern. Compromised Barrier state. | Mostly fine. "Winter" means little in Bangladesh's short, mild cold season; "AC" is the real trigger for many users. Flaking around the nose and eyebrows can also be seborrhoeic dermatitis, which is not dryness (healthcare review). |
| 5 | `concerns` (multi, max 3) | Pick up to 3 worries, or "fine" | +3 per selection. `validate_concerns` down-weights selections that contradict behaviour. Aging is hidden under 28. | Self-diagnosis vocabulary, though the labels are reasonably plain. "Dark spots / Uneven tone" mixes post-pimple marks with patches such as melasma. Dehydration cannot be selected. No Banglish hints. |
| 6 | `plain_text_input` | Describe your skin in your own words | Keyword scoring (max +4 per concern). The `red_flag` group is seeded but not yet used (E-2). | Substring matching: "tired" matches `red`, and "old acne" scores as active acne (`docs/archive/corpus-triage.md` Q1, Q2). It is the only channel for red flags, so it must stay. |
| 7 | `reaction` | How skin reacts to new products | Sensitivity score (+1, +2, +3). Sensitized and Compromised Barrier states. Gates acids and vitamin C (`reaction_safe`). | The `redness` option says "redness, bumps **or breakouts**". Breakouts are an acne or comedogenicity signal, not sensitivity, so acne-prone users get routed into "sensitive" and lose acids. It also ignores heat and sweat triggers, which matter in our climate. |
| 8 | `age_group` | Under 20 / 20–27 / 28–35 / 35 or older | Aging and pigmentation boosts for 28+. The aging gate. | **The "28–35" and "35 or older" labels overlap at 35.** The default `adult_25_35` matches no branch (E-8), so a skipped age silently behaves like "under 28". The `teen` band raises the D-7/S-9 age-gate question. |
| 9 | `experience` | Current routine: none / face wash / a few / full | Beginner mode. Salicylic acid strength. Sensitized versus Compromised Barrier. | Fine. Keep it. |
| 10 | `sleep` | Hours of sleep | Dullness and dark circles (weight 1). Dullness cause. | Weakest signal by the engine's own weights. Self-reported sleep is noisy. It costs a full step. |
| 11 | `sun_exposure` | Indoors / 1–2 h / most of the day | Pigmentation (+1 or +2). Dullness. SPF text. | Fine. Add "commute by rickshaw, bus or on foot counts". |
| 12 | `skin_goals` (multi) | Goals for Phase 3 | Routine goals only. Not used for type, state or concerns. | It doesn't affect the analysis. It fits better on the result page, after the user has seen their plan. |

**Missing:** pregnancy and breastfeeding (D-3/E-3, a safety gap), and any measure of dark-mark tendency, the most important risk modifier for our users (see §3.4).

---

## 3. Evidence by domain

### 3.1 Oiliness

| Finding | Source | Confidence |
|---|---|---|
| Self-reported skin type is a loose predictor of measured sebum. Many people under- or over-estimate, and agreement weakens with age and in combination skin. | Search summaries of Sebumeter comparison studies, e.g. [PMC10483949](https://pmc.ncbi.nlm.nih.gov/articles/PMC10483949/), [PubMed 31562649](https://pubmed.ncbi.nlm.nih.gov/31562649/) | Medium |
| A short validated self-report scale exists: Baumann's 6-item Skin Oiliness Scale correlated with Sebumeter readings at r ≈ 0.54 (n = 100). Its items include behaviour such as how often you wash your face. | [Baumann et al. 2014, J Cosmet Dermatol Sci Appl](https://file.scirp.org/Html/3-1050227_43949.htm) | Medium (abstract-level) |
| Facial sebum is highest in summer and in warm cities, and varies by T-zone and U-zone. | [Youn et al. 2005, Skin Res Technol](https://pubmed.ncbi.nlm.nih.gov/15998330/), [Korean males seasonal study](https://pubmed.ncbi.nlm.nih.gov/25351787/) | Medium |
| A blotting-paper or tissue test is widely used in consumer advice. **I found no validation study for the blotting-paper self-test itself.** | none | UNVERIFIED |
| Single-day observation is distorted by sweat, sun and exercise. | [Healthline skin-type test](https://www.healthline.com/health/beauty-skin-care/skin-type-test%23determining-type) | Low (consumer source) |

**Takeaway:** anchor oiliness to a concrete midday check, name the zones (forehead and nose versus cheeks), and tell users how to tell oil from sweat. Treat the answer as a medium-strength signal, as the engine already does.

### 3.2 Dryness and dehydration

| Finding | Source | Confidence |
|---|---|---|
| In an Asian multi-city study, winter (cold, dry) skin showed lower hydration and higher water loss than summer skin. | [Skin Res Technol 2014 summary](https://pubmed.ncbi.nlm.nih.gov/24602131/) | Medium |
| "Tight but oily later" (dehydrated oily skin) is a clinical idea, not a validated questionnaire construct. The engine's Dehydrated state is our own rule. | none found | UNVERIFIED (flag for L-3 dermatologist review) |

**Takeaway:** keep `after_wash` and `flaky`. Replace "winter" with "in AC or in the cooler months", which matches how dryness happens in Bangladesh.

### 3.3 Sensitivity

| Finding | Source | Confidence |
|---|---|---|
| Expert consensus (IFSI special interest group, Delphi method): sensitive skin means unpleasant sensations (stinging, burning, pain, itch, tingling) in response to stimuli that should not cause them. The skin can look normal or red. | [Misery et al. 2017, Acta Derm Venereol](https://www.medicaljournals.se/acta/content/abstract/10.2340/00015555-2397) | High |
| The Sensitive Scale-10 (SS-10) was validated in 2,966 people across 11 countries. The 10-item form was preferred over the 14-item form. | [Misery et al., Acta Derm Venereol 94(6)](https://www.medicaljournals.se/acta/content/abstract/10.2340/00015555-1870) | High |
| BoSS (Burden of Sensitive Skin) has 14 items scored 0–4 across personal care, daily life and appearance. It measures quality of life, not *whether* skin is sensitive. One Thai study found SS-10 more accurate than BoSS at diagnosis. | [Misery et al. 2018](https://www.pubmed.gov/30022546/), [Thai cut-off study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11986799/) | Medium |
| Self-declared sensitive skin: about 31% in Asia (meta-analysis), and about 28% of men and 37% of women in an Indian phone survey. Questionnaire surveys may over-estimate it. | [Chen et al. meta-analysis](https://pubmed.ncbi.nlm.nih.gov/31869523/), [Indian population study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6391320/) | Medium |
| Hot, humid climates can increase sweat-related irritation (expert opinion). In surveys, *low* humidity and cold were reported as triggers more often than high humidity. | [Frontiers in Medicine 2019](https://www.frontiersin.org/articles/10.3389/fmed.2019.00029), [PMC12419229](https://pmc.ncbi.nlm.nih.gov/articles/PMC12419229) | Low to Medium |

**Takeaway:** one item can't replicate SS-10, and SS-10 wording must not be copied. Rewrite our single item around **sensations** (stinging, burning, itch) to match the consensus definition, and remove "breakouts" from it. SS-10 itself is copyrighted research material; licensing for commercial use is UNVERIFIED, so don't embed it.

### 3.4 Skin tone and dark-mark (PIH) risk

| Finding | Source | Confidence |
|---|---|---|
| Fitzpatrick skin type (FST) was built in the 1970s to estimate sunburn and tanning response, not skin colour or ethnicity. It is often misused as a proxy for race. | [Ware et al. 2020, Cutis](https://mdedge.com/content/racial-limitations-fitzpatrick-skin-type) | High |
| FST handles types IV–VI poorly. It does not capture baseline pigmentation, undertone or inflammatory response. Asian patients are usually lumped into IV–V. | [StatPearls, Fitzpatrick Classification](https://www.ncbi.nlm.nih.gov/books/NBK557626/), [BVS review](https://docs.bvsalud.org/biblioref/2018/05/883824/2011_193-ing.pdf) | Medium |
| A dermatologist treating South Asian patients reports that most South Asian skin, even very fair skin, has a high incidence of post-inflammatory hyperpigmentation (PIH). They take a history instead of relying on FST. | [Dermatology Times, "Many faces of South Asia"](https://dermatologytimes.com/view/many-faces-south-asia) | Low (practitioner opinion) |
| The Roberts Skin Type Classification adds a hyperpigmentation scale (H0–H6) and a scarring scale to Fitzpatrick and Glogau, because FST "does not address" pigmentation or scarring risk. It is clinician-scored and not independently validated. | [Roberts 2008, J Drugs Dermatol](https://jddonline.com/articles/dermatology/S1545961608P0452X), [Dermatol Clin 2009 review](https://pubmed.ncbi.nlm.nih.gov/19850202/) | Medium |
| In a 2002 survey of acne patients with skin of colour, dark marks after acne were found in about 65% of Black, 53% of Hispanic and 47% of Asian patients. PIH is often more distressing than the acne itself. | [Taylor et al. 2002, J Am Acad Dermatol](https://pubmed.ncbi.nlm.nih.gov/11807471/) (figures via [Davis & Callender review](https://pmc.ncbi.nlm.nih.gov/articles/PMC2921746)) | Medium |
| The Monk Skin Tone scale (10 shades, CC BY 4.0) was built for camera and AI fairness. It is a colour scale, not a risk scale. | [Google blog](https://blog.google/products/search/monk-skin-tone-scale/), [Wikipedia](https://en.wikipedia.org/wiki/Monk_Skin_Tone_Scale) | High |

**Takeaway:** for skincare decisions, the useful construct is "**do marks linger after a pimple, bite or scratch heals?**". That is the H-axis idea, asked as behaviour. A Fitzpatrick burn/tan item would put almost all of our users in IV–V and tell the engine little. If the owner still wants a colour measure, take it from the camera (Monk-style tone from FC-2) rather than asking for it.

### 3.5 Photoaging and age

| Finding | Source | Confidence |
|---|---|---|
| Glogau's 4 types: no wrinkles, wrinkles with movement, wrinkles at rest, and wrinkles throughout. Typical ages: type II from mid-30s, type IV 60+. It is clinician-scored. | [Glogau 1996](https://pubmed.ncbi.nlm.nih.gov/8948530/), [DermNet](https://dermnetnz.org/site-age-specific/wrinkles.html) | Medium |

**Takeaway:** for 18–35 users, Glogau adds nothing an age band and the "fine lines" concern don't already cover. Don't add it. Fix the overlapping age labels instead.

### 3.6 Lifestyle, climate and safety

| Finding | Source | Confidence |
|---|---|---|
| Dhaka's monsoon humidity averages about 80–88% (yearly about 75%). The UV index is extreme (11+) from about April to August. | [Climate of Dhaka](https://en.wikipedia.org/wiki/Climate_of_Dhaka), [Weather2Travel](https://weather2travel.com/bangladesh/dhaka/climate/?Units=1) | Medium |
| Retinoids (including OTC retinol and adapalene) and hydroquinone should be avoided in pregnancy. Azelaic acid is thought to be safe. | [AAD pregnancy skin care](https://www.aad.org/public/everyday-care/skin-care-secrets/routine/pregnancy-skin-care), [AAD acne in pregnancy](https://aad.org/treating-pregnancy) | High |
| Self-reported sleep as a skin predictor in our age group | none | UNVERIFIED |

---

## 4. How other apps ask (high level)

No brand wording is reproduced here.

- **Baumann / Skin Type Solutions:** a long quiz (dozens of items) across 4 axes: oily/dry, sensitive/resistant, pigmented/non-pigmented, wrinkle-prone/tight. Its pigment axis is the closest commercial parallel to our dark-mark item. **The questionnaire is copyrighted, the system is patented and the type icons are trademarked, all licensed through Skin Type Solutions.** Do not copy items or the 16-type framing. ([J Cosmet Sci 2024](https://library.scconline.org/v075n05/96), [STS site](https://skintypesolutions.com/blogs/skincare/how-was-the-skin-type-quiz-validated); High that it is licensed, Medium on who owns which mark)
- **Curology:** a short quiz (up to about 15 items) about concerns and medical history, plus selfies reviewed by a licensed provider. Medical history covers safety screening. ([Curology blog](https://curology.com/blog/the-science-behind-our-skincare-quiz-why-it-works); Medium. Whether it asks about pregnancy is UNVERIFIED.)
- **Olay Skin Advisor:** a selfie with a quality check, plus a few questions on age, routine and concerns. It outputs a "skin age". Reviewers report results that change between selfies. ([NVIDIA dev blog](https://developer.nvidia.com/blog/new-ai-app-provides-personalized-skin-care-evaluation/), [Bustle](https://www.bustle.com/p/the-olay-skin-advisor-can-tell-which-products-you-need-just-from-a-selfie-42006); Medium)
- **e.l.f., Murad, bareMinerals and similar:** 5–10 tappable items covering type, concerns, current routine and age or birthday, then a product routine. ([e.l.f.](https://elfcosmetics.com/blogs/the-elf-word/skincare-finder-quiz); Low to Medium)
- **Common patterns:** a "how does skin feel some time after washing" item, a T-zone versus all-over shine split, a concerns grid, current routine, and age. Medical-grade services add medical history. **Our behavioural after-wash plus later-shine pair is already in line with the industry. Our gaps are safety (pregnancy) and pigment risk.** (Low: pattern observed across consumer quizzes in [Healthline](https://www.healthline.com/health/beauty-skin-care/skincare-quiz-whats-your-skin-type) and [mindbodygreen](https://mindbodygreen.com/articles/skin-type-quiz).)

---

## 5. Proposed questionnaire (12 items)

Rule used: **keep existing POST names and values wherever the meaning is unchanged**, so old `raw_input` rows and the corpus still run. 🟨 = owner decision. 🩺 = `healthcare-reviewer` and L-3 dermatologist review.

### Q1 After wash: `after_wash` (existing, required)

- **Wording:** "Wash your face with your usual face wash and pat dry. Before putting anything on, how does it feel?" Hint: "If your face wash is a bar soap, tightness may come from the soap."
- **Options:** Tight or rough (*tan tan lage*) → `tight` · Comfortable → `normal` · Already oily → `oily`.
- **Why:** same construct, clearer timing, and it names the soap confounder.
- **Corpus:** wording only, no case changes.

### Q2 Midday shine: `after_hours` (existing name, new wording)

- **Wording:** "Around midday on a normal day, press a tissue on your forehead, nose and cheeks. What do you see?" Hint: "Sweat dries clear. Oil leaves a see-through greasy spot. Answer for a normal day, not right after the gym or a long time in the sun."
- **Options:**
  - Nothing, and skin feels tight or dry → `dry`
  - Little or no oil anywhere → `normal`
  - Oil on forehead and nose only → `oily_tzone`
  - Oil on forehead, nose **and** cheeks (*mukh telte*) → `very_oily`
- **Required.**
- **Why:** this replaces the impossible "2–3 hours, no products" instruction with the midday blotting check that SA-3 asked for. It separates sweat from oil, which matters at about 80% humidity, and keeps the 4 values exactly.
- **Corpus:** none. 🟨 D-4: if a Normal type is added, `normal` here plus `pores=not_visible` plus `flaky=no` is the natural Normal route. That would need new B-category cases.

### Q3 Pores: `pores` (existing, recommended)

- **Wording:** keep. Add the hint "Look in a mirror in daylight. Tiny dots, not blackheads."
- **Options:** unchanged.

### Q4 Flaking: `flaky` (existing, recommended)

- **Wording:** "Do you get dry, flaky patches?"
- **Options:**
  - Never → `no`
  - Only in AC or in the cooler months → `seasonal`
  - Sometimes through the year → `sometimes`
  - Often (*shukno*, peeling) → `yes_often`
- **Why:** "winter" changed to "AC or cooler months" to fit the Bangladeshi context.
- 🩺 Flaking mainly at the sides of the nose and eyebrows can be seborrhoeic dermatitis. Consider a red-flag hint (E-2).

### Q5 Sensitivity: `reaction` (existing name, reworded)

- **Wording:** "When you use a new product, or after sweat or sun, does your face sting, burn or itch?"
- **Options:**
  - Rarely or never → `fine`
  - Sometimes, mildly → `slight`
  - Often, with redness → `redness`
  - Very easily; many products burn (*jala kore*) → `burning`
- **Why:** this matches the consensus definition (sensations rather than breakouts). **"Breakouts" is removed from the `redness` option** so acne-prone users stop being labelled sensitive. Adding sweat and sun covers the triggers that matter in our climate.
- **Corpus:** the values are unchanged, so no expectation changes. Add 2 G-category cases: acne-prone with `reaction=fine` and with `slight`. 🩺 The meaning of the stored values shifts slightly.

### Q6 Dark-mark tendency: `mark_tendency` (NEW, recommended)

- **Wording:** "When a pimple, insect bite or scratch heals, what is usually left?" Hint (Banglish): *"dag thake?"*
- **Options:**
  - No mark → `none`
  - A light mark that fades within a few weeks → `fades`
  - A dark brown or black mark that stays for months (*kalo dag*) → `lingers`
  - Not sure → `unsure`
- **Engine (proposal):**
  - `lingers`: prefer PIH-gentle actives (niacinamide, azelaic acid) over strong acids or peels, start strengths low, add a "protect from dark marks" SPF note, and give pigmentation +1 **only if** acne or pigmentation is already selected or detected (inform rather than forbid).
  - `unsure`: treat as `fades`.
- **Why:** this is the "skin-tone question for dark-mark risk" from SA-3, asked as behaviour because FST does not predict PIH in South Asian skin (§3.4).
- 🟨 It replaces the Fitzpatrick-style item named in SA-3. 🩺 Rule weights.
- **Corpus:** new category (about 8 cases): each value × {acne-oily, pigmentation, sensitive, none-selected}, plus "lingers + phased mode".

### Q7 Concerns: `concerns` (existing multi, max 3)

- **Wording:** keep the grid and add Banglish hints:
  - Pimples (*brono*)
  - Dark spots or marks left by pimples (*dag*)
  - Dull or tired (*nistej*)
  - Dry or peeling (*shukno*)
  - Too oily (*telte*)
  - Redness or irritation
  - Dark circles
  - Blackheads or whiteheads
  - Fine lines (28+)
  - My skin is fine
- **Why:** plain-language labels. The pigmentation label now points at post-pimple marks. Patches such as melasma go to free text and the red-flag route (🩺).
- **Corpus:** none (values unchanged).

### Q8 Age: `age_group` (existing, recommended)

- **Wording:** keep.
- **Options:**
  - Under 20 → `teen`
  - 20–27 → `adult_20_27`
  - **28–34** → `adult_28_35`
  - **35 or older** → `adult_35_plus`
  - Prefer not to say → `unknown` (NEW value)
- **Why:** fixes the overlap at 35. Gives E-8 a real `unknown` value. `unknown` must keep the aging gate **closed** and add no age boosts.
- 🟨 D-7 decides whether to keep `teen`.
- **Corpus:** add F-category cases for `unknown` and for a missing age. Assert that aging is never in the top 3 for either.

### Q9 Sun: `sun_exposure` (existing)

- **Wording:** "How long are you outside in daylight on a normal day? Commuting by rickshaw, bus or on foot counts."
- **Options:** unchanged.
- **Why:** clearer.

### Q10 Routine: `experience` (existing, recommended)

- Unchanged.

### Q11 Pregnancy: `pregnancy` (NEW, optional) 🟨 D-3, 🩺

- **Wording:** "Are you pregnant or breastfeeding? This only changes which ingredients we suggest."
- **Options:** Yes → `yes` · No or not applicable → `no` · Prefer not to say → `prefer_not`.
- **Engine:**
  - `yes`: E-3 filter. No `pregnancy_safe=False` ingredient appears in either mode; the next safe alternative is used.
  - `prefer_not`: no filter, but show `caution` text on retinoids (owner and healthcare to confirm).
- **Why:** closes the safety gap (AAD, §3.6). It is asked of everyone, because gender isn't collected.
- **Corpus:** new category (about 6 cases): `yes` × {standard, phased} × {aging 28+, pigmentation, acne}. Assert that retinol and hydroquinone-class keys are absent.

### Q12 In your words: `plain_text_input` (existing, optional)

- **Wording:** keep, and add a line: "Mention any medicines or creams a doctor gave you."
- **Why:** it is the only route for red flags (E-2). It depends on E-13, word-boundary matching (triage Q2).

### Removed from the quiz

- **`sleep`**: lowest-weight signal (1). The engine keeps reading it when present (legacy rows), but it must leave `recommended_fields`, or every new user takes a +5 confidence penalty. 🟨 Option: ask it as a one-tap follow-up only when dullness or dark circles is selected. That would be a 13th item for those users.
- **`skin_goals`**: move to the result or dashboard page ("Set your goals"). The engine already accepts it, so no logic change.

**Item count:** Q1–Q12 = 12, with 3 optional.

---

## 6. Camera-only mode: the 3 essential questions

1. **`after_wash`.** The engine requires it, and a camera cannot sense tightness. It drives the Dehydrated state.
2. **`reaction` (sensations).** A camera can see redness but not stinging or burning. This answer gates acids and vitamin C, and drives Sensitized and Compromised Barrier.
3. **`pregnancy`.** It can never be inferred from a photo, and it is the only hard safety filter.

The camera supplies `after_hours` (shine map), plus pores and visible dark spots. `age_group` defaults to `unknown`, which keeps the aging gate closed. `mark_tendency` defaults to `unsure`; visible dark spots from FC-3 can raise pigmentation but cannot show *tendency*.

🟨 If the owner wants pregnancy outside the "3", swap in `mark_tendency`.

---

## 7. Migration impact on the engine and corpus

- **`logic.py` inputs:**
  - Add the optional `mark_tendency` (`none`/`fades`/`lingers`/`unsure`) and `pregnancy` (`yes`/`no`/`prefer_not`).
  - Add `unknown` to `age_group`, and change the default from `adult_25_35` to `unknown`.
  - Remove `sleep` from `recommended_fields`. Keep the scoring for when it is present.
  - The new fields use defaults and must **not** be added to `recommended_fields`, so the confidence of old rows doesn't change.
  - Pregnancy filtering needs E-4 (ingredient keys) first.
  - Layering stays intact: all new rules live in `logic.py`/`routine.py` with no ORM, and ingredient flags come through `db_access.py`.
- **Stored `raw_input`:** a dict-of-lists of POST values. Every existing field keeps its name and values, so `my_routine` regeneration still works. Old rows simply lack the new keys and get the safe defaults.
  - Caveat 1: old rows answered the *old* wording of `after_hours` and `reaction`. Same values, slightly different meaning. That's acceptable, but consider storing a `questionnaire_version` key in `raw_input` from now on (no migration needed: it is JSON).
  - Caveat 2: a regenerated routine for an old row has no pregnancy answer, which is the same as today.
- **Multi-value rule:** none of the new fields are multi-value. `concerns` keeps `getlist`/`setlist`.
- **Corpus (206 cases):** no existing expectation should change, because inputs are identical. New cases:
  - about 8 for dark-mark tendency;
  - about 6 for pregnancy;
  - 2–3 for age `unknown` and missing age;
  - 2 for acne with low reactivity;
  - 1–2 for "sleep absent → no penalty".
  - If D-4 is decided, B-category Normal cases on top.
- **SA-1 matrix:** single-choice combinations go from about 110k to about 332k (sleep ×4 removed, mark ×4 and pregnancy ×3 added; age ×5 if `unknown` is enumerated, giving about 415k). The outcome grouping keeps the review sheet small, but the export run time grows.
- **Templates:** `skin_form.html` (skin design language), `confirm.html` (shows the new answers), and the result page (goals moved there). Use no `{% url %}` for routes that don't exist yet.

---

## 8. Open questions for the owner

1. 🟨 Accept the **dark-mark tendency item instead of a Fitzpatrick burn/tan item** (SA-3 says "Fitzpatrick-style")? Skin colour would come from the camera.
2. 🟨 **D-3:** confirm the pregnancy item, and what `prefer_not` does (no filter plus caution text, or the safe filter by default). Add "trying to conceive"?
3. 🟨 **D-4:** add Normal via `after_hours=normal` + `pores=not_visible` + `flaky=no`?
4. Drop **sleep** entirely, or ask it only when dullness or dark circles is selected?
5. Move **skin goals** to the result page: OK?
6. 🟨 **D-7:** keep the `teen` band, given the 18–35 target and PDPO profiling rules?
7. 🩺 Dark-mark rule weights, the seborrhoeic-dermatitis hint and the melasma routing go to the `healthcare-reviewer` and the L-3 dermatologist.
8. Store a `questionnaire_version` in `raw_input`?

---

## 9. Sources

Several NCBI/PMC pages blocked automated reading during this research. For those, the claims rest on abstracts and search summaries, and are marked Medium.

- Misery L et al. 2017. Definition of sensitive skin (IFSI SIG). Acta Derm Venereol. https://www.medicaljournals.se/acta/content/abstract/10.2340/00015555-2397
- Misery L et al. Sensitive Scale-10 validation. Acta Derm Venereol 94(6). https://www.medicaljournals.se/acta/content/abstract/10.2340/00015555-1870
- Misery L et al. 2018. BoSS questionnaire. https://www.pubmed.gov/30022546/
- Thai sensitive-skin cut-offs (SS-10 vs BoSS). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11986799/
- Prevalence of self-declared sensitive skin, meta-analysis. https://pubmed.ncbi.nlm.nih.gov/31869523/
- Sensitive skin in the Indian population. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6391320/
- Sensitive skin review, Frontiers in Medicine 2019. https://www.frontiersin.org/articles/10.3389/fmed.2019.00029
- Expert statement, sensitive skin (2025). https://pmc.ncbi.nlm.nih.gov/articles/PMC12419229
- Baumann L et al. 2014. Skin Oiliness Scale. https://file.scirp.org/Html/3-1050227_43949.htm
- Baumann Skin Type licensing, J Cosmet Sci 2024. https://library.scconline.org/v075n05/96
- Skin Type Solutions, quiz validation and licensing (company site). https://skintypesolutions.com/blogs/skincare/how-was-the-skin-type-quiz-validated
- Polish BSTQ validation (research-use consent). https://www.termedia.pl/Baumann-Skin-Type-Questionnaire-BSTQ-creation-and-validation-of-the-Polish-language-version-part-one,7,55953,1,0.html
- Self-perceived versus measured sebum. https://pmc.ncbi.nlm.nih.gov/articles/PMC10483949/
- Thai women, sebum, pores and hydration. https://pubmed.ncbi.nlm.nih.gov/31562649/
- Youn et al. 2005, regional and seasonal sebum. https://pubmed.ncbi.nlm.nih.gov/15998330/
- Seasonal skin parameters, Korean males. https://pubmed.ncbi.nlm.nih.gov/25351787/
- Asian women, winter versus summer skin. https://pubmed.ncbi.nlm.nih.gov/24602131/
- Ware OR et al. 2020. Racial limitations of Fitzpatrick skin type, Cutis. https://mdedge.com/content/racial-limitations-fitzpatrick-skin-type
- StatPearls, Fitzpatrick classification. https://www.ncbi.nlm.nih.gov/books/NBK557626/
- Asian skin phototype review. https://docs.bvsalud.org/biblioref/2018/05/883824/2011_193-ing.pdf
- Dermatology Times, South Asian skin roundtable. https://dermatologytimes.com/view/many-faces-south-asia
- Roberts WE 2008. Roberts Skin Type Classification. https://jddonline.com/articles/dermatology/S1545961608P0452X
- Skin type classification systems old and new, 2009. https://pubmed.ncbi.nlm.nih.gov/19850202/
- Taylor SC et al. 2002. Acne vulgaris in skin of color. https://pubmed.ncbi.nlm.nih.gov/11807471/
- Davis EC, Callender VD. PIH review. https://pmc.ncbi.nlm.nih.gov/articles/PMC2921746
- Monk Skin Tone scale. https://blog.google/products/search/monk-skin-tone-scale/ and https://en.wikipedia.org/wiki/Monk_Skin_Tone_Scale
- Glogau RG 1996. Aesthetic and anatomic analysis of the aging skin. https://pubmed.ncbi.nlm.nih.gov/8948530/
- DermNet, wrinkles. https://dermnetnz.org/site-age-specific/wrinkles.html
- AAD, pregnancy skin care. https://www.aad.org/public/everyday-care/skin-care-secrets/routine/pregnancy-skin-care
- AAD, acne treatment in pregnancy. https://aad.org/treating-pregnancy
- Climate of Dhaka. https://en.wikipedia.org/wiki/Climate_of_Dhaka
- Weather2Travel, Dhaka climate. https://weather2travel.com/bangladesh/dhaka/climate/?Units=1
- Curology, quiz method. https://curology.com/blog/the-science-behind-our-skincare-quiz-why-it-works
- Olay Skin Advisor (NVIDIA). https://developer.nvidia.com/blog/new-ai-app-provides-personalized-skin-care-evaluation/
- Olay Skin Advisor (Bustle). https://www.bustle.com/p/the-olay-skin-advisor-can-tell-which-products-you-need-just-from-a-selfie-42006
- e.l.f. skincare quiz. https://elfcosmetics.com/blogs/the-elf-word/skincare-finder-quiz
- Healthline, skin type test. https://www.healthline.com/health/beauty-skin-care/skin-type-test%23determining-type
- Healthline, skin type quiz. https://www.healthline.com/health/beauty-skin-care/skincare-quiz-whats-your-skin-type
- mindbodygreen, skin type quiz. https://mindbodygreen.com/articles/skin-type-quiz
