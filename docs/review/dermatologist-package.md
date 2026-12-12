# For the dermatologist: what to check, and how

Thank you for reviewing Fashion AI's skin advice. This page takes about five minutes to read. The review itself is two files: the **engine matrix** (every routine the app can give) and the **clinical decisions** list (the judgement calls we made from the literature while waiting for you).

## What the app does

- A Bangladeshi user answers a short skin quiz (15 questions, in English or Bangla), and can optionally use the phone camera for shine, redness and skin-depth bands. The camera is not validated yet and is only used cautiously.
- Free text ("anything else about your skin?") is scanned for words in English, Bangla and Banglish. Some words are **red flags** (signs of infection, severe acne, a possible allergy, a changing mole or a sore that doesn't heal, steroid use and others). A red flag shows a "see a dermatologist" banner and limits the routine to basics: cleanser, moisturiser, sunscreen.
- The app gives a morning and night routine of **ingredients, not brands**. Some users get a **phased plan** (barrier first, actives later, over about 12 weeks) when their skin is reactive or damaged.
- **Pregnancy:** if the user says she is pregnant or breastfeeding, actives that are unsafe or unstudied in pregnancy are swapped out.
- The app never suggests a prescription-only medicine. Doctors on the platform (BMDC-verified) can change a patient's routine, and only they can add a prescription item.
- The app gives no diagnosis. Every result says it is not medical advice.

## First: the steroid-cream check (IC-9, 12 December 2026)

Please review this first. Steroid creams bought at a pharmacy and used on fungal rashes or on the face to lighten skin are the
biggest local skin harm we know of, and these texts speak to it directly. Every text is yours to judge (owner decisions N-15
"awareness, not alarm" and N-16 "both sides"); mark each **keep**, **stronger**, **softer** or **remove**. Our healthcare
review (12 Dec 2026) checked the benefit line, the ring-shaped-rash line, "not part of the routines", the combination labels,
the red-flag questions and the see-a-doctor lines; **still PROVISIONAL** and worth your closest look: the long-use line (3),
stopping (5), the pregnancy line (7) and the all-no red-flag answer.

- **The list:** 379 topical steroid and steroid-combination products sold in Bangladesh (creams, ointments, lotions, scalp
  lotions and solutions, a gel, a shampoo, sprays, a suspension), with brand, generic names, form, strength and company, each
  from its MedEx page and checked against the raw page on 12 Dec 2026 (`docs/data/steroid-medicines-2026-12-12.csv`, method in
  `docs/data/steroid-medicines-check-2026-12-12.md`). Note: in Bangladesh "Elocon" is econazole + triamcinolone (Amico), not
  mometasone.
- **How it is found:** by the exact brand name ("Fusicort" is not "Fusicort Max") or by a steroid's generic name. A brand word
  inside a pasted ingredient list is never matched; only generic names are.
- **The medicine page** (`/skin/check/m/<id>/`), label "Caution: medicine" (amber):
  1. This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised.
  2. What it may do: It calms itch and redness, usually within days.
  3. What to know: Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible
     blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the
     eyes, long use can raise eye pressure. (PROVISIONAL)
  4. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is.
  5. Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. (PROVISIONAL)
  6. Combination creams list the other ingredients in plain words: "Antifungal (against fungal infections)", "Antibiotic
     (against bacteria)", "Against germs (bacteria and others)" (ornidazole, clioquinol), "Peeling acid (loosens thick, scaly
     skin)" (salicylic acid), "Retinoid (a vitamin A medicine)" (tretinoin, tazarotene), "Skin-lightening medicine"
     (hydroquinone), "Vitamin D-like medicine" (calcipotriol). No advice is attached.
  7. A cream with tretinoin, hydroquinone or tazarotene also says: Not suggested in pregnancy. If you are pregnant, could
     become pregnant or are breastfeeding, the doctor who prescribed it can advise. (PROVISIONAL)
  8. A medicine, not a cosmetic: it is not part of the skincare routines we suggest.
- **The red-flag check** (optional, on the medicine page; not the skin quiz; answers not saved): "Using it on a rash?"
  - Is it an itchy patch shaped like a ring or a circle?
  - Is it getting bigger or spreading?
  - Did it come back, or get worse, after using a cream?
  - Is it on the face or near the eyes, or on a baby or young child? (added by the healthcare review, 12 Dec 2026)

  Any yes: "It's worth showing this to a doctor. A doctor can check what the rash is." and a "Book a dermatologist" link. All
  no (PROVISIONAL): "None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If
  the rash spreads, changes, or hasn't settled within a week or two, a doctor can check it."
- **A pasted list with a steroid** (e.g. clobetasol propionate) shows the substance reason "Steroid creams" in section 4. Since
  the healthcare review this also covers beclometasone (beclomethasone), diflucortolone, alclometasone, fluocinonide,
  prednicarbate and flumetasone (flumethasone).
- Questions for you: is the time frame "usually within days" right for the benefit? Should the red-flag check also ask about
  the face or the groin, or about children? Is "Peeling acid" a fair plain word for salicylic acid in these creams?

## Next: the sunscreen coach (IC-10, 12 December 2026)

Shown on every sunscreen's checker page and on `/skin/check/sunscreens/` (sunscreens with a known size and price, the lowest
cost per day first; a list, not a suggestion). Mark each number and text **keep**, **stronger**, **softer** or **remove**.
Our healthcare review (12 Dec 2026) checked each cited page: EU recital 14 ("if the quantity applied is reduced by half,
protection may fall by as much as two-thirds"), SCCS Table 4 (face cream 565 cm², "+applied on neck" 320 cm²), AAD, WHO,
Cancer Council Australia and Taylor and Diffey (BMJ 2002). Reviewed: the amount, "does not block all UV", reapplying, "too
little", the cost formula, the neck figure. **Still PROVISIONAL:** the two-finger line (2), the tinted-sunscreen line in (4)
(AAD names dark spots and visible light, not melasma) and the midday tip in (6).

- **The amount: about 1.8 g for the face and neck.** 2 mg/cm² (the SPF test amount, EU Recommendation 2006/647/EC recital 14,
  https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32006H0647) × 885 cm² (face 565 cm² + neck 320 cm², the SCCS
  default skin areas, Notes of Guidance 12th revision Table 4,
  https://health.ec.europa.eu/publications/sccs-notes-guidance-testing-cosmetic-ingredients-and-their-safety-evaluation-12th-revision_en)
  = 1.77 g. The owner had proposed about 1.2 g (about 600 cm², not citable). Which do you prefer?
- **The cost per day** uses one application a day at 1.77 g: days = pack size ÷ 1.77 g (rounded down), taka a day = the lowest
  price ÷ days (rounded up), shown as "at least Tk X a day". Example: Tk 550, 50 ml ≈ 28 days ≈ at least Tk 20 a day.
- **Texts** (English; the Bangla drafts are in `docs/review/bangla-review.md`):
  1. For the face and neck, about 1.8 g each time. That is the amount the SPF is tested with (2 mg on each square centimetre of
     skin) over an average adult's face and neck (about 885 square centimetres).
  2. Two finger-lengths: a line of sunscreen along the index and middle fingers. The American Academy of Dermatology suggests
     at least 1 teaspoon for the face, about this amount. The doctors who first described the guide used it for the head, face
     and neck together. (PROVISIONAL; AAD,
     https://www.aad.org/public/everyday-care/sun-protection/shade-clothing-sunscreen/how-to-apply-sunscreen; Taylor and
     Diffey, BMJ 2002, https://pmc.ncbi.nlm.nih.gov/articles/PMC1123459) A simple drawing of two fingers with a line of
     sunscreen on each.
  3. Cancer Council Australia's everyday guide: about 1 teaspoon (5 ml) for the face, including the neck and ears. (Cancer
     Council Australia,
     https://www.cancer.org.au/cancer-information/causes-and-prevention/sun-safety/preventing-skin-cancer/how-to-apply-sunscreen)
  4. What it may do: Sunscreen helps protect the skin against sunburn, skin cancer and early skin ageing. A tinted sunscreen
     with iron oxides also blocks some visible light, which can help keep dark patches such as melasma from darkening.
     (AAD; the melasma part PROVISIONAL)
  5. What to know: With less than the tested amount, the protection is much lower than the SPF on the label: if the amount is
     halved, protection may fall by as much as two-thirds. (EU 2006/647/EC) It delays sunburn but does not block all UV. (WHO,
     https://www.who.int/news-room/q-a-detail/radiation-protecting-against-skin-cancer)
  6. Tips: Outdoors, put it on again about every 2 hours, and after sweating or swimming. The sun's UV is strongest from two
     hours before to two hours after solar noon: roughly 10 am to 2 pm in Bangladesh. (WHO; AAD; the midday line PROVISIONAL)
- Questions for you: is 1.8 g (or 1.2 g) the right figure to show? Should melasma or uneven tone be named under "What it may
  do" (we found no cited body page that says it for every sunscreen, only AAD for tinted iron-oxide ones)? None of these texts
  is a caution, so none is in section 4.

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

After the steroid-cream check above, please check **C-10 (steroid creams)**: our source for it is marked unverified.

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
| Caution (children) | Salicylic acid or IPBC in a leave-on product for children under 3 (review M8, 12 Dec 2026) | Same |
| Good to know | Notes such as fragrance allergens, exfoliants, pregnancy, the paraben children's rule, any children's rule on a pasted list | Same |
| Nothing flagged | Nothing on the lists in a full, readable list | Same |
| Ask a doctor first | Personal verdict when the reason is pregnancy, a prescription medicine or a red flag | "Is it right for me?" card, Trend check, API `personal.verdict_label` |
| Use with care | Personal verdict for every other caution reason (e.g. an EU-ban ingredient, reactive skin with a strong active) | Same |

**Safety notes (everyone)** — `app/skin/ingredients/verdict.py`, shown on the product and paste pages and in the API

| Code | Text |
|---|---|
| banned_substance | It contains %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. [reason] |
| banned_substance, source is the 2009 regulation itself (old Annex II bans) | It contains %(name)s, which is not allowed in cosmetics in %(where)s. [reason] (no year, review L11; also a retailer variant with "Check the label on your pack") |
| banned_substance, mercury | …not allowed in cosmetics in the EU, and above 1 ppm under the Minamata Convention since 2020. [reason] |
| banned_substance (a retailer's list) | The list on %(source)s (checked %(checked)s) includes %(name)s, which is not allowed in cosmetics in %(where)s since %(since)s. Check the label on your pack: newer packs may differ. [reason] |
| banned_substance (no jurisdiction known) | It contains %(name)s, which is on a regulator's list of substances not allowed in cosmetics. [reason] |
| restricted_rx | It contains %(name)s. [reason] (the reason is the medicine text below) |
| restricted | It contains %(name)s, which is restricted in cosmetics. [reason] |
| name_mentions | The product name mentions %(name)s. [reason] |
| possible match | We think this says %(name)s ("…"). Check the label. |
| banned_product (BSTI notice) | %(regulator)s named this product on %(date)s: [the notice's reason]. Also on the search page: "%(regulator)s named this product on %(date)s." |
| leave_on | It contains %(name)s, not allowed in leave-on products in %(where)s since %(since)s. [reason] (pasted list: "%(names)s: not allowed in EU leave-on products (creams, serums, sunscreens); allowed in rinse-off products such as face wash.") |
| gtk_pregnancy | %(names)s: this app doesn't suggest it during pregnancy or breastfeeding. This matters if you are pregnant or breastfeeding. (not on products for children under 3) |
| gtk_reactive | %(names)s can sting or redden skin that reacts easily. |
| gtk_allergen | %(names)s can cause allergy in some people; the EU requires it to be named on the label. |
| gtk_fragrance | It has added fragrance or essential oils (%(names)s). |
| gtk_exfoliant | %(names)s exfoliates (removes dead skin). Use sunscreen by day. |
| no list | We have no ingredient list for this product, so we can't check it. Look for the list on the pack. |
| no list, whitening cream | We found no ingredient list for this whitening or beauty cream. BSTI has found mercury and hydroquinone above the legal limits in some whitening creams sold here, and these are rarely printed on labels. Mercury can damage the kidneys and nerves. If you use it, buy from a trusted seller and look for the list on the pack. |
| nothing found | We found nothing on the safety lists we check. / …in the names we recognised. We could not read %(count)s. |
| children (under 3) | Checked against the EU rules for children under 3. (only when children's rules are active) |
| children's rule finding | %(names)s: [the rule's reason]. "Caution" for salicylic acid or IPBC in a leave-on children's product; "Good to know" otherwise. A baby shampoo, wash, bath or soap (words in the name, admin field "rinse-off words") counts as rinse-off: no paraben note and no MI leave-on note. |

**Personal reasons ("Is it right for me?")** — `app/skin/ingredients/verdict.py`

| Code (label) | Text |
|---|---|
| banned, EU, retailer (Use with care) | Its list includes something not allowed in EU cosmetics (see the safety notes). If your pack lists it too, you may prefer another product. |
| banned, EU (Use with care) | It contains something not allowed in EU cosmetics (see the safety notes). You may prefer another product. |
| banned, other list, substance known (Use with care) | It contains %(name)s (see the safety notes). You may prefer another product. (review H1) |
| banned, other list, no substance (a BSTI-named product) (Use with care) | It includes something on a regulator's list (see the safety notes). |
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
| Mercury and its compounds (Minamata Annex A; EU Annex II) | Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin discolouration and scarring, and harm an unborn baby. (Further reading, not shown in the app: WHO, "Mercury in skin lightening products", information note, 3 Nov 2019, https://www.who.int/publications/i/item/WHO-CED-PHE-EPE-19.13. The page was opened on 12 Dec 2026; its PDF could not be fetched, so the specific effects listed here are the healthcare-reviewer's wording and are not confirmed against the WHO note.) |
| Lilial; zinc pyrithione; dibutyl and diethylhexyl phthalate | …: it can harm fertility. |
| Lyral | Lyral, a fragrance: a common cause of skin allergy. |
| Methyldibromo glutaronitrile | A preservative: a strong cause of skin allergy. |
| Hexachlorophene | An antibacterial that can harm the nerves. |
| 4-MBC | A UV filter that may disturb hormones. |
| Five parabens (EU 358/2014) | A paraben without enough safety data. |
| Quaternium-15 | A preservative that releases formaldehyde. |
| Lead acetate | Lead compounds harm the nerves and kidneys. |
| Prescription medicines (S8-6 list; hydroquinone and tretinoin also cite the EU) | A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised. |
| Hydroquinone | The medicine sentence, then: Used for months, at high strength or mixed into other creams, it can irritate the skin and, rarely, cause a blue-black darkening (ochronosis) that is hard to treat. Not suggested in pregnancy. (review M10) |
| Steroid creams (generic names in a pasted list or a product's list) | A steroid medicine: it calms itch and redness, usually within days (IC-9, N-16). If a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the eyes, long use can raise eye pressure. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. (review H4; IC-9 healthcare review H4/L8, PROVISIONAL; also for the eight generic names added by H7) |
| MI (leave-on) | The EU does not allow it in leave-on products because it often causes skin allergy. |
| MCI/MI | The EU allows the MCI/MI mix only in rinse-off products because it often causes skin allergy. |
| Under 3: propyl- and butylparaben and their sodium and potassium salts (EU 1004/2014, from 16 Apr 2015) | in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on products for children under three that contain it have to say on the label that they are not for the nappy area. |
| Under 3: salicylic acid (EU 1223/2009 Annex III 98 and Annex V 3, as amended by 2019/1966, from 1 May 2020; reference PROVISIONAL) | in the EU it isn't allowed in products for children under three (its salts, used as preservatives, are allowed in shampoos). |
| Under 3: IPBC (EU 1223/2009 Annex V 56, from 11 Jul 2013) | in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo, and not in body lotions or body creams. |
| BSTI notices | Named by BSTI on 13 July 2022 for mercury above the legal limit. (Aneeza Gold Whitening Cream and Gold Whitening Cream, the two the notice also names for hydroquinone: Named by BSTI on 13 July 2022 for mercury and hydroquinone above the legal limits.) / Named by BSTI on 4 August 2026 for mercury above the BDS 1382 limit. |

**Steroid medicine page and red-flag check (IC-9)** — `app/skin/ingredients/medicine.py`, shown on `/skin/check/m/<id>/`, in
search results and in the API (`/api/v1/medicines/<id>/`, `/api/v1/medicines/<id>/red-flags/`). The full texts are in the
first section of this page ("First: the steroid-cream check").

| Text | Where |
|---|---|
| Caution: medicine | Medicine page label |
| steroid medicine | Search result row (brand · form · steroid medicine · company); no badge |
| This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised. | Medicine page, first line |
| It calms itch and redness, usually within days. | "What it may do" |
| Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near the eyes, long use can raise eye pressure. (PROVISIONAL) | "What to know" |
| On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is. | "What to know" |
| Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly. (PROVISIONAL) | "What to know" |
| Not suggested in pregnancy. If you are pregnant, could become pregnant or are breastfeeding, the doctor who prescribed it can advise. (PROVISIONAL) | Creams with tretinoin, hydroquinone or tazarotene |
| It's worth showing this to a doctor. A doctor can check what the rash is. (+ Book a dermatologist) | Red-flag check, any yes |
| None of these four signs came up. That doesn't show what the rash is or whether this cream suits it. If the rash spreads, changes, or hasn't settled within a week or two, a doctor can check it. (PROVISIONAL) | Red-flag check, all no (four questions; the fourth: on the face or near the eyes, or on a baby or young child) |

**Red-flag banner (quiz result)** — `app/skin/logic.py` (`RED_FLAG_ADVICE`, `RED_FLAG_NEXT_GOAL`), reworded under N-15 in the
IC-8 review follow-up (12 Dec 2026). The first-aid specifics stay; the commands are gone.

| Family | Text |
|---|---|
| infection | It's worth seeing a doctor soon. Products put on open, bleeding or oozing skin can sting and slow healing. |
| prescription | If a doctor prescribed it, keep following their instructions. If you bought a steroid cream yourself, stopping it suddenly can cause a flare; a doctor can tell you how to come off it safely. |
| fungal | Steroid or mixed steroid-antifungal creams can make a fungal infection worse and spread it. A doctor can check what the rash is. |
| mole or sore | A mole that is new, itching, bleeding or changing in size, shape or colour, or has uneven edges, or a sore that hasn't healed in 3 to 4 weeks, should be checked by a doctor soon (sooner if it bleeds or grows fast). Most are harmless, but only a doctor can tell. Creams, acids, home remedies or cutting, burning or tying it off at home can cause infection and scars, and can make it harder for a doctor to judge. |
| swollen face (kept as a direct instruction: an emergency) | If your face is swollen, see a doctor today, and get emergency care if your lips or throat swell or breathing is hard. |
| next goal | It's worth seeing a dermatologist first. After that, redo the analysis to get steps that fit their advice. |

## 5. Sprint 11 (12 December 2026): "Not suggested" and brand names

- **"Not suggested" (owner decision N-18b).** A finding on mercury (any of its names: mercury, mercuric chloride, mercurous
  chloride, calomel, ammoniated mercury, hydrargyri, mercuric iodide, mercuric oxide, hydrargyrum, parod) now reads
  **"Not suggested"**, both as the safety label (everyone) and as the personal label (signed in), instead of "Caution" /
  "Use with care". Nothing is blocked and the reviewed mercury text is unchanged. **You can add more substances**: in the
  admin, Safety substances, tick "Not suggested" on a row. Which others would you mark?
- **Brand names in pasted lists (owner decision N-18c).** A pasted ingredient list is now read for generic names only, for every
  prescription medicine (before: only the four steroid brands). Retin-A and Retino-A are caught as tretinoin; Accutane and
  Roaccutane as isotretinoin; Melacare and Tri-Luma as hydroquinone, tretinoin and fluocinolone acetonide. A doctor's routine
  step that names a brand is still treated as a prescription. Is any other brand-only name used on Bangladeshi labels without
  its generic?

## 6. Sprint 11 (12 December 2026): personal-care products (IC-12)

574 shampoos, soaps, washes, deodorants, powders, baby products and shaving products were added. They get the safety check only (no personal verdict). Please look at:

1. **Medicated products** (105, e.g. anti-dandruff, lice, nappy rash). Each gets a "Good to know" note: "The listing sells this as medicated (anti-dandruff). Medicines follow different rules from cosmetics; the pack, or a doctor if one prescribed it, gives the directions." (Reworded after the healthcare review: the claim is the listing's, and many need no prescription.) Is that enough?
2. **Zelso and Platina shampoos** (ketoconazole 2% + zinc pyrithione 1%, named on the pack): they show the EU-cosmetics line for zinc pyrithione ("Caution") plus the medicated note. Is ketoconazole 2% shampoo, or a permethrin soap, prescription-only in Bangladesh? Today neither is on the restricted list.
3. **Talc in baby powders:** "In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'." (EU Regulation 1223/2009, Annex III entry 59.) Shown for baby powders only (1 of 12 has a list: Meril).
4. **Not shown on a baby wash or shampoo:** the IPBC under-3 rule (the EU exception for bath products, shower gels and shampoo) and the nappy-area paraben rule (leave-on only). The general salicylic-acid note still appears on rinse-off products: should it?
5. **Not yet decided, not seeded:** coal tar in 2 medicated products (coal tars are banned in EU cosmetics), boric acid in 3 shaving products, DMDM hydantoin in one baby shampoo.
6. **A brand name alone** in a pasted list (for example "Accutane 20 mg") no longer gives a prescription finding (owner decision N-18c); for a pregnant user it now reads as an unchecked list. The generic name ("Isotretinoin 20 mg") still gives "Caution: medicine". Is that acceptable?

## 7. Sprint 11 (12 December 2026): both sides for 25 actives (IC-11)

The ingredient page and each line of a checked list now show, for 25 common actives, "What it may do" and "What to know", and a pregnancy line only where a checked source states one (11 of 25). Each text names its sources (61 citations, 51 pages, opened on 12 December 2026). The full texts with what each source says: `docs/research/ic11-actives-part-a.md` (niacinamide, kojic acid, alpha-arbutin, vitamin C, tranexamic acid, glutathione, azelaic acid, ceramides, panthenol, centella, bakuchiol, liquorice root, hyaluronic acid, zinc oxide, titanium dioxide) and `-part-b.md` (salicylic, glycolic, lactic and mandelic acids, retinol, benzoyl peroxide, sulfur, tea tree oil, zinc pyrithione, triclosan). Please look at:

1. **Every text** (PROVISIONAL until you have read it). Where the evidence is weak (mandelic acid, sulfur, glutathione, alpha-arbutin, bakuchiol), the text says so.
2. **Pregnancy flags without a checked source:** alpha-arbutin and tranexamic acid are flagged "avoid in pregnancy", kojic acid and bakuchiol "ask a doctor". No source we opened states this. Do the flags stay?
3. **Zinc pyrithione:** the safety line said "it can harm fertility". SCCS/1614/19 says fertility is unlikely to be of concern; the EU class (Repr. 1B, H360D) is about the unborn child. Changed (healthcare review, migration 0050) to "the EU classes it as a substance that may harm an unborn baby, based on animal studies". Its row is also marked pregnancy-relevant, which adds "or breastfeeding" in the app: H360D does not cover breastfeeding. Should that stay?
4. **Salicylic acid in a shampoo** reads a separate text (flakes and scalp), not the face text; a face or body wash reads the face text.
5. **Not added yet (no ingredient row; owner decision):** retinal, adapalene, ketoconazole, permethrin and coal tar have drafted texts; beta-arbutin is today read as alpha-arbutin (the EU limits differ: 7% vs 2%).

6. **Open from the healthcare review** (sources not opened yet): dibutyl phthalate reads "can harm fertility" (its EU class may be mainly about the unborn child); salicylate salts in a baby shampoo get the under-3 note although the rule's reason allows salts in shampoos (EU 2019/1966); a paste marked "for a baby" never gets the talc note (the EU entry is about powders).

## 8. Sprint 12 (12 December 2026): six new ingredient entries (IC-13, owner decision N-19c)

Retinal, adapalene, ketoconazole, permethrin and coal tar now have their own entries with the texts drafted in Sprint 11, and plain "Arbutin" (beta-arbutin) is apart from alpha-arbutin. Retinal and adapalene stay in the retinol family, so the pregnancy, reactive-skin and clash rules are unchanged (a test pins them); arbutin stays in the alpha-arbutin family.

1. **Every text** (section 7, item 5; PROVISIONAL until you have read it), and the short descriptions ("A retinoid medicine for acne (0.1% is sold over the counter)", "An antifungal medicine, used in some dandruff shampoos", "A medicine for scabies, in creams and some soaps", "A long-used treatment for scaly, itchy skin and dandruff").
2. **Questions, not findings yet:** are ketoconazole shampoo and permethrin cream or soap prescription-only in Bangladesh? The app treats them as recognised actives with no safety finding of their own. Coal tar is not allowed in EU cosmetics (the products here are sold as medicated); should the app say so on coal tar products?
3. **Permethrin soap:** the texts are for the 5% cream. Batch 2 has permethrin soaps; does a soap need its own note?
4. **Arbutin pregnancy flag:** plain arbutin carries the same "avoid in pregnancy" flag as alpha-arbutin (the app's pregnancy floor covers every arbutin); as in section 7, item 2, no source we opened states this.

## 9. Sprint 12 (13 December 2026): My Shelf clash rules, order and patch test (F1, F2)

All PROVISIONAL; every note on the page says "our dermatologist has not checked this rule yet". The healthcare reviewer's
points are already applied where marked; the rest wait for you.

**The four clash rules** (`skin/ingredient_data/clash_rules.py`, migrations 0054 and 0055, admin-editable):

| Rule | When | Text (English) | Source | Questions |
|---|---|---|---|---|
| Retinoid + exfoliating acid | same routine, morning or night (was evening only; changed to match the checker) | "Used at the same time of day, the two can irritate the skin. People often use them at different times of day or on different days." | GoodRx, "Can you use salicylic acid with retinol?" **not re-opened** (the site refuses automated reading) | Is the rule right? Across slots (acid in the morning, retinoid at night) we say nothing. Please confirm or give a source we can cite. |
| Benzoyl peroxide + retinoid | same routine | "Together with light, benzoyl peroxide can break down tretinoin; adapalene stays stable. When the retinoid is tretinoin, people often use one in the morning and the other at night." | Martin et al. 1998 (in vitro, adapalene maker's group) | It fires for every retinoid (adapalene, retinol, retinal too). Leave adapalene out? Reframe as irritation for all retinoids? The morning/night sentence is not in the paper. |
| Two exfoliating acids | same routine | "Using too many products may irritate the skin. If your skin stings or reddens, you could use fewer exfoliating acids at a time." | AAD, product order page | Should rinse-off cleansers count? |
| Three strong actives | same routine | "Using too many products may irritate the skin, especially more than one anti-ageing product. If your skin stings or reddens, you could use fewer at a time." | AAD, product order page | Is three the right threshold? |

**Groups** (`skin/ingredients/verdict.py` `active_groups`):
- "Exfoliating acid" uses the exfoliant flag, which includes enzymes (papain, bromelain) and PHAs (gluconolactone). Keep them?
- "Strong active" includes tranexamic acid, alpha-arbutin and vitamin C derivatives, which rarely irritate. Hydroquinone is in no group. Which belong?
- Trace and "may contain" amounts count (lactic acid as a pH buffer makes a moisturiser an "exfoliating acid"). Leave out "may contain", or lactic acid after the 1% line?

**Suggested order** (Cleveland Clinic, 5 Sep 2025): thinnest to thickest; treatment after serum; face oil before moisturiser;
sunscreen last in the morning, never at night. Applied after review: a retinoid is left out of the morning order ("usually used
at night"); a product with step "other" is listed apart, never placed. Confirm the face-oil position and treatment placement.
Should a shelf with an AHA or retinoid and no sunscreen get a note (needs a source)?

**"If you want fewer actives"** names the product in the most rules and now adds "If a doctor prescribed a product, ask them
before you change how you use it." Enough?

**Patch test** (AAD, "How to test skin care products", last updated 10 Aug 2021): 7-day tracker; "No reaction" only from day 7;
not offered for a banned or medicine-level product. Should we add "strong actives can redden skin even without an allergy"?

**Reactions**: with two or more reacted products we list every shared recognised ingredient except water, with "This may or
may not be the cause; a dermatologist can patch-test to find out." Glycerin and similar basics appear too. Rank known contact
allergens first?

**Avoid list**: a hit shows "On your avoid list: X" and lowers "Good fit"/"Not needed" to "Use with care"; it never raises a
verdict and is not applied to a "for a baby" paste. It still applies to a catalogue children's product (open question for the
owner).

## 10. Sprint 12 (13 December 2026): healthcare review of the six new entries and of a medicine brand pasted alone

Fixed in code (no new text): "Betnovate" or "Diprosone" pasted alone now also shows the steroid note; an isotretinoin
medicine entry shows the pregnancy note. Your decision is needed on:

1. **Arbutin and alpha-arbutin "not suggested in pregnancy or breastfeeding":** no checked source states it. It rests on both
   releasing small amounts of hydroquinone. Keep it with that reason stated, or remove the flag?
2. **Isotretinoin pasted as a brand (Accutane, Roaccutane):** the pregnancy note is the general retinoid sentence. Suggested
   text from the medicine's leaflet (eMC/MHRA SmPC): "Can seriously harm an unborn baby; it is prescribed with a pregnancy
   prevention programme; the prescribing doctor can advise." Approve or change.
3. **Adapalene and breastfeeding:** its own text says the UK leaflet allows use while breastfeeding (not on the chest), but
   the retinoid pregnancy note says we don't suggest it during breastfeeding, and that note names "Adapalene, Retinol" for a
   paste with no retinol. Which wording should stand?
4. **Coal tar:** it is not allowed in EU cosmetics (Annex II); the text doesn't say so (EUR-Lex could not be opened when it was
   written), and there is no sun-sensitivity flag though the text mentions it. Add both?
5. **Adapalene 0.1 % "sold over the counter"** (English and Bangla) has no Bangladeshi source: say "in some countries"?
6. **Permethrin "and some soaps":** no source; remove unless you know such products here.
7. **Retinal in pregnancy:** the note rests on the retinoid class (DermNet), not a source on retinal itself. Acceptable?

## How to send feedback

Write in the two files directly, or send notes by email with the row id (matrix) or the decision number (for example "C-4"). Nothing you change needs a programmer to understand the medicine: we turn each note into a content update and a test, and send you the new matrix.
