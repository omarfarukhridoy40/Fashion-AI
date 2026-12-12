# For the dermatologist: what to check, and how

Thank you for reviewing Fashion AI's skin advice. This page takes about five minutes to read. The review itself is two files: the **engine matrix** (every routine the app can give) and the **clinical decisions** list (the judgement calls we made from the literature while waiting for you).

## What the app does

- A Bangladeshi user answers a short skin quiz (15 questions, in English or Bangla), and can optionally use the phone camera for shine, redness and skin-depth bands. The camera is not validated yet and is only used cautiously.
- Free text ("anything else about your skin?") is scanned for words in English, Bangla and Banglish. Some words are **red flags** (signs of infection, severe acne, a possible allergy, a changing mole or a sore that doesn't heal, steroid use and others). A red flag shows a "see a dermatologist" banner and limits the routine to basics: cleanser, moisturiser, sunscreen.
- The app gives a morning and night routine of **ingredients, not brands**. Some users get a **phased plan** (barrier first, actives later, over about 12 weeks) when their skin is reactive or damaged.
- **Pregnancy:** if the user says she is pregnant or breastfeeding, actives that are unsafe or unstudied in pregnancy are swapped out.
- The app never suggests a prescription-only medicine. Doctors on the platform (BMDC-verified) can change a patient's routine, and only they can add a prescription item.
- The app gives no diagnosis. Every result says it is not medical advice.

## 1. The engine matrix (`docs/review/engine_matrix.html`)

Open it in any browser. Each row is **one routine** and the kinds of people who get it: skin types, states, top concerns, how many answer combinations lead to it, and one example answer set.

**Start with the rows marked CHECK** in the "ai prereview" column. An AI did a first pass and flagged these, with a one-line reason; it is only a filter, not a review. Then look at the largest rows (the "share" column), because they reach the most users.

For each row, fill in **doctor's verdict** (OK, CHANGE or WRONG) and **doctor's notes**. The CSV version (`engine_matrix.csv`) has the same columns if a spreadsheet is easier. Send the file back; every change you ask for becomes a content update and a test.

The matrix was regenerated after the Sprint 8 changes, so it shows the routines as they are today.

## 2. The clinical decisions (`docs/review/clinical-decisions.md`)

These are open questions from the last eight sprints. The owner asked us not to wait, and not to add questions for users, so we chose the **safe, evidence-based option** each time from our research notes (`docs/research/RS-2-clinical-evidence.md`, which cites AAD, NICE, the FDA and published trials). Every row is marked **pending dermatologist verification**.

The list has four parts:
- **A.** Decisions the owner made (red flags for moles and sores, pregnancy "prefer not to say", prescriptions, data). Check that the medical side is right.
- **B.** Places where we kept today's behaviour because it is already the safe choice.
- **C.** Changes we made in Sprint 8: wording, phased plans by skin type, the salicylic acid cleanser at night only, more caution when the user isn't sure how her skin reacts, and others.
- **D.** Questions only you can answer, such as prescription strengths and the steroid advice.

Please check **C-10 (steroid creams)** first: our source for it is marked unverified.

## 3. Other things worth a look

- `app/skin/red_flag_words.py`: the mole and sore words, including the rule that catches a mole word and a change word in the same sentence.
- `app/skin/rx_only.py`: the medicines the app treats as prescription-only.
- The Bangla wording is reviewed separately by a native speaker (`docs/review/bangla-review.md`), but tell us if a medical term reads wrong.

## 4. Caution texts for review (owner decisions N-15 and N-16, 12 December 2026)

The owner decided that the app **informs and never blocks**: "we will only set caution, awareness, we don't block things." Every
text below is PROVISIONAL. After the soft launch, please mark each one **keep**, **stronger**, **softer** or **remove**, with a
note. Engine logic does not change with the words; only what the user reads. Where a text says "%(name)s" the app fills in the
ingredient; `[reason]` is the substance's own reason (listed further down).

**Labels** (the short line shown first; amber for "Caution", grey for the rest)

| Label | When | Where |
|---|---|---|
| Caution | A substance not allowed in cosmetics (EU Annex II, Minamata, BSTI), or a restricted ingredient | Checker safety card, API `safety.level_label` |
| Caution: medicine | A prescription medicine in Bangladesh (the S8-6 list) | Same |
| Good to know | Notes such as fragrance allergens, exfoliants, pregnancy, children's rules | Same |
| Nothing flagged | Nothing on the lists in a full, readable list | Same |
| Ask a doctor first | Personal verdict when the reason is pregnancy, a prescription medicine or a red flag | "Is it right for me?" card, Trend check, API `personal.verdict_label` |
| Use with care | Personal verdict for every other caution reason (e.g. an EU-ban ingredient, reactive skin with a strong active) | Same |

**Safety notes (everyone)** — `app/skin/ingredients/verdict.py`, shown on the product and paste pages and in the API

| Code | Text |
|---|---|
| banned_substance | It contains %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. [reason] |
| banned_substance (a retailer's list) | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. [reason] |
| banned_substance (no jurisdiction known) | It contains %(name)s, which is on a regulator's list of substances not allowed in cosmetics. [reason] |
| restricted_rx | It contains %(name)s. [reason] (the reason is the medicine text below) |
| restricted | It contains %(name)s, which is restricted in cosmetics. [reason] |
| name_mentions | The product name mentions %(name)s. [reason] |
| possible match | We think this says %(name)s ("…"). Check the label. |
| banned_product (BSTI notice) | %(regulator)s named this product on %(date)s: [the notice's reason]. Also on the search page: "%(regulator)s named this product on %(date)s." |
| leave_on | It contains %(name)s, not allowed in leave-on products in %(where)s since %(since)s. [reason] (pasted list: "%(names)s: not allowed in EU leave-on products (creams, serums, sunscreens); allowed in rinse-off products such as face wash.") |
| gtk_pregnancy | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. Matters if you are pregnant. |
| gtk_reactive | %(names)s can sting or redden skin that reacts easily. |
| gtk_allergen | %(names)s can cause allergy in some people; the EU requires it to be named on the label. |
| gtk_fragrance | It has added fragrance or essential oils (%(names)s). |
| gtk_exfoliant | %(names)s exfoliates (removes dead skin). Use sunscreen by day. |
| no list | We have no ingredient list for this product, so we can't check it. Look for the list on the pack. |
| no list, whitening cream | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury in some creams sold without a list, and mercury isn't printed on labels. If you use it, buy from a trusted seller and look for the list on the pack. |
| nothing found | We found nothing on the safety lists we check. / …in the names we recognised. We could not read %(count)s. |
| children (under 3) | Checked against the EU rules for children under 3. |

**Personal reasons ("Is it right for me?")** — `app/skin/ingredients/verdict.py`

| Code (label) | Text |
|---|---|
| banned, EU, retailer (Use with care) | Its list includes something not allowed in EU cosmetics (see the safety notes). If your pack lists it too, you may prefer another product. |
| banned, EU (Use with care) | It contains something not allowed in EU cosmetics (see the safety notes). You may prefer another product. |
| banned, other list (Use with care) | It includes something on a regulator's list (see the safety notes). |
| medicine_only (Ask a doctor first) | It contains a prescription medicine. If a doctor prescribed it, use it the way they advised; if not, ask a doctor first. |
| red_flag (Ask a doctor first) | Your answers suggest seeing a dermatologist. It's worth asking them before you add new products. |
| pregnancy (Ask a doctor first) | It has %(names)s, which this app doesn't suggest during pregnancy or breastfeeding. Ask your doctor before using it. |
| reactive_strong (Use with care) | It has an exfoliating acid or another strong active. Your skin reacts easily, and these can sting and redden it. |
| phased (Use with care) | Not yet: your plan repairs your skin barrier first. Strong actives like %(names)s come later, when your plan says so. / Not yet: your plan adds strong actives like %(names)s one phase at a time, when your plan says so. |
| no_list_whitening (Use with care) | The whitening-cream text above. |
| pregnancy_ask | It has %(names)s. Some are best avoided in pregnancy; ask your doctor. |
| fragrance_sensitive | It has %(names)s, which often bother sensitive skin. Patch test first. |
| strong_for_sensitive | %(names)s can be strong for sensitive skin. Start slowly, every other day. |
| drying_alcohol | It has drying alcohol high in the list, which can leave dry or sensitive skin tight. |
| clash | Your routine has %(other)s in the %(slot)s. Use this one in the %(other_slot)s, or on different days. |
| double_strong | Your routine already has %(names)s. Using one or the other is usually enough. |
| pregnant_unchecked | You are pregnant or breastfeeding: ask your doctor about the ingredients we could not check. |

**Substance reasons** — database rows (admin: Safety substances, Children's safety rules), seeded from
`app/skin/ingredient_data/safety.py` and `categories.py`

| Substance | Reason |
|---|---|
| Mercury and its compounds (Minamata Annex A; EU Annex II) | Mercury can damage the kidneys and nerves. |
| Lilial; zinc pyrithione; dibutyl and diethylhexyl phthalate | …: it can harm fertility. |
| Lyral | Lyral, a fragrance: a common cause of skin allergy. |
| Methyldibromo glutaronitrile | A preservative: a strong cause of skin allergy. |
| Hexachlorophene | An antibacterial that can harm the nerves. |
| 4-MBC | A UV filter that may disturb hormones. |
| Five parabens (EU 358/2014) | A paraben without enough safety data. |
| Quaternium-15 | A preservative that releases formaldehyde. |
| Lead acetate | Lead compounds harm the nerves and kidneys. |
| Prescription medicines (S8-6 list; hydroquinone and tretinoin also cite the EU) | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. |
| Steroid creams | A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin and cause acne and marks. |
| MI (leave-on) | The EU does not allow it in leave-on products because it often causes skin allergy. |
| MCI/MI | The EU allows the MCI/MI mix only in rinse-off products because it often causes skin allergy. |
| Under 3: propyl- and butylparaben | in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on products for children under three that contain it have to say on the label that they are not for the nappy area. |
| Under 3: salicylic acid | in the EU it isn't allowed in products for children under three, except shampoos. |
| Under 3: IPBC | in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo. |
| BSTI notices | Named by BSTI on 13 July 2022 for mercury and hydroquinone above the legal limits. / Named by BSTI on 4 August 2026 for mercury above the BDS 1382 limit. |

**Not changed yet (quiz result, not the checker):** the red-flag banner in `app/skin/logic.py` (`RED_FLAG_ADVICE`) still has
commands, for example "Don't use steroid or mixed steroid-antifungal creams: they can make fungal infections worse." IC-9
rewrites the ring-rash line under N-15; the first-aid lines (open skin, a changing mole) wait for your view.

## How to send feedback

Write in the two files directly, or send notes by email with the row id (matrix) or the decision number (for example "C-4"). Nothing you change needs a programmer to understand the medicine: we turn each note into a content update and a test, and send you the new matrix.
