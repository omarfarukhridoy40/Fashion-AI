# IC-11 part A: both sides for common actives (research)

Checked 12 December 2026. Item IC-11 (N-16 both sides, N-15 calm wording). Data module: `app/skin/ingredient_data/_ic11_part_a.py` (pure data, `ACTIVES` keyed by the existing ingredient key). Every text is PROVISIONAL until the dermatologist review; every Bangla text is a PROVISIONAL draft for the Bangla review.

## How the sources were checked

- Each source page was opened on 12 Dec 2026 and the sentence each text rests on was found on it.
- DermNet, AAD, EU Commission (SCCS) and medicines.org.uk pages were read directly.
- PubMed pages refuse automated readers (cookie page), so PubMed records were read through NCBI E-utilities (the same PubMed record, by PMID); PubMed Central full texts were read directly. Where only the abstract was available, the note says "abstract" and the text uses only what the abstract says.
- Not used: a DermNet/NHS page for azelaic acid pregnancy (NHS URL 404; the medicine's SmPC used instead); PMC9165630 (blocked by a CAPTCHA, dropped).
- Pregnancy texts are filled only for azelaic acid, zinc oxide and titanium dioxide, the only actives where a checked source states a pregnancy or breastfeeding point.
- Texts were machine-checked for the N-15 word list (including "avoid" and "stop") and for length (all under 285 characters).

## Keys

| Active | Key | Where |
|---|---|---|
| Niacinamide | `niacinamide` | inci_1.py |
| Kojic acid | `kojic_acid` | inci_1.py |
| Alpha-arbutin | `alpha_arbutin` | inci_1.py |
| Arbutin (beta) | **none**; proposed `arbutin` (today a synonym of alpha_arbutin) | - |
| Vitamin C and derivatives | vitamin_c (derivatives are synonyms) | inci_1.py |
| Tranexamic acid | `tranexamic_acid` | inci_1.py |
| Glutathione | `glutathione` | inci_1.py |
| Azelaic acid | `azelaic_acid` | inci_1.py |
| Licorice extract | `glycyrrhiza_glabra_root_extract` | inci_1.py |
| Hyaluronic acid / sodium hyaluronate | hyaluronic_acid (sodium hyaluronate is a synonym) | inci_1.py |
| Ceramides | `ceramides` | inci_1.py |
| Panthenol | `panthenol` | inci_1.py |
| Centella asiatica | `centella` | inci_1.py |
| Bakuchiol | `bakuchiol` | inci_1.py |
| Zinc oxide | `zinc_oxide` | inci_2.py |
| Titanium dioxide | `titanium_dioxide` | inci_2.py |

Related keys not covered here (same family, could reuse texts later after review): `kojic_dipalmitate` (not assessed by SCCS), `dipotassium_glycyrrhizate`, `sodium_hyaluronate_crosspolymer`, `ascorbyl_palmitate`, `centella_asiatica_leaf_water`.

## Niacinamide (`niacinamide`)

- **may_do:** In studies, 4-5% niacinamide used twice a day helped fade dark spots and even out tone in about 8 weeks, and helped fine lines and texture over about 12 weeks. It may also help oiliness and a weak skin barrier.
- **to_know:** Usually well tolerated. In one melasma study, about 1 in 5 people using 4% niacinamide noticed a side effect, fewer than with hydroquinone. Reviews say good-quality evidence is still limited.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** গবেষণায় দিনে দুবার ৪-৫% নিয়াসিনামাইড (niacinamide) ব্যবহারে প্রায় ৮ সপ্তাহে কালো দাগ হালকা ও ত্বকের রং সমান হয়েছে, আর প্রায় ১২ সপ্তাহে সূক্ষ্ম রেখা ও ত্বকের মসৃণতায় উন্নতি দেখা গেছে। তেলতেলে ভাব ও দুর্বল ত্বকের সুরক্ষা স্তরেও সাহায্য করতে পারে।
- **to_know_bn:** সাধারণত ত্বকে ভালোভাবে সহ্য হয়। মেছতার একটি গবেষণায় ৪% নিয়াসিনামাইড ব্যবহারকারীদের প্রায় ৫ জনে ১ জনের কোনো পার্শ্বপ্রতিক্রিয়া হয়েছিল, হাইড্রোকুইনোনের চেয়ে কম। পর্যালোচনা বলছে, ভালো মানের প্রমাণ এখনও সীমিত।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Boo YC. Nicotinamide (niacinamide) for skin aging and pigmentation, review. Antioxidants (Basel) 2021;10:1315](https://pubmed.ncbi.nlm.nih.gov/34439563/). Narrative review (full text, PMC8389214). Topical nicotinamide is well tolerated; 4-5% studies ran 8-12 weeks: spots and hyperpigmentation fell vs control at 4 or 8 weeks (5%, twice daily), wrinkles improved after 12 weeks. A melasma trial: side effects in 18% on 4% nicotinamide vs 29% on hydroquinone. 10% on skin caused no stinging or flushing in a test. Supports barrier enhancement.
1. [Wohlrab J, Kreft D. Niacinamide: mechanisms of action and topical use in dermatology. Skin Pharmacol Physiol 2014;27:311-5](https://pubmed.ncbi.nlm.nih.gov/24993939/). Review abstract: niacinamide is well tolerated, has sebostatic and lightening effects; existing data are not sufficient for a scientifically founded evaluation.

Evidence note: Evidence moderate: several small split-face RCTs; reviews say data are not yet sufficient for a firm evaluation. No pregnancy statement found in these sources.

## Kojic acid (`kojic_acid`)

- **may_do:** May help fade dark spots and patches such as melasma, often in combination creams; a 2023 melasma review rated 2% kojic acid cream well. Like other spot treatments, it works slowly.
- **to_know:** Some people develop a skin allergy to it (an itchy, red rash), more likely at higher strengths. EU experts accept up to 1% in cosmetics, partly because of open questions about hormone effects; US experts expect skin reactions to be rare below 1%.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** কালো দাগ ও মেছতার মতো ছোপ হালকা করতে সাহায্য করতে পারে, প্রায়ই অন্য উপাদানের সঙ্গে মিশ্র ক্রিমে। ২০২৩ সালের একটি মেছতা-বিষয়ক পর্যালোচনায় ২% কোজিক অ্যাসিড (kojic acid) ক্রিম ভালো মান পেয়েছে। অন্য দাগের চিকিৎসার মতো এটিও ধীরে কাজ করে।
- **to_know_bn:** কারও কারও এতে ত্বকের অ্যালার্জি (চুলকানিসহ লাল র‍্যাশ) হতে পারে, বেশি মাত্রায় সম্ভাবনা বেশি। হরমোনের ওপর প্রভাব নিয়ে কিছু প্রশ্ন থাকায় ইউরোপের বিশেষজ্ঞরা প্রসাধনীতে ১% পর্যন্ত গ্রহণযোগ্য মনে করেন; যুক্তরাষ্ট্রের বিশেষজ্ঞদের মতে ১%-এর নিচে ত্বকের প্রতিক্রিয়া কম।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [EU SCCS. Opinion on kojic acid, SCCS/1637/21 (final, adopted 15-16 March 2022)](https://health.ec.europa.eu/publications/kojic-acid_en). EU SCCS/1637/21, adopted 15-16 March 2022 (corrigendum 10 June 2022): kojic acid is safe as a skin-lightening agent in cosmetics up to 1%, taking into account concerns about potential endocrine-disrupting properties; topical cosmetic use only; derivatives (e.g. kojic dipalmitate) not assessed; extra caution for peeling products.
1. [Burnett CL et al. Cosmetic Ingredient Review Expert Panel final report on kojic acid as used in cosmetics, 2010 (PMID 21164073)](https://pubmed.ncbi.nlm.nih.gov/21164073/). US Cosmetic Ingredient Review final report (abstract): human sensitisation data supported 2% in leave-on products; the panel concluded dermal sensitisation and skin lightening would not be seen below 1%; slowly absorbed through human skin.
1. [Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol Online J 2023;14:769-81](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/). Systematic review of 174 RCTs/controlled trials (full text). Kojic acid 2% cream strength of recommendation A (LOE 2); azelaic acid 20% cream A (LOE 1); arbutin cream D (LOE 2), one study 1% arbutin gel twice daily for 6 months; topical vitamin C insufficient evidence as monotherapy; topical TXA needs larger studies.

Evidence note: Evidence moderate for melasma, mostly in combinations. The app flags kojic acid `pregnancy_ask`; no source checked here states a pregnancy point, so `pregnancy` is empty (owner/dermatologist to decide whether the flag stays).

## Alpha-arbutin (`alpha_arbutin`)

- **may_do:** May help fade dark spots and uneven tone, but the evidence is modest: a 2023 melasma review gave arbutin cream a low (D) grade. Studies ran for months, often alongside other actives.
- **to_know:** EU experts judged alpha-arbutin acceptable up to 2% in face creams and 0.5% in body lotions. It can release small amounts of hydroquinone, so makers are asked to keep hydroquinone to the lowest possible traces.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** কালো দাগ ও অসমান রং হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ সীমিত: ২০২৩ সালের একটি মেছতা-বিষয়ক পর্যালোচনায় আরবুটিন (arbutin) ক্রিম নিম্ন (D) মান পেয়েছে। গবেষণাগুলো কয়েক মাস ধরে চলেছে, প্রায়ই অন্য উপাদানের সঙ্গে।
- **to_know_bn:** ইউরোপের বিশেষজ্ঞরা মুখের ক্রিমে ২% ও বডি লোশনে ০.৫% পর্যন্ত আলফা-আরবুটিন (alpha-arbutin) গ্রহণযোগ্য মনে করেন। এ থেকে সামান্য হাইড্রোকুইনোন তৈরি হতে পারে, তাই প্রস্তুতকারকদের তা যতটা সম্ভব কম রাখতে বলা হয়।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [EU SCCS. Final opinion on alpha-arbutin and beta-arbutin in cosmetic products, SCCS/1642/22 (adopted 31 January 2023)](https://health.ec.europa.eu/publications/safety-alpha-arbutin-and-beta-arbutin-cosmetic-products_en). EU SCCS/1642/22, adopted 31 Jan 2023: alpha-arbutin safe up to 2% in face creams and 0.5% in body lotions (also together); beta-arbutin safe up to 7% in face creams; hydroquinone should stay as low as possible, not above unavoidable traces.
1. [Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol Online J 2023;14:769-81](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/). Systematic review of 174 RCTs/controlled trials (full text). Kojic acid 2% cream strength of recommendation A (LOE 2); azelaic acid 20% cream A (LOE 1); arbutin cream D (LOE 2), one study 1% arbutin gel twice daily for 6 months; topical vitamin C insufficient evidence as monotherapy; topical TXA needs larger studies.

Evidence note: Evidence weak (grade D, most studies combine arbutin with other actives). The app flags it `pregnancy_avoid`; no source checked here states a pregnancy point, so `pregnancy` is empty. Skin side effects are not well reported in these sources.

## Arbutin (beta-arbutin) — NO KEY YET, proposed key `arbutin` (`arbutin`)

- **may_do:** Arbutin (beta-arbutin) may help fade dark spots and uneven tone, but the evidence is modest: a 2023 melasma review gave arbutin cream a low (D) grade. In one study, a 1% gel was used twice a day for 6 months.
- **to_know:** EU experts judged arbutin acceptable up to 7% in face creams. Like alpha-arbutin, it can release small amounts of hydroquinone, so makers are asked to keep hydroquinone to the lowest possible traces.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** আরবুটিন (beta-arbutin) কালো দাগ ও অসমান রং হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ সীমিত: ২০২৩ সালের একটি মেছতা-বিষয়ক পর্যালোচনায় আরবুটিন ক্রিম নিম্ন (D) মান পেয়েছে। একটি গবেষণায় ১% জেল দিনে দুবার ৬ মাস ব্যবহার করা হয়েছিল।
- **to_know_bn:** ইউরোপের বিশেষজ্ঞরা মুখের ক্রিমে ৭% পর্যন্ত আরবুটিন গ্রহণযোগ্য মনে করেন। আলফা-আরবুটিনের মতো এ থেকেও সামান্য হাইড্রোকুইনোন তৈরি হতে পারে, তাই প্রস্তুতকারকদের তা যতটা সম্ভব কম রাখতে বলা হয়।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [EU SCCS. Final opinion on alpha-arbutin and beta-arbutin in cosmetic products, SCCS/1642/22 (adopted 31 January 2023)](https://health.ec.europa.eu/publications/safety-alpha-arbutin-and-beta-arbutin-cosmetic-products_en). EU SCCS/1642/22, adopted 31 Jan 2023: alpha-arbutin safe up to 2% in face creams and 0.5% in body lotions (also together); beta-arbutin safe up to 7% in face creams; hydroquinone should stay as low as possible, not above unavoidable traces.
1. [Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol Online J 2023;14:769-81](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/). Systematic review of 174 RCTs/controlled trials (full text). Kojic acid 2% cream strength of recommendation A (LOE 2); azelaic acid 20% cream A (LOE 1); arbutin cream D (LOE 2), one study 1% arbutin gel twice daily for 6 months; topical vitamin C insufficient evidence as monotherapy; topical TXA needs larger studies.

Evidence note: No ingredient key exists: `arbutin` is today a synonym of `alpha_arbutin` in inci_1.py. Beta-arbutin (INCI Arbutin) is a different substance with a different EU limit (7% vs 2%), so a separate key `arbutin` is proposed; adding it means removing `arbutin` from the alpha_arbutin synonyms (a data change for the owner to approve). Evidence weak, as for alpha-arbutin.

## Vitamin C: ascorbic acid and derivatives (`vitamin_c`)

- **may_do:** Vitamin C on the skin (ascorbic acid, or forms such as sodium ascorbyl phosphate or ethyl ascorbic acid) may fade dark spots, even out tone and soften fine lines; a 2023 review says long-term use may be needed. Clinical studies are still limited.
- **to_know:** Pure ascorbic acid sometimes causes stinging, redness or dryness; above 20% it may irritate without working better. Products can turn yellow as they oxidise and may stain skin or clothes. Hives have been reported rarely.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** ত্বকে ভিটামিন সি (ascorbic acid, বা sodium ascorbyl phosphate, ethyl ascorbic acid-এর মতো রূপ) কালো দাগ হালকা, রং সমান ও সূক্ষ্ম রেখা নরম করতে পারে; ২০২৩ সালের একটি পর্যালোচনা বলছে, লম্বা সময় ব্যবহার লাগতে পারে। ক্লিনিক্যাল গবেষণা এখনও সীমিত।
- **to_know_bn:** খাঁটি অ্যাসকরবিক অ্যাসিডে কখনো কখনো জ্বালা, লালচে ভাব বা শুষ্কতা হয়; ২০%-এর বেশি হলে বেশি কাজ না করে জ্বালা করতে পারে। বাতাসে নষ্ট হয়ে পণ্য হলুদ হতে পারে এবং ত্বকে বা কাপড়ে দাগ ফেলতে পারে। খুব কম ক্ষেত্রে আমবাত (hives) দেখা গেছে।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Telang PS. Vitamin C in dermatology. Indian Dermatol Online J 2013;4:143-6](https://pmc.ncbi.nlm.nih.gov/articles/PMC3673383/). Review (full text): minor reactions include yellowish skin discolouration and staining of clothes from oxidation; rarely stinging, redness and dryness; urticaria and erythema multiforme reported after topical vitamin C.
1. [Al-Niaimi F, Chiang NYZ. Topical vitamin C and the skin. J Clin Aesthet Dermatol 2017;10:14-17](https://pmc.ncbi.nlm.nih.gov/articles/PMC5605218/). Review (full text): antioxidant, antiaging and antipigmentary effects; above 20% does not add benefit and might cause some irritation; clinical studies on topical formulations remain limited, stability is the challenge.
1. [Correia G, Magina S. Topical vitamin C in melasma and photoaging: a systematic review. J Cosmet Dermatol 2023;22:1938-45](https://pubmed.ncbi.nlm.nih.gov/37128827/). Systematic review abstract (7 trials, 139 people): smoother, less wrinkled skin and significant lightening of pigmentation; long-term use may be needed for noticeable change; more studies needed.

Evidence note: One key (`vitamin_c`) covers ascorbic acid and the derivatives (sodium/magnesium ascorbyl phosphate, ascorbyl glucoside, ethyl ascorbic acid, tetrahexyldecyl ascorbate) as synonyms, so the texts speak for the group. The side-effect points come from pure ascorbic acid; derivatives were developed for stability and absorption (Enescu 2022, PMID 34559950, abstract only, not cited) and per-derivative comparative evidence is thin. Clinical evidence limited overall.

## Tranexamic acid (topical serum) (`tranexamic_acid`)

- **may_do:** A tranexamic acid serum may help fade melasma patches; in studies, differences from placebo showed from about week 8. Results are mixed: a 2024 meta-analysis found topical use no better than usual care at 8 and 12 weeks, while tablets did better.
- **to_know:** Some people get skin irritation, dryness, scaling or redness where it is applied. The AAD notes it comes as a cream or a pill, and a dermatologist will want to know about any past blood clot.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** ট্রানেক্সামিক অ্যাসিড (tranexamic acid) সিরাম মেছতার ছোপ হালকা করতে সাহায্য করতে পারে; গবেষণায় প্রায় ৮ সপ্তাহ থেকে প্লাসেবোর সঙ্গে পার্থক্য দেখা গেছে। তবে ফল মিশ্র: ২০২৪ সালের একটি বিশ্লেষণে ত্বকে লাগানোটি ৮ ও ১২ সপ্তাহে সাধারণ চিকিৎসার চেয়ে ভালো ছিল না, ট্যাবলেট ভালো ছিল।
- **to_know_bn:** কারও কারও লাগানোর জায়গায় জ্বালা, শুষ্কতা, চামড়া ওঠা বা লালচে ভাব হয়। আমেরিকান একাডেমি অব ডার্মাটোলজি (AAD) জানায়, এটি ক্রিম বা ট্যাবলেট হিসেবে আসে; আগে কখনো রক্ত জমাট (blood clot) বেঁধে থাকলে চর্মরোগ বিশেষজ্ঞ তা জানতে চাইবেন।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Panchal VS et al. Oral, topical and intradermal tranexamic acid in melasma: a meta-analysis. Indian Dermatol Online J 2024;15:55-63](https://pmc.ncbi.nlm.nih.gov/articles/PMC10810386/). Meta-analysis of 28 RCTs (full text): topical TXA showed no significant change vs adjuvant treatment at 8 weeks or 12 weeks; oral TXA did; more data needed for topical.
1. [Zhang L et al. Tranexamic acid for adults with melasma: a systematic review and meta-analysis. Biomed Res Int 2018;2018:1683414](https://pmc.ncbi.nlm.nih.gov/articles/PMC6247725/). Systematic review and meta-analysis (full text): topical TA side effects such as skin irritation, xerosis and scaling; a small number of erythema cases in oral, topical and injection groups; side effects minor overall.
1. [American Academy of Dermatology. Melasma: diagnosis and treatment](https://www.aad.org/public/diseases/a-z/melasma-treatment). AAD: tranexamic acid may be applied to the skin or taken as a pill; shown to decrease melasma patches when other treatments fail; if you have had a blood clot, tell your dermatologist; melasma plans usually take 3-12 months (plan as a whole, not one drug).

Evidence note: Evidence mixed and weak for the topical serum (meta-analysis: not better than usual care at 8 and 12 weeks); oral TXA is the stronger evidence but is a prescription medicine, not this ingredient. The app flags it `pregnancy_avoid`; no source checked here states a pregnancy point for topical use, so `pregnancy` is empty.

## Glutathione (topical) (`glutathione`)

- **may_do:** There is little good evidence that glutathione on the skin works. Reviews found small studies where topical glutathione gave a modest, local evening of tone, and the effect may not last once use ends. Better studies are needed.
- **to_know:** Topical glutathione had few side effects in studies. Glutathione injections are a different matter: a review found no proof they work, and their side effects led the Philippines FDA to speak out against their use for skin tone.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** ত্বকে লাগানো গ্লুটাথায়ন (glutathione) কাজ করে, এমন ভালো প্রমাণ খুব কম। পর্যালোচনায় কিছু ছোট গবেষণায় লাগানো জায়গায় সামান্য রং সমান হওয়া দেখা গেছে, আর বন্ধ করলে সেই ফল টিকে নাও থাকতে পারে। আরও ভালো গবেষণা দরকার।
- **to_know_bn:** গবেষণায় ত্বকে লাগানো গ্লুটাথায়নে পার্শ্বপ্রতিক্রিয়া কম দেখা গেছে। ইনজেকশন আলাদা বিষয়: একটি পর্যালোচনায় এর কার্যকারিতার প্রমাণ পাওয়া যায়নি, আর পার্শ্বপ্রতিক্রিয়ার কারণে ফিলিপাইনের এফডিএ ত্বকের রঙের জন্য এর ব্যবহারের বিরুদ্ধে প্রকাশ্যে বলেছে।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Sarkar R et al. Glutathione in skin tone and melasma: a systematic review. Int J Dermatol 2025;64:992-1004](https://pubmed.ncbi.nlm.nih.gov/39444151/). Systematic review abstract: topical glutathione 0.5% beat 0.1% and placebo; topical and oral give moderate, localised vs generalised effects, minimal vs substantial adverse effects, but are unsustainable; IV glutathione is contraindicated for lack of efficacy and side effects.
1. [Dilokthornsakul W et al. The clinical effect of glutathione on skin color: a systematic review. J Cosmet Dermatol 2019;18:728-37](https://pubmed.ncbi.nlm.nih.gov/30895708/). Systematic review abstract (4 studies, one topical 2% oxidised glutathione): evidence is inconclusive due to study quality and inconsistent findings; some non-serious adverse events.
1. [Sonthalia S et al. Glutathione: facts, myths, evidence and controversies (review). Indian J Dermatol Venereol Leprol 2016;82:262-72](https://pubmed.ncbi.nlm.nih.gov/27088927/). Review abstract: no evidence that IV glutathione works; its adverse effects led the Philippines FDA to issue a public statement against off-label use for skin lightening; three RCTs support topical/oral; duration and how long effects last are unanswered.

Evidence note: Evidence weak for topical use (small studies, inconclusive per one systematic review, effects not lasting per another). The texts say so plainly. The injection point is included because it is the common local question; it is sourced.

## Azelaic acid (`azelaic_acid`)

- **may_do:** May help acne, rosacea redness and dark marks after pimples or melasma. For acne, some improvement often shows after about 4 weeks, with the best results after months of steady use; rosacea can take up to 12 weeks.
- **to_know:** Burning, itching and redness where it is applied are very common with the 20% medicine, often mild. Very sensitive or eczema-prone skin may get irritated. It can lighten skin a little, more visible on darker skin; asthma flares are reported.
- **pregnancy:** Studies in pregnancy are limited, so a doctor can advise. For breastfeeding, the medicine leaflet says the baby should not touch treated skin or the breast.

Bangla (PROVISIONAL):

- **may_do_bn:** ব্রণ, রোসেশিয়ার লালচে ভাব এবং ব্রণের পরের দাগ বা মেছতায় সাহায্য করতে পারে। ব্রণে সাধারণত প্রায় ৪ সপ্তাহে কিছু উন্নতি দেখা যায়, কয়েক মাস নিয়মিত ব্যবহারে সবচেয়ে ভালো ফল; রোসেশিয়ায় ১২ সপ্তাহ পর্যন্ত লাগতে পারে।
- **to_know_bn:** ২০% ওষুধটিতে লাগানোর জায়গায় জ্বালা, চুলকানি ও লালচে ভাব খুবই সাধারণ, প্রায়ই মৃদু। খুব সংবেদনশীল বা একজিমাপ্রবণ ত্বকে জ্বালা হতে পারে। ত্বক কিছুটা হালকা হতে পারে, গাঢ় ত্বকে বেশি চোখে পড়ে; হাঁপানি বেড়ে যাওয়ার খবরও আছে।
- **pregnancy_bn:** গর্ভাবস্থায় গবেষণা সীমিত, তাই একজন ডাক্তার পরামর্শ দিতে পারেন। বুকের দুধ খাওয়ানোর সময়, ওষুধের লিফলেট বলে, শিশু যেন লাগানো ত্বক বা স্তন স্পর্শ না করে।

Sources (checked 2026-12-12):

1. [DermNet. Azelaic acid](https://dermnetnz.org/topics/azelaic-acid). DermNet: used for mild-moderate acne, post-acne pigmentation and melasma in darker skin, rosacea; acne improves after about one month, maximum after six months of continuous use; rosacea up to 12 weeks; mild irritant dermatitis in very sensitive skin or eczema; hypopigmentation more noticeable in darker skin; asthma worsening reported. No pregnancy statement.
1. [Skinoren 20% cream (azelaic acid), Summary of Product Characteristics, electronic medicines compendium (UK)](https://www.medicines.org.uk/emc/product/285/smpc). Skinoren 20% cream SmPC: 4.6 no adequate studies in pregnancy, caution when prescribing; caution in breastfeeding and infants should not contact treated skin or breast. 4.8 burning, itching and erythema at the application site are very common (1 in 10 or more). 4.2 clear improvement usually after about 4 weeks.
1. [Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol Online J 2023;14:769-81](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/). Systematic review of 174 RCTs/controlled trials (full text). Kojic acid 2% cream strength of recommendation A (LOE 2); azelaic acid 20% cream A (LOE 1); arbutin cream D (LOE 2), one study 1% arbutin gel twice daily for 6 months; topical vitamin C insufficient evidence as monotherapy; topical TXA needs larger studies.

Evidence note: Evidence good (grade A for melasma at 20%; established acne medicine). The side-effect frequency and the pregnancy point come from the 20% prescription medicine's SmPC; cosmetic products often hold less. The texts avoid the DermNet instruction wording (N-15: no commands).

## Licorice extract (Glycyrrhiza glabra root extract) (`glycyrrhiza_glabra_root_extract`)

- **may_do:** Licorice root extract may help even out tone and has calming effects in lab studies. Evidence is limited: the main clinical study (60 days, melasma) used a cream that combined licorice with other plant extracts.
- **to_know:** Side effects are rarely reported, but there are few good studies in people, so how well it works and for whom is still uncertain.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** যষ্টিমধুর মূলের নির্যাস (licorice extract) ত্বকের রং সমান করতে সাহায্য করতে পারে, আর ল্যাবের গবেষণায় এর প্রশান্তিদায়ক প্রভাব দেখা গেছে। প্রমাণ সীমিত: মূল ক্লিনিক্যাল গবেষণাটি (৬০ দিন, মেছতা) যষ্টিমধুর সঙ্গে অন্য উদ্ভিজ্জ নির্যাস মেশানো ক্রিম দিয়ে করা।
- **to_know_bn:** পার্শ্বপ্রতিক্রিয়ার খবর কম, তবে মানুষের ওপর ভালো গবেষণাও কম, তাই এটি কতটা কাজ করে এবং কার জন্য, তা এখনও নিশ্চিত নয়।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Murphy MJ et al. Natural cosmeceutical ingredients for hyperpigmentation in Hispanic and Latino women. J Clin Aesthet Dermatol 2021;14:52-56](https://pmc.ncbi.nlm.nih.gov/articles/PMC8570660/). Review (full text): licorice extract contains glabridin and other depigmenting flavonoids; one 60-day trial compared a 7% licorice + emblica + belides cream with 2% hydroquinone in 56 women with melasma; limited research data; low risk of adverse events.
1. [Chan LKW et al. Cosmeceuticals in photoaging: a review. Skin Res Technol 2024;30:e13730](https://pmc.ncbi.nlm.nih.gov/articles/PMC11375026/). Review (full text): licorice has anti-inflammatory, antioxidant and skin-lightening properties in preclinical work; evidence is limited to preclinical studies and anecdotal reports; more high-quality studies needed.

Evidence note: Evidence weak: mostly preclinical; the only clinical trial cited used a combination cream. No specific side effects reported in these sources.

## Hyaluronic acid (sodium hyaluronate) (`hyaluronic_acid`)

- **may_do:** Hyaluronic acid (sodium hyaluronate) holds water and may help skin feel more hydrated and plump; dermatologists suggest looking for it in a moisturiser for dry skin.
- **to_know:** Studies describe it as well tolerated. Much of the published research on wrinkles is by makers of these products, so benefits beyond hydration are less certain.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** হায়ালুরোনিক অ্যাসিড (sodium hyaluronate) পানি ধরে রাখে এবং ত্বককে আরও আর্দ্র ও টানটান অনুভব করাতে পারে; শুষ্ক ত্বকের ময়েশ্চারাইজারে চর্মরোগ বিশেষজ্ঞরা এটি খুঁজতে বলেন।
- **to_know_bn:** গবেষণায় এটি সাধারণত ভালোভাবে সহ্য হয় বলে দেখা গেছে। বলিরেখা নিয়ে প্রকাশিত গবেষণার বড় অংশ এসব পণ্যের প্রস্তুতকারকদের করা, তাই আর্দ্রতার বাইরে উপকার কম নিশ্চিত।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [American Academy of Dermatology. How to pick the right moisturizer for your skin](https://www.aad.org/public/everyday-care/skin-care-basics/dry/pick-moisturizer). AAD: for dry skin a dermatologist suggests looking for ceramides (waxy lipids that help hydrate skin) and hyaluronic acid (intense moisturising qualities).
1. [Bravo B et al. Benefits of topical hyaluronic acid for skin quality and signs of skin aging. Dermatol Ther 2022;35:e15903](https://pmc.ncbi.nlm.nih.gov/articles/PMC10078143/). Review plus RCT (full text): HA cosmeceuticals for hydration and anti-ageing; several studies show HA is well tolerated. Conflict of interest: authors are L'Oreal employees or consultants.

Evidence note: Evidence for hydration reasonable; for wrinkles, much of the research is industry-funded (the review's authors work for L'Oreal). No specific side effects in these sources.

## Ceramides (`ceramides`)

- **may_do:** Ceramides are natural fats of the skin barrier. In a moisturiser they may help dry skin hold moisture and look less dull or greyish; acne experts suggest ceramide cleansers and moisturisers alongside acne treatment.
- **to_know:** Problems are uncommon, and these sources report no specific side effect. If a ceramide cream stings, fragrance or alcohol in it is a more likely cause; the AAD notes these can irritate dry, sensitive skin.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** সেরামাইড (ceramides) ত্বকের সুরক্ষা স্তরের স্বাভাবিক চর্বি। ময়েশ্চারাইজারে থাকলে শুষ্ক ত্বকে আর্দ্রতা ধরে রাখতে এবং নিষ্প্রভ বা ধূসর ভাব কমাতে সাহায্য করতে পারে; ব্রণ বিশেষজ্ঞরা ব্রণের চিকিৎসার সঙ্গে সেরামাইডযুক্ত ক্লেনজার ও ময়েশ্চারাইজারের কথা বলেন।
- **to_know_bn:** সমস্যা কম দেখা যায়, আর এই উৎসগুলোতে নির্দিষ্ট কোনো পার্শ্বপ্রতিক্রিয়ার উল্লেখ নেই। সেরামাইড ক্রিমে জ্বালা করলে এর সুগন্ধি বা অ্যালকোহল বেশি সম্ভাব্য কারণ; AAD জানায়, এগুলো শুষ্ক, সংবেদনশীল ত্বকে জ্বালা করতে পারে।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [American Academy of Dermatology. Dry skin remedies for darker skin tones](https://www.aad.org/public/darker-skin/secrets/dry-skin/dry-skin-remedies-darker-skin). AAD: a moisturiser with ceramides helps seal in moisture and can reduce the whitish or greyish look of dry skin; products with alcohol or fragrance can irritate dry, sensitive skin.
1. [American Academy of Dermatology. How to pick the right moisturizer for your skin](https://www.aad.org/public/everyday-care/skin-care-basics/dry/pick-moisturizer). AAD: for dry skin a dermatologist suggests looking for ceramides (waxy lipids that help hydrate skin) and hyaluronic acid (intense moisturising qualities).
1. [Schachner LA et al. Acne and the skin barrier: ceramide-containing skincare (consensus review). J Cosmet Dermatol 2023;22:2902-9](https://pubmed.ncbi.nlm.nih.gov/37605504/). Expert consensus abstract: gentle ceramide-containing cleansers and moisturisers are a recommended strategy in acne care and maintenance; irritation and dryness from acne treatment hurt adherence.

Evidence note: Evidence: professional-body advice (AAD) and an expert consensus (funding not checked). No specific side effects reported.

## Panthenol (`panthenol`)

- **may_do:** Panthenol (provitamin B5) may help skin hold moisture, ease dryness and irritation, and support healing of small wounds; in studies, irritated skin improved over 3-4 weeks.
- **to_know:** Usually well tolerated, with a low chance of irritation or skin allergy.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** প্যানথেনল (provitamin B5) ত্বকে আর্দ্রতা ধরে রাখতে, শুষ্কতা ও জ্বালা কমাতে এবং ছোট ক্ষত সারাতে সাহায্য করতে পারে; গবেষণায় জ্বালা হওয়া ত্বক ৩-৪ সপ্তাহে ভালো হয়েছে।
- **to_know_bn:** সাধারণত ভালোভাবে সহ্য হয়; জ্বালা বা ত্বকের অ্যালার্জির সম্ভাবনা কম।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Ebner F et al. Topical use of dexpanthenol in skin disorders. Am J Clin Dermatol 2002;3:427-33](https://pubmed.ncbi.nlm.nih.gov/12113650/). Review abstract: dexpanthenol acts like a moisturiser, improves stratum corneum hydration, aids wound healing; skin care with dexpanthenol improved irritation symptoms over 3 to 4 weeks; well tolerated with minimal risk of irritancy or sensitisation.
1. [Proksch E et al. Topical use of dexpanthenol: a 70th anniversary article. J Dermatolog Treat 2017;28:766-73](https://pubmed.ncbi.nlm.nih.gov/28503966/). Review abstract: moisturising and barrier-enhancing; prevents skin irritation, promotes wound healing.

Evidence note: Evidence moderate (reviews of several controlled studies; funding of the reviews not checked).

## Centella asiatica (`centella`)

- **may_do:** Centella asiatica (thankuni) may help small wounds and scars heal and is used to calm skin. Most evidence is on wound healing; studies on everyday skincare claims are fewer.
- **to_know:** Side effects are rare. Reported cases include eczema on the hands after 3 months of a centella cream and an itchy, blistering rash after 20 days.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** থানকুনি (centella asiatica) ছোট ক্ষত ও দাগ সারাতে সাহায্য করতে পারে এবং ত্বক শান্ত করতে ব্যবহার হয়। বেশিরভাগ প্রমাণ ক্ষত সারানো নিয়ে; দৈনন্দিন ত্বকচর্চার দাবি নিয়ে গবেষণা কম।
- **to_know_bn:** পার্শ্বপ্রতিক্রিয়া বিরল। জানা ঘটনার মধ্যে আছে থানকুনির ক্রিম ৩ মাস ব্যবহারের পর হাতে একজিমা, এবং ২০ দিন পর চুলকানিসহ ফোসকাযুক্ত র‍্যাশ।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Bylka W et al. Centella asiatica in cosmetology. Postepy Dermatol Alergol 2013;30:46-9](https://pmc.ncbi.nlm.nih.gov/articles/PMC3834700/). Review (full text): effective for small wounds, hypertrophic scars, burns; possible use for photoaging, cellulite, striae; side effects rare; eczema on fingers and hands after 3 months of Madecassol and a vesicular itchy reaction after 20 days of Centelase reported.

Evidence note: Evidence is mainly for wound and scar healing; the soothing claim in everyday skincare is less studied.

## Bakuchiol (`bakuchiol`)

- **may_do:** In a 12-week study, 0.5% bakuchiol cream used twice a day reduced wrinkles and dark spots about as much as 0.5% retinol. It may also help acne and marks after pimples; only a few clinical studies exist.
- **to_know:** Tends to be gentler than retinol: in that study, retinol users had more peeling and stinging. One case of an allergic skin rash (contact dermatitis) has been reported.
- **pregnancy:** (empty: no checked source states a pregnancy or breastfeeding point)

Bangla (PROVISIONAL):

- **may_do_bn:** ১২ সপ্তাহের একটি গবেষণায় দিনে দুবার ০.৫% বাকুচিওল (bakuchiol) ক্রিম বলিরেখা ও কালো দাগ প্রায় ০.৫% রেটিনলের মতোই কমিয়েছে। ব্রণ ও ব্রণের পরের দাগেও সাহায্য করতে পারে; তবে ক্লিনিক্যাল গবেষণা অল্প কয়েকটি।
- **to_know_bn:** রেটিনলের চেয়ে মৃদু হওয়ার প্রবণতা আছে: ওই গবেষণায় রেটিনল ব্যবহারকারীদের বেশি চামড়া ওঠা ও জ্বালা হয়েছে। একটি ক্ষেত্রে ত্বকের অ্যালার্জিজনিত র‍্যাশ (contact dermatitis) পাওয়া গেছে।
- **pregnancy_bn:** (empty)

Sources (checked 2026-12-12):

1. [Dhaliwal S et al. Randomized double-blind trial of topical bakuchiol and retinol for facial photoageing. Br J Dermatol 2019;180:289-96](https://pubmed.ncbi.nlm.nih.gov/29947134/). RCT abstract (44 people, 12 weeks): 0.5% bakuchiol twice daily vs 0.5% retinol daily; both reduced wrinkle area and hyperpigmentation with no significant difference; retinol users reported more scaling and stinging.
1. [Puyana C et al. Applications of bakuchiol in dermatology: systematic review. J Cosmet Dermatol 2022;21:6636-43](https://pubmed.ncbi.nlm.nih.gov/36176207/). Systematic review abstract: 7 clinical studies; benefits in photoaging, acne and post-inflammatory hyperpigmentation; one reported case of contact dermatitis; more studies needed.

Evidence note: Evidence limited: one well-known 12-week RCT (44 people) and a handful of small studies. The app flags it `pregnancy_ask`; no source checked here states a pregnancy point, so `pregnancy` is empty.

## Zinc oxide (`zinc_oxide`)

- **may_do:** A mineral sunscreen filter that covers UVB and the full UVA range. With enough sunscreen, it helps protect against sunburn and sun-related skin ageing.
- **to_know:** Can leave a white cast; smaller (nano) particles are much less visible. It is not absorbed through the skin, so the health risk is low; breathing in spray sunscreen is the main concern. Less likely to irritate than chemical filters.
- **pregnancy:** DermNet says mineral sunscreens such as zinc oxide may be preferred in pregnancy and breastfeeding, and suggests keeping sunscreen away from the areola while breastfeeding.

Bangla (PROVISIONAL):

- **may_do_bn:** জিংক অক্সাইড (zinc oxide) একটি খনিজ সানস্ক্রিন উপাদান, যা UVB ও পুরো UVA রশ্মি থেকে সুরক্ষা দেয়। যথেষ্ট পরিমাণে লাগালে রোদে পোড়া ও রোদের কারণে ত্বক বুড়িয়ে যাওয়া থেকে রক্ষা করতে সাহায্য করে।
- **to_know_bn:** ত্বকে সাদা আভা রেখে যেতে পারে; ছোট (ন্যানো) কণা অনেক কম চোখে পড়ে। এটি ত্বক দিয়ে শরীরে ঢোকে না, তাই স্বাস্থ্যঝুঁকি কম; স্প্রে সানস্ক্রিন নিঃশ্বাসে টেনে নেওয়াই মূল চিন্তা। রাসায়নিক উপাদানের চেয়ে জ্বালা করার সম্ভাবনা কম।
- **pregnancy_bn:** ডার্মনেট (DermNet) বলছে, গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় জিংক অক্সাইডের মতো খনিজ সানস্ক্রিন বেশি উপযুক্ত হতে পারে, আর দুধ খাওয়ানোর সময় স্তনবৃন্তের চারপাশে সানস্ক্রিন না লাগানোর পরামর্শ দেয়।

Sources (checked 2026-12-12):

1. [DermNet. Topical sunscreen agents (reviewed June 2023)](https://dermnetnz.org/topics/topical-sunscreen-agents). DermNet (reviewed June 2023): zinc oxide covers UVB, UVA II and UVA I; titanium dioxide UVB and UVA II fully, UVA I partly; micronised grades reduce white residue; no adverse nanoparticle effects demonstrated; mineral filters less likely to irritate (preferred for children). Pregnancy and breastfeeding: mineral sunscreens may be preferred; avoid applying close to the areola while breastfeeding.
1. [Schneider SL, Lim HW. A review of inorganic UV filters zinc oxide and titanium dioxide. Photodermatol Photoimmunol Photomed 2019;35:442-6](https://pubmed.ncbi.nlm.nih.gov/30444533/). Review abstract: ZnO broad UVA-UVB absorption, TiO2 better UVB; nano sizes much less visible; health risk extremely low given no percutaneous absorption, but inhalation is a potential risk, so spray nanoparticle products are not recommended.

Evidence note: Evidence good. Pregnancy point is DermNet's; our text paraphrases DermNet's 'avoid applying' as 'suggests keeping away' (N-15).

## Titanium dioxide (`titanium_dioxide`)

- **may_do:** A mineral sunscreen filter that protects well against UVB and shorter UVA rays, but only partly against longer UVA rays. With enough sunscreen, it helps protect against sunburn and sun-related skin ageing.
- **to_know:** Can leave a white cast; smaller (nano) particles are much less visible. It is not absorbed through the skin, so the health risk is low; breathing in spray sunscreen is the main concern. Less likely to irritate than chemical filters.
- **pregnancy:** DermNet says mineral sunscreens such as titanium dioxide may be preferred in pregnancy and breastfeeding, and suggests keeping sunscreen away from the areola while breastfeeding.

Bangla (PROVISIONAL):

- **may_do_bn:** টাইটানিয়াম ডাইঅক্সাইড (titanium dioxide) একটি খনিজ সানস্ক্রিন উপাদান, যা UVB ও ছোট তরঙ্গের UVA থেকে ভালো, কিন্তু লম্বা তরঙ্গের UVA থেকে আংশিক সুরক্ষা দেয়। যথেষ্ট পরিমাণে লাগালে রোদে পোড়া ও রোদের কারণে ত্বক বুড়িয়ে যাওয়া থেকে রক্ষা করতে সাহায্য করে।
- **to_know_bn:** ত্বকে সাদা আভা রেখে যেতে পারে; ছোট (ন্যানো) কণা অনেক কম চোখে পড়ে। এটি ত্বক দিয়ে শরীরে ঢোকে না, তাই স্বাস্থ্যঝুঁকি কম; স্প্রে সানস্ক্রিন নিঃশ্বাসে টেনে নেওয়াই মূল চিন্তা। রাসায়নিক উপাদানের চেয়ে জ্বালা করার সম্ভাবনা কম।
- **pregnancy_bn:** ডার্মনেট (DermNet) বলছে, গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় টাইটানিয়াম ডাইঅক্সাইডের মতো খনিজ সানস্ক্রিন বেশি উপযুক্ত হতে পারে, আর দুধ খাওয়ানোর সময় স্তনবৃন্তের চারপাশে সানস্ক্রিন না লাগানোর পরামর্শ দেয়।

Sources (checked 2026-12-12):

1. [DermNet. Topical sunscreen agents (reviewed June 2023)](https://dermnetnz.org/topics/topical-sunscreen-agents). DermNet (reviewed June 2023): zinc oxide covers UVB, UVA II and UVA I; titanium dioxide UVB and UVA II fully, UVA I partly; micronised grades reduce white residue; no adverse nanoparticle effects demonstrated; mineral filters less likely to irritate (preferred for children). Pregnancy and breastfeeding: mineral sunscreens may be preferred; avoid applying close to the areola while breastfeeding.
1. [Schneider SL, Lim HW. A review of inorganic UV filters zinc oxide and titanium dioxide. Photodermatol Photoimmunol Photomed 2019;35:442-6](https://pubmed.ncbi.nlm.nih.gov/30444533/). Review abstract: ZnO broad UVA-UVB absorption, TiO2 better UVB; nano sizes much less visible; health risk extremely low given no percutaneous absorption, but inhalation is a potential risk, so spray nanoparticle products are not recommended.

Evidence note: Evidence good. Same pregnancy point and paraphrase as zinc oxide.
