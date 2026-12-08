# RS-2 — Clinical evidence per ingredient, and disagreements with the seed

> **Status:** research input for the dermatologist review (SA-1 / L-3). It does not decide anything clinically.
> **Audited:** `app/skin/management/commands/load_initial_data.py` (September 2026 review state), `app/skin/routine.py`, and the routine builders it depends on in `app/skin/logic.py` (`_build_phased_routine`, `_build_standard_routine`).
> **Method:** web search of peer-reviewed reviews, dermatology society pages (AAD), and regulator positions (EU SCCS / EUR-Lex, US FDA, Bangladesh BSTI). Every claim has a confidence level. **High** means a regulator, guideline or meta-analysis. **Medium** means a peer-reviewed narrative review or several small trials. **Low** means small or industry-linked studies, or mechanism only. **UNVERIFIED** means no source was found in this pass.
> **Population assumed:** Bangladeshi users aged 18–35, mostly Fitzpatrick III–V, humid climate, UV index 9–11 from March to October.
> **Date:** 2026-12-09.

---

## 1. Summary

1. **Salicylic acid leaks past its own seed row.** `logic.py` gives every Oily, non-dehydrated, non-sensitive user a "Salicylic Acid 0.5–1%" **cleanser**, morning and night, from the start of the routine. The seed row says PM only, `phase_min` 3 and `pregnancy_safe=False`. Because the cleanser is plain text and not tied to the `salicylic_acid` key, pregnancy routing (E-3) will not catch it. Severity: **safety**.
2. **Retinol and salicylic acid can land on the same night.** A non-beginner with both acne and aging in their top concerns gets "Salicylic Acid 1–2% toner" and "Retinol 0.025%" stacked in the night serums. The seed's own caution says not to combine exfoliants, and on darker skin irritation is the main route to post-inflammatory hyperpigmentation (PIH). Severity: **safety**.
3. **The acne purge text says "do not stop" even when breakouts get worse.** Most acne routines this engine builds contain no retinoid, so purging is unlikely. Telling someone with skin of colour to push through worsening skin risks PIH. The text should separate purging from irritation and say when to stop. Severity: **safety**.
4. **The guideline first-line acne actives are missing.** The AAD guideline strongly recommends topical benzoyl peroxide (BPO) and retinoids, and over-the-counter (OTC) adapalene 0.1%. The seed has neither. BPO appears only on an avoid list. The engine treats acne with niacinamide, salicylic acid and azelaic acid at 10%, which have weaker evidence. This needs an owner and dermatologist decision.
5. **The dark-circles timeline contradicts the caffeine row.** The popup lists four causes ("pigment, blood vessels…, a hollow…, and lack of sleep") and then says "Caffeine helps the last two", which points to hollowing and sleep. The caffeine caution correctly says it helps puffiness and vascular shadowing. Severity: **accuracy**.
6. **The SPF row needs a skin-of-colour update.** Visible light drives melasma and PIH in Fitzpatrick IV and darker. Tinted sunscreens with iron oxides protect against it and plain UV filters don't. The seed's "a mineral zinc oxide sunscreen is usually better for acne-prone skin" has weak support and often leaves a white cast on III–V skin, which hurts adherence. Severity: **accuracy**.
7. **Azelaic acid 10% is over-sold.** The strongest pigmentation and acne data are for 15–20% prescription strengths. The most common side effect is stinging or burning, so "gentle for sensitive and dry skin" and `sensitivity_safe=True` need a dermatologist's call. `pregnancy_safe=True` is supported. Severity: **accuracy**.
8. **The tranexamic acid row overclaims, and the code comment is wrong.** "Highly effective … particularly relevant for Bangladesh skin tones" goes beyond the topical evidence, which is modest and mostly about melasma. The comment "the oral form is contraindicated" in pregnancy is inaccurate, because oral tranexamic acid is used in obstetric haemorrhage. Keeping the "ask a doctor" flag is still reasonable. Severity: **wording**.
9. **Phased mode delays the first acne-specific active to week 12.** An acne plus sensitivity user gets nothing acne-specific until azelaic acid in Phase 3. The AAD advises early treatment in darker skin to prevent dark marks. The phase lengths need dermatologist review.
10. **Most pregnancy flags are defensible.** Retinol False, arbutin False, tranexamic acid False and azelaic acid True all hold up. Salicylic acid False is stricter than most evidence for low-strength wash-off use. That is acceptable under the "pregnancy is the exception" rule, but the rule should be applied to the salicylic cleanser too (see item 1).

---

## 2. Disagreement table

Severity: **S** = safety, **A** = accuracy, **W** = wording. Source numbers refer to §7.

| # | Seed row / field | Current value | Evidence says | Proposed change | Sev | Conf. | Source |
|---|---|---|---|---|---|---|---|
| 1 | `logic.py` standard-routine cleanser (Oily, not dehydrated, not sensitive) | "Gel cleanser with Salicylic Acid 0.5–1%", AM and PM, from the start of the routine | The seed row says PM, phase 3, pregnancy-flagged. A wash-off salicylic cleanser is low risk but still an active. | Tie the cleanser to the `salicylic_acid` key so the pregnancy and phase rules apply, or make the default cleanser active-free. Engine item, not a seed edit. | S | High (code fact) | Code; [11] |
| 2 | Standard routine, acne plus aging, non-beginner | Salicylic acid toner and retinol on the same night | Stacking irritants raises irritation, and irritation causes PIH in darker skin | Alternate nights, or don't emit retinol when a BHA is present. Add a ConflictPair-style ingredient rule. | S | Medium | [5][6][7] |
| 3 | `ConcernTimeline.acne.popup` / `purge_warning=True` | "may look slightly worse in weeks 1–2 … normal purging … Do not stop." | Purging is tied to turnover-increasing actives (retinoids, acids). Irritation is different and needs a step back. Irritation means PIH risk in skin of colour. | Show the purge text only when a retinoid or exfoliant is in the routine. Otherwise: "If spots appear in new places, or skin burns or stays red, stop the new product and let skin settle." | S | Medium | [5][6][7] |
| 4 | Acne ingredient set | No BPO or adapalene. BPO listed only under avoid (barrier_damage_acne). | AAD guideline strongly recommends topical BPO and retinoids. AAD suggests starting BPO at 2.5%, and lists adapalene 0.1% as OTC (US). | Consider adding BPO 2.5% (wash-off) and adapalene 0.1%, with their pregnancy status. Check Bangladesh OTC status first. | A | High (guideline); local availability UNVERIFIED | [7][8] |
| 5 | `ConcernTimeline.dark_circles.popup` | "Caffeine helps the last two" (hollow, sleep) | Caffeine's plausible effect is on puffiness and vascular shadowing. The ingredient's own caution says the same. | "Caffeine may help puffiness and the bluish shadow from blood vessels." | A | High (internal contradiction); Low (caffeine efficacy) | [20] |
| 6 | `spf.caution` | "A mineral sunscreen with zinc oxide is usually the better choice for reactive or acne-prone skin" | There is no good evidence that zinc oxide is better for acne. Plain mineral filters leave a cast on III–V skin. Iron-oxide tints add visible-light protection for melasma and PIH. | "For dark spots, a tinted sunscreen (iron oxides) protects against visible light as well as UV. Choose a texture you will actually wear every day." | A | Medium–High | [9][10] |
| 7 | `spf.caution` reapply | "every two to three hours" | Standard advice is every 2 hours, and after sweating. Sweat is constant in Bangladesh. | "Every two hours outdoors, and after heavy sweating." | W | Medium | [9] (UNVERIFIED for the exact AAD wording) |
| 8 | `azelaic_acid.why` / `sensitivity_safe` | "gentle for sensitive and dry skin", True | Stinging, burning and dryness are its commonest side effects. Pigment and acne evidence is mostly for 15–20%. | Tone down the wording. Dermatologist to decide `sensitivity_safe`. Say that 10% OTC is milder than the prescription strengths. | A | Medium | [12][13] |
| 9 | `azelaic_acid.targets` | includes `barrier_damage_acne` | No clinical literature uses this category | Keep it as an engine-internal label, but don't present it as evidence-based | W | Low | UNVERIFIED |
| 10 | `tranexamic_acid.why` | "Highly effective … particularly relevant for Bangladesh skin tones" | Topical TXA helps melasma modestly. Oral has the strongest data. Topical calls for more RCTs. | "Can help fade stubborn pigmentation, including melasma. Evidence for creams is promising but smaller than for other options." | W | Medium | [14][15] |
| 11 | `tranexamic_acid` code comment | "the oral form is contraindicated" | Oral TXA is used in obstetric haemorrhage (WOMAN trial). Melasma use is avoided in pregnancy mainly because of clot risk. | Fix the comment. Keep `pregnancy_safe=False` as precaution, because there is no topical pregnancy data. | W | High | [16] |
| 12 | `niacinamide.why` | "safe across all skin states including sensitive and reactive skin" | Well tolerated up to 5%. Some flushing and stinging is reported (the seed's caution admits this). The "sensitivity" target is weakly supported. | Change "safe across all skin states" to "well tolerated by most skin, including sensitive skin" | W | Medium | [17] |
| 13 | `vitamin_c.why` | "most effective brightener for sun-damaged skin" | Moderate evidence. L-ascorbic acid at low pH stings, and irritation risks PIH. It oxidises faster in heat. | "An antioxidant that can brighten and supports sunscreen". Add "store cool, away from light" to the caution. | W | Medium | [18][19] |
| 14 | `retinol.why` | "most evidence-backed anti-aging ingredient" | That is true of tretinoin (prescription). OTC retinol has less data. | "The best-studied anti-aging ingredient family". Add "buffer with moisturiser" for III–V skin. | W | Medium | [21][6] |
| 15 | `retinol` label and caution | 0.025–0.1% | Within the EU cap of 0.3% on the face (Reg. 2024/996). The EU requires a vitamin A intake warning. | No change to the range. Optionally add "contains vitamin A". | W | High | [22] |
| 16 | `salicylic_acid.pregnancy_safe` | False | Low-strength, limited-area topical use is "likely safe". Peels and high-strength or large-area use should be avoided. | Keep False for leave-on use (conservative routing). Dermatologist to decide whether wash-off ≤2% is allowed. | A | Medium | [11] |
| 17 | `lactic_acid.why` vs flags | "Safe for dry skin types" but `dehydrated_safe=False` | Internal inconsistency. FDA: AHAs ≤10% at pH ≥3.5, plus a sunburn alert for 1 week after use. | "Gentler for many dry skin types". Add "keep using sunscreen for a week after you stop". | W | High (FDA) | [23] |
| 18 | `lactic_acid.targets` | includes `comedones` | Little evidence for lactic acid at 5% on comedones | Drop it or keep it at low weight | A | Low | UNVERIFIED |
| 19 | `hyaluronic_acid.caution` | "can pull water out instead of in" | Plausible but not measured (no TEWL study found). Bangladesh is mostly humid, so this applies mainly to AC rooms. | "…it may leave skin feeling tighter. Seal with moisturiser." | W | Low | [24] |
| 20 | `peptides.why` | "effective for 28+ age group" | Small, mostly industry-funded studies | "May support firmness. Evidence is limited." | W | Low | UNVERIFIED |
| 21 | `zinc_pca.why` | "Regulates sebaceous gland activity" | Small studies only | "May help reduce oiliness". Evidence Low. | W | Low | UNVERIFIED |
| 22 | `squalane.why` | "uniquely safe for dry AND acne-prone skin" | Low comedogenicity is plausible, but "uniquely" is an overclaim | Delete "uniquely" | W | Low | UNVERIFIED |
| 23 | `ConcernTimeline.pigmentation` | "8–12 weeks minimum" | PIH in darker skin often takes months to more than a year | "Some fading in 8–12 weeks. Deeper or older marks can take 6–12 months." | A | Medium | [5][6] |
| 24 | `ConcernTimeline.acne.weeks` | 4–6 | Acne treatments are usually judged at about 6–12 weeks | 6–8 weeks for first improvement | A | Medium | [7] (exact AAD figure UNVERIFIED) |
| 25 | Phased plan (logic.py) | First acne active (azelaic acid) at week 12+ | AAD: treat acne early in darker skin to prevent dark marks | Dermatologist to set Phase 1 length (for example 2–4 weeks) for acne plus sensitivity users | S/A | Medium | [7] |
| 26 | Neem and turmeric mask, `for_concerns` | includes `pigmentation` | Turmeric is a documented contact allergen in South Asia and can cause **pigmented** contact dermatitis | Remove `pigmentation` from for_concerns. Keep the patch test. Say plainly that turmeric can cause dark patches in people who react to it. | S | Medium | [25][26] |
| 27 | Tomato and sandalwood mask | Sandalwood "soothes" | Sandalwood oil is a known fragrance allergen. Tomato's acidity stings. | Add sandalwood to the patch-test warning | W | Medium | UNVERIFIED (no source fetched) |
| 28 | Banana, yogurt and oat masks, `benefit` | "Milk/Yogurt lactic acid brightens / resurfaces" | Lactic acid in milk and yogurt is far below cosmetic exfoliant levels | "Softens and soothes". Drop the resurfacing claim. | W | Low | [23] (dose comparison), otherwise UNVERIFIED |
| 29 | Multani Mitti mask `avoid_if` | mixes skin types/states with a concern key ("sensitivity") | Data hygiene. Probably intended. | Confirm with the engine owner that avoid_if accepts concern keys | W | — | Code fact |
| 30 | `AVOID_MAP.pigmentation` | No mention of steroid "mixed creams" | Topical steroid misuse for lightening is common in South Asia | Consider adding "Mixed or 'fairness' creams that contain steroids" | S | UNVERIFIED (no source fetched) | — |

---

## 3. Per-ingredient sections

### 3.1 Niacinamide 5%
- **Concentration:** 2–5% has most of the data. 10–20% is a marketing trend without evidence of extra benefit. No irritation in testing up to 5%. (Medium [17])
- **Targets and evidence:** sebum, 2% over 4 weeks (Medium). Acne, 4–5% gel comparable to clindamycin in small trials (Medium–Low). Hyperpigmentation, by blocking melanosome transfer rather than tyrosinase (Medium). Comedones and dullness (Low). Sensitivity, via barrier support (Low–Medium).
- **Skin of colour:** low irritation, so low PIH risk. A good first active. (Medium)
- **Pregnancy:** no specific concern found. `True` is reasonable. (Low–Medium, by absence of signal)
- **Interactions:** the "vitamin C cancels niacinamide" idea comes from old high-heat, extreme-pH chemistry and is not relevant at room temperature. (Medium [18])
- **Humidity/UV:** not photosensitising.
- **Verdict:** keep the row. Soften "safe across all skin states" (#12).

### 3.2 Salicylic acid 1–2%
- **Concentration:** 0.5–2% OTC. Start with a wash-off product or alternate nights.
- **Evidence:** comedones and acne, second-line and mild (Medium [11]). Oiliness (Low–Medium).
- **Skin of colour:** generally well tolerated in darker skin at OTC strengths. Over-use leads to dryness, then irritation, then PIH. (Medium [5])
- **Pregnancy:** "likely safe at low concentrations and over limited body surface areas". Avoid peels, high strength, occlusion and large areas. (Medium [11]) Seed `False` is conservative. See #1 and #16.
- **Interactions:** don't stack with a retinoid or AHA on the same night (#2). The seed's PM-only timing is not strictly necessary because BHA is only mildly photosensitising, but it is a sensible default.
- **Humidity/UV:** sweat and humidity can increase stinging. Sunscreen is still advised.
- **Verdict:** the row is fine. The engine's AM/PM cleanser and same-night stacking are the problems.

### 3.3 Hyaluronic acid
- **Concentration:** typically 0.1–2%. Molecular weight matters more than percentage. (Low)
- **Evidence:** short-term surface hydration (Medium). Dullness (Low).
- **Skin of colour:** non-irritant.
- **Pregnancy:** True, no concern. (Medium)
- **Humidity:** Bangladesh's ambient humidity is usually high enough for a humectant to work. The "pulls water out" failure is unmeasured (Low [24]).
- **Verdict:** keep. Soften the caution wording (#19).

### 3.4 Ceramides
- **Evidence:** barrier repair and dryness. Ceramide-containing moisturisers are standard of care for barrier care. (Medium; specific source UNVERIFIED in this pass)
- **Skin of colour / pregnancy / interactions:** none relevant.
- **Humidity:** prefer lighter lotion textures in monsoon months, because heavy creams can feel occlusive.
- **Verdict:** keep.

### 3.5 Centella asiatica (cica)
- **Evidence:** wound healing and anti-inflammatory effects, mostly preclinical. Human data are mainly tolerability. (Low–Medium [27])
- **Safety:** no irritation or sensitisation in a human tolerability study. Rare contact allergy (UNVERIFIED).
- **Pregnancy:** topical use has no known concern. True is reasonable. (Low)
- **Verdict:** keep. Fine as a Phase 1 calming ingredient, but "accelerates barrier repair" is stronger than the human evidence.

### 3.6 Panthenol (B5)
- **Evidence:** humectant and barrier support. Moderate evidence in irritated skin. (Medium, specific source UNVERIFIED)
- **Safety:** rare contact allergy. Pregnancy True.
- **Verdict:** keep.

### 3.7 Vitamin C 10%
- **Concentration:** L-ascorbic acid at 10–20% and pH below 3.5 is the most studied form. Derivatives are gentler, with less data. (Medium [18][19])
- **Evidence:** antioxidant photoprotection alongside sunscreen, and modest lightening (Medium). "Most effective brightener" is not supported (#13).
- **Skin of colour:** low pH causes stinging, and irritation risks PIH. `sensitivity_safe=False` is right.
- **Pregnancy:** True, supported. (Medium)
- **Interactions:** niacinamide is fine (#3.1). Alternate with AHA or retinoid if irritated.
- **Humidity/heat:** oxidises faster in heat and light. Bangladesh room temperatures shorten its shelf life. Advise storing it cool and dark. (Medium)
- **Verdict:** AM timing is correct. Soften the wording and add storage advice.

### 3.8 Alpha arbutin 2%
- **Concentration:** EU SCCS says it is safe up to 2% in face cream and 0.5% in body lotion, provided hydroquinone traces are kept as low as possible. The EU wrote these limits into law in Reg. 2024/996. (High [28][22])
- **Evidence:** pigmentation, from small trials (Low–Medium).
- **Skin of colour:** low irritation. A good beginner option. (Medium)
- **Pregnancy:** no human data either way (UNVERIFIED). The hydroquinone-release rationale makes `False` defensible as a precaution.
- **Verdict:** keep. The 2% label matches the regulatory ceiling, so do not suggest higher strengths.

### 3.9 Azelaic acid 10%
- **Concentration:** 15% gel or foam and 20% cream are prescription strengths. 10% is the OTC/cosmetic strength with less data. (Medium [12][13])
- **Evidence:** 20% matched 4% hydroquinone for melasma in a 329-woman RCT (High for 20%). Acne and rosacea data are for 15–20%. For 10%, evidence is Low–Medium.
- **Skin of colour:** a core option for PIH in darker skin. Irritation (erythema, burning) is its main side effect. (Medium [5][6])
- **Pregnancy:** minimally absorbed (3–8%), and widely regarded as acceptable. True is supported. (Medium–High [13][1])
- **Interactions:** none major. Fine with niacinamide.
- **Verdict:** keep as the pregnancy-compatible acne and pigment option. Rewrite "gentle for sensitive skin" (#8).

### 3.10 Tranexamic acid 3–5%
- **Concentration:** topical trials mostly use 2–5%. Often combined with niacinamide. (Medium [15][17])
- **Evidence:** melasma, modest topical effect with high heterogeneity, and "data are still required" for topical use (Medium [14][15]). PIH and dark spots (Low).
- **Skin of colour:** fewer irritant reactions than hydroquinone. (Low–Medium [15])
- **Pregnancy:** no topical pregnancy data (UNVERIFIED). Oral use in pregnancy is a clinical decision. Keeping `False` with "ask a doctor" is reasonable. Fix the code comment (#11). [16]
- **Interactions:** none known topically.
- **Verdict:** wording change (#10). Note that "melasma" as a target implies a diagnosis. The red_flag keyword "melasma pregnancy" already routes some of these users to a doctor.

### 3.11 Zinc PCA
- **Evidence:** sebum reduction in small, mostly cosmetic studies (Low, UNVERIFIED).
- **Safety/pregnancy:** no concern.
- **Verdict:** keep, with modest wording (#21).

### 3.12 Glycerin
- **Evidence:** one of the best-supported humectants (Medium–High, general knowledge; source UNVERIFIED in this pass).
- **Verdict:** keep.

### 3.13 Caffeine
- **Evidence:** small, industry-linked studies. Reviews call for large trials. A plausible effect on puffiness. (Low [20])
- **Skin of colour:** periorbital darkening in South Asian skin is often pigmentary or structural, as the seed's caution correctly says.
- **Verdict:** the row is good. Fix the timeline contradiction (#5).

### 3.14 Retinol 0.025–0.1%
- **Concentration:** EU cap 0.3% on the face (High [22]). Starting at 0.025% twice a week is standard, conservative practice. (Medium)
- **Evidence:** photoaging (Medium for retinol, High for tretinoin). Acne: adapalene, not retinol, is the guideline OTC retinoid [7][8]. Pigmentation: speeds turnover and reduces melanosome transfer (Medium [6]).
- **Skin of colour:** retinoid dermatitis can itself cause PIH. Buffer with moisturiser and go slowly. (Medium [5][6])
- **Pregnancy:** a meta-analysis found no clear increase in malformations, but the authors said the data are not strong enough to justify use. The standard advice is to avoid it, including while breastfeeding (Medium [21]). `False` and the caution are correct.
- **Interactions:** not on the same night as BHA or AHA (#2). Night use is right, because retinol degrades in light.
- **Verdict:** keep. Wording tweak (#14).

### 3.15 Peptides
- **Evidence:** Low, mostly industry studies (UNVERIFIED). **Pregnancy:** no signal. **Verdict:** soften the efficacy claim (#20).

### 3.16 Squalane
- **Evidence:** emollient with low comedogenic potential (Low). **Humidity:** may feel heavy in monsoon, so PM timing is sensible. **Verdict:** drop "uniquely" (#22).

### 3.17 Lactic acid 5%
- **Concentration:** FDA and EU SCCP consider AHAs safe at ≤10% and pH ≥3.5, with a sunburn alert. Sun protection is needed during use and for a week after. (High [23])
- **Evidence:** texture and dullness (Medium). Pigmentation (Low–Medium). Comedones (Low).
- **Skin of colour:** low-strength lactic acid is among the gentler exfoliants. Over-use causes irritation, which causes PIH. (Medium [5])
- **Pregnancy:** ACOG is reported to accept glycolic and azelaic acid. Lactic acid is generally treated the same way. True is reasonable. (Medium; ACOG page could not be fetched, HTTP 402)
- **Verdict:** fix the internal inconsistency (#17).

### 3.18 SPF 30–50
- **Evidence:** daily sunscreen is the backbone of pigment and photoaging care (High). In Fitzpatrick IV skin, iron-oxide tinted formulas protected significantly better against visible-light pigmentation than a non-tinted mineral SPF 50+. (High–Medium [9][10])
- **Skin of colour:** the shade range of tinted products is limited. A workaround is plain sunscreen under an iron-oxide foundation. [10]
- **Pregnancy:** True. Mineral filters are often preferred in pregnancy by consumer guidance (Low).
- **Humidity:** sweat and humidity shorten how long sunscreen lasts. Gel or fluid textures improve adherence.
- **Verdict:** keep the row. Update the caution (#6, #7).

---

## 4. Phased plan check

**Order (logic.py `_build_phased_routine`, routine.py durations).** The plan goes barrier repair (weeks 1–6), then niacinamide (6–12), then azelaic acid (12+). The ordering is sound: the lowest-irritation active comes first and the stinging-prone active comes later. The open question is the **length** of each phase, not the order. For an acne plus sensitivity user, no acne-specific active arrives for 12 weeks. On Fitzpatrick III–V skin, untreated inflammatory acne produces new PIH every week, and the AAD advises early treatment [7]. Needs dermatologist sign-off (§6).

**Internal consistency.**
- `PHASE1_DURATION["has_sensitivity"]` (weeks 1–6) does not match the `sensitivity` timeline (4–6 weeks) or its next-goal text ("After 6 weeks"). Minor. Pick one figure.
- The Phase 2 text in routine.py says niacinamide "safely treats acne, pigmentation, barrier, and oiliness simultaneously". That overstates the acne evidence (§3.1).
- "The sequence exists for a medical reason — trust it" conflicts with the "inform rather than forbid" rule. Suggested replacement: "The order lowers the chance of irritation."
- Code note, outside RS-2 scope: in `_build_standard_routine`, the `if has_barrier_dmg:` branch that adds azelaic acid sits inside the `else` of `if has_sensitivity or has_barrier_dmg`, so it can never run. Reported to the owner for the engine backlog.

**Timelines.**
- acne 4–6 weeks: probably short (#24).
- `purge_warning` on acne: should depend on the actives present (#3).
- pigmentation 8–12 weeks minimum: correct as a minimum, but say that marks on darker skin often take 6–12 months (#23).
- dullness 2–3 weeks and dehydration 1–2 weeks: plausible, Low evidence.
- aging 12+ weeks with no purge: correct. Retinoid dryness ("retinisation") is described properly.
- dark_circles: fix the "last two" error (#5).

---

## 5. Masks and DIY ingredients

The masks were already improved in the September review: lemon removed, patch tests added, and the clay "take off while damp" advice is good. Lemon and lime contain furocoumarins that cause phytophotodermatitis, with hyperpigmentation that can last months. Keeping citrus out of the masks and on the pigmentation avoid list is well supported (High [29][30]). **Baking soda**, another common online "remedy" with an alkaline pH, is correctly absent. Keep it out.

| Ingredient | Evidence / safety on darker skin | Conf. | Source |
|---|---|---|---|
| Multani mitti (Fuller's earth) | Oil absorption is plausible. Over-drying is the main risk, and the seed already handles it. Heavy-metal contamination of loose clays in Bangladesh is unknown. | Low | UNVERIFIED |
| Rose water | Generally mild. Fragrance can irritate sensitised skin. | Low | UNVERIFIED |
| Aloe vera gel | Soothing. The seed's warning about the yellow latex (aloin) is appropriate. Rare allergy. | Low–Medium | UNVERIFIED (search returned no aloe-specific source) |
| Neem | Antibacterial in vitro. Irritation and contact dermatitis possible. Patch test retained. | Low | UNVERIFIED |
| **Turmeric** | A documented contact allergen. Indian reports include **pigmented** contact dermatitis from turmeric and kumkum, with positive patch tests. This is a dark-mark risk for exactly the users this mask is offered to for pigmentation. | Medium | [25][26] |
| Yogurt / milk | Gentle. The "lactic acid brightens" claim is not supported at food concentrations. | Low | [23] by comparison |
| Honey | Well tolerated, with evidence for wounds and burns. Little evidence for cosmetic brightening. | Medium | [31] |
| Oats | Colloidal oatmeal is an established soothing agent. Raw ground oats are a reasonable home version. | Medium | UNVERIFIED in this pass |
| Banana | Emollient feel only. | Low | UNVERIFIED |
| Potato juice | Anecdotal. The seed already says so. Avoid getting it in the eyes when used under the eye. | Low | UNVERIFIED |
| Tomato | Acidic, so it stings. No furocoumarins known, so the phototoxicity risk is low, but the seed's "use indoors" advice is harmless. | Low | UNVERIFIED |
| Sandalwood powder | Traditional. Sandalwood oil is a known fragrance allergen. Patch test. | Low–Medium | UNVERIFIED |
| Egg white | Temporary tightening only. Raw egg near the mouth carries a Salmonella risk, and hygiene advice is already present. Egg allergy. | Medium | UNVERIFIED |
| Cucumber | Cooling, benign. | Low | UNVERIFIED |

**Mask verdicts:**
- **Neem and turmeric:** drop `pigmentation` from `for_concerns`, and say that turmeric can cause dark patches in people who react to it (#26).
- **Tomato and sandalwood:** extend the patch-test warning to sandalwood (#27).
- **Banana, yogurt and oat masks:** drop the "resurfacing" and "brightening" claims (#28).
- **The rest:** acceptable.

---

## 6. Items needing owner decision or dermatologist sign-off

1. **BPO and adapalene (#4).** Whether to add the guideline first-line acne actives, and in what form: wash-off BPO 2.5%, adapalene 0.1%. This needs the Bangladesh OTC or prescription status of adapalene, which is UNVERIFIED. The owner must approve it as a content change (🟨-type). It also brings two pregnancy flags: BPO is generally accepted in pregnancy, and adapalene is avoided, as a retinoid.
2. **Salicylic cleanser routing (#1)** and **ingredient-level stacking rules (#2).** These are engine changes. They need a plan item and should probably fold into E-3 or E-4.
3. **Salicylic acid in pregnancy (#16).** Whether wash-off ≤2% stays blocked or becomes "ask a doctor".
4. **`sensitivity_safe` for azelaic acid (#8).** The dermatologist decides.
5. **Phase lengths for acne plus sensitivity users (§4, #25).**
6. **Purge-text logic (#3).** What exactly users are told to do when skin worsens.
7. **Tinted sunscreen recommendation (#6).** Whether tinted SPF becomes the default for pigmentation users, given the limited shade range for darker skin in the local market.
8. **Steroid "mixed cream" warning (#30)** and wording around mercury creams. Bangladesh-specific risk. BSTI sets a 1 ppm mercury limit (BDS 1382), and NGO testing found most sampled lightening creams above international limits [32][33]. The steroid point is UNVERIFIED and needs a dermatologist source.
9. **Regulator positions.** No DGDA position on any of these cosmetic ingredients was found. Cosmetics standards appear to sit with BSTI. Whether the Drugs and Cosmetics Act 2023 moved oversight to DGDA is UNVERIFIED. Legal review (RS-3) should confirm.
10. **All wording changes (W rows).** Ship as a data migration plus a matching `load_initial_data` update, reviewed by `healthcare-reviewer`, per brief §12.

---

## 7. Sources

1. Cosmetics & Toiletries / consumer summaries of pregnancy skincare (secondary). https://www.goodrx.com/conditions/pregnancy/skincare-product-safety
2–4. Not used (numbering kept stable so the table's source references stay valid).
5. Davis & Callender, "Postinflammatory hyperpigmentation: a review of the epidemiology, clinical features, and treatment options in skin of color", J Clin Aesthet Dermatol 2010. https://pmc.ncbi.nlm.nih.gov/articles/PMC2921758/
6. Review of PIH treatment and retinoid irritation in skin of color (2022). https://pmc.ncbi.nlm.nih.gov/articles/PMC8776661 ; systematic review of PIH treatments in skin of color (2024). https://pmc.ncbi.nlm.nih.gov/articles/PMC11514325/
7. American Academy of Dermatology, "10 tips for clearing acne in darker skin tones". https://www.aad.org/public/diseases/acne/diy/skin-color ; AAD updated acne guidelines news. https://www.aad.org/news/updated-guidelines-acne-management
8. Consensus on acne-associated macular hyperpigmentation. https://pubmed.ncbi.nlm.nih.gov/36924935/
9. "Photoprotection beyond ultraviolet radiation: a review of tinted sunscreens", J Am Acad Dermatol. https://pubmed.ncbi.nlm.nih.gov/32335182/
10. Iron oxides in tinted sunscreen: product analysis and literature review, J Drugs Dermatol. https://jddonline.com/articles/iron-oxides-in-tinted-sunscreen-hyperpigmentation-product-analysis-literature-review-S1545961626P9919X/ ; Dermatology Times, visible light protection in diverse patients. https://www.dermatologytimes.com/view/visible-light-protection-needs-and-strategies-for-diverse-patients
11. Acne and pregnancy clinical review, Cutis 2024. https://doi.org/10.12788/cutis.0951 ; https://mdedge.com/content/acne-and-pregnancy-clinical-review-and-practice-pearls
12. Balina & Graupe, "The treatment of melasma: 20% azelaic acid versus 4% hydroquinone cream". https://pubmed.ncbi.nlm.nih.gov/1816137/ ; azelaic acid product comparison in melasma. https://pubmed.ncbi.nlm.nih.gov/27028014/
13. PDR azelaic acid label (absorption, pregnancy). https://www.pdr.net/drug-summary/Azelex-azelaic-acid-1111 ; Cutis "Acid series: azelaic acid". https://www.mdedge.com/content/acid-series-azelaic-acid
14. Kim et al., TXA in melasma meta-analysis, Acta Derm Venereol 2017. https://pubmed.ncbi.nlm.nih.gov/28374042/ ; Zhang et al. 2018. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6247725/
15. TXA routes meta-analysis. https://pmc.ncbi.nlm.nih.gov/articles/PMC10810386 ; TXA in melasma and PIH review. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12848551/
16. WOMAN Trial Collaborators, tranexamic acid in post-partum haemorrhage, Lancet 2017. https://pubmed.ncbi.nlm.nih.gov/28456509/
17. Niacinamide reviews. https://pubmed.ncbi.nlm.nih.gov/34844552/ ; https://pubmed.ncbi.nlm.nih.gov/41088896/ ; Practical Dermatology. https://practicaldermatology.com/topics/aesthetics-cosmeceuticals/niacinamide-a-multi-functional-cosmeceutical-ingredient/23720/
18. Niacinamide plus vitamin C compatibility (consumer/industry summaries; no primary study found). https://www.healthline.com/health/beauty-skincare/niacinamide-and-vitamin-c
19. Telang, "Vitamin C in dermatology", Indian Dermatol Online J 2013. https://pmc.ncbi.nlm.nih.gov/articles/PMC3673383/ (citation from prior knowledge; not fetched this pass)
20. Eye-cream actives review (caffeine). https://pmc.ncbi.nlm.nih.gov/articles/PMC11175953/ ; multicorrective periorbital treatment study. https://pubmed.ncbi.nlm.nih.gov/38112168/
21. Kaplan et al., first-trimester topical retinoids meta-analysis. https://pubmed.ncbi.nlm.nih.gov/26215715/ ; prospective cohort. https://pubmed.ncbi.nlm.nih.gov/22174426/ ; MotherToBaby. https://mothertobaby.org/
22. Regulation (EU) 2024/996 (vitamin A, arbutin). https://eur-lex.europa.eu/eli/reg/2024/996/oj ; summary. https://www.cosmeticsbusiness.com/complete-guide-to-the-european-unions-new-retinol-law
23. US FDA, Alpha hydroxy acids. https://www.fda.gov/cosmetics/cosmetic-ingredients/alpha-hydroxy-acids ; FDA labeling guidance. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/guidance-industry-labeling-cosmetics-containing-alpha-hydroxy-acids
24. Dermatology Times, cosmeceutical myths (HA and humidity). https://www.dermatologytimes.com/view/cosmeceutical-myths
25. "Curcumin: a contact allergen", J Clin Aesthet Dermatol 2015. https://pubmed.ncbi.nlm.nih.gov/26705440/
26. Turmeric and kumkum contact dermatitis, Indian Dermatol Online J 2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC10373802
27. Topical Centella asiatica in wound healing, Pharmaceutics 2024. https://pubmed.ncbi.nlm.nih.gov/39458583/
28. SCCS opinion on alpha- and beta-arbutin. https://health.ec.europa.eu/publications/safety-alpha-arbutin-and-beta-arbutin-cosmetic-products_en
29. "Phytophotodermatitis: the other 'lime' disease". https://pubmed.ncbi.nlm.nih.gov/10195477/
30. Phytophotodermatitis review. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3772689/ ; phototoxic plants 2024. https://pubmed.ncbi.nlm.nih.gov/39202761/
31. Honey in dermatology review. https://pubmed.ncbi.nlm.nih.gov/24305429/ ; DermNet. https://dermnetnz.org/topics/honey
32. WHO, Mercury in skin lightening products. https://www.who.int/publications/i/item/mercury-in-skin-lightening-products
33. BSTI mercury findings (Financial Express). https://thefinancialexpress.com.bd/national/bsti-finds-dangerously-high-mercury-in-8-whitening-creams ; ESDO follow-up study. https://www.zeromercury.org/wp-content/uploads/2026/04/ESDO_EEB_ZMWG_Report_Follow-up-Study-on-SLPs_Bangladesh.pdf

**Limits of this pass:** the ACOG FAQ returned HTTP 402 and could not be read directly, so ACOG positions are cited secondhand. No primary trials were opened. Figures come from abstracts and review summaries. Rows marked UNVERIFIED need a source before the dermatologist relies on them.
