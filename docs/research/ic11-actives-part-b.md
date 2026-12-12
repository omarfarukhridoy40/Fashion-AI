# IC-11 part B: both sides for actives and medicated actives

Research for IC-11 (N-15, N-16), part B. Data module: `app/skin/ingredient_data/_ic11_part_b.py` (`ACTIVES`,
`PROPOSED_KEY_ACTIVES`, `SHAMPOO_VARIANTS`). Every source below was opened on **12 Dec 2026** and the sentence each text
rests on was found on that page. Notes are paraphrases, not quotes. English texts are drafts for the healthcare reviewer
and the dermatologist package; all Bangla is **PROVISIONAL** (`docs/review/bangla-review.md`).

Checks run on the English texts: each is at most 280 characters; none contains "don't use", "do not use", "never",
"dangerous", "danger", "toxic", "harmful", "banned list", "must not", "hold off", "warning", "!", "safe", "avoid" or "stop".
The module is flake8-clean at max line length 150.

## Keys

| Active | Ingredient key | Status |
|---|---|---|
| Salicylic acid (leave-on) | `salicylic_acid` | exists (inci_1.py) |
| Salicylic acid in shampoo | `salicylic_acid` | same key; text in `SHAMPOO_VARIANTS` (shown when the product is a shampoo) |
| Glycolic acid | `glycolic_acid` | exists |
| Lactic acid | `lactic_acid` | exists |
| Mandelic acid | `mandelic_acid` | exists |
| Retinol | `retinol` | exists |
| Retinal (retinaldehyde) | **none**; proposed `retinal` | today "retinal" and "retinaldehyde" are synonyms of the `retinol` row |
| Adapalene | **none**; proposed `adapalene` | today folded into the retinol family by `skin/ingredients/match.py` `FAMILIES` |
| Benzoyl peroxide | `benzoyl_peroxide` | exists |
| Sulfur | `sulfur` | exists |
| Tea tree oil | `melaleuca_alternifolia_leaf_oil` | exists; `melaleuca_alternifolia_leaf_extract` also exists and could share the text |
| Ketoconazole | **none**; proposed `ketoconazole` | not in inci_1/inci_2/load_initial_data |
| Permethrin | **none**; proposed `permethrin` | not present |
| Coal tar | **none**; proposed `coal_tar` | not present |
| Zinc pyrithione | `zinc_pyrithione` | exists (inci_2.py) |
| Triclosan | `triclosan` | exists (inci_2.py) |

Splitting `retinal` and `adapalene` out of `retinol` changes what the matcher reports for those names (and the
`pregnancy_avoid` flag they now inherit from `retinol`); that is a design choice for the plan, not done here.

---

## Salicylic acid (`salicylic_acid`, leave-on)

- **May do:** It may help unclog pores and ease blackheads, whiteheads and mild spots. With acne treatments, some change often shows in 4 to 6 weeks; clearing can take 2 to 3 months or longer.
- **To know:** It can sting or irritate the skin, more so on broken or sore skin. Children's skin gets irritated more easily and absorbs more; DermNet NZ says it is generally not used under age 2. Heavy use raises how much is absorbed.
- **Pregnancy:** DermNet NZ lists low-strength salicylic acid as usable in pregnancy, but not high-strength products. It can be absorbed through the skin, so a doctor can advise if you are pregnant or breastfeeding.

Sources (checked 12 Dec 2026):
1. DermNet NZ, Salicylic acid, https://dermnetnz.org/topics/salicylic-acid: a keratolytic that softens keratin and helps break down blackheads and whiteheads; can irritate or burn healthy skin, mild stinging common on broken skin; children get irritation more easily and absorb more, generally not recommended under 2; misuse raises absorption; tell the doctor if pregnant or breastfeeding because it can be absorbed through the mother's skin. Lists shampoo among the forms.
2. DermNet NZ, Acne in pregnancy, https://dermnetnz.org/topics/acne-in-pregnancy: low-concentration salicylic acid is acceptable; high-concentration salicylic acid is to be avoided.
3. AAD, 9 things to try when acne won't clear, https://www.aad.org/public/diseases/acne/diy/wont-clear: give a treatment at least 4 weeks; improvement in 4 to 6 weeks if it works; clearing can take two to three months or longer. Salicylic acid eases inflammation and unclogs pores.

Caveat: the 4 to 6 weeks figure is AAD's for acne treatments in general, not salicylic acid alone. DermNet does not list dryness, so dryness is not claimed.

## Salicylic acid in shampoo (`SHAMPOO_VARIANTS["salicylic_acid"]`)

- **May do:** In a dandruff shampoo it may loosen and lift flakes from the scalp. The AAD lists it among the dandruff shampoo actives; some of these shampoos work best left on the scalp for 5 to 10 minutes before rinsing.
- **To know:** It can sting or irritate the scalp, more so where the skin is broken. Dandruff shampoo actives can dry the hair; the AAD suggests putting it on the scalp only for curly or coily hair.
- **Pregnancy:** DermNet NZ says salicylic acid can be absorbed through the skin, so it suggests talking to a doctor about it if you are pregnant or breastfeeding.

Sources: AAD, How to treat dandruff, https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat (lists zinc pyrithione, salicylic acid, sulfur, selenium sulfide, ketoconazole and coal tar; some shampoos sit 5 to 10 minutes; curly or coily hair: scalp only, the actives can dry hair); DermNet NZ, Salicylic acid (as above).

Caveat: no source gives a time frame for dandruff shampoos. The "flakes" wording is a paraphrase of salicylic acid's keratolytic action (DermNet).

## Glycolic acid (`glycolic_acid`)

- **May do:** It may loosen dull surface skin cells so skin looks smoother, and may help acne-prone skin. DermNet NZ describes the change from glycolic acid treatments as gradual, over a few months.
- **To know:** It can sting and leave skin a little pink, with some peeling for a few days. AHAs can make skin more sensitive to the sun; the US FDA advises sunscreen while using them and for a week after. Stronger products cause more reactions.
- **Pregnancy:** DermNet NZ says glycolic acid facial treatments can be used in pregnancy. A doctor can advise about strong peels.

Sources:
1. DermNet NZ, Alpha hydroxy acid facial treatments, https://dermnetnz.org/topics/alpha-hydroxy-acid-facial-treatments: AHAs encourage shedding of old surface cells; glycolic acid may help acne-prone skin; the peel stings mildly, skin may be a little pink, some peeling over the next days; retextures skin over a few months; states the treatment is acceptable in pregnancy.
2. US FDA, Alpha Hydroxy Acids, https://www.fda.gov/cosmetics/cosmetic-ingredients/alpha-hydroxy-acids: glycolic and lactic acid are the most common AHAs; UV sensitivity roughly doubled in a study, reversible; recommended label: sunscreen, protective clothing and limited sun while using and for a week after; serious reactions most often with products that exfoliate the most.

Caveat: the DermNet pregnancy line is about in-clinic glycolic peels, not every home product. The FDA is a regulator outside the listed set but is the primary source for the AHA sun-sensitivity finding.

## Lactic acid (`lactic_acid`)

- **May do:** It may gently loosen dead surface cells for smoother-looking skin. It also draws water into the top layer of skin, which is why it is used in moisturisers for dry, rough skin.
- **To know:** Like other acidic creams, it may sting on scratched or cracked skin. AHAs can make skin more sensitive to the sun; the US FDA advises sunscreen while using them and for a week after.
- **Pregnancy:** DermNet NZ says AHA facial treatments, which include lactic acid, can be used in pregnancy.

Sources:
1. DermNet NZ, Emollients and moisturisers, https://dermnetnz.org/topics/emollients-and-moisturisers: AHAs (e.g. lactic or glycolic acid) are humectants that attract and hold water in the stratum corneum and have a descaling or peeling effect; acidic preparations (urea named) often sting on scratched or fissured skin.
2. US FDA, Alpha Hydroxy Acids (as above).
3. DermNet NZ, Alpha hydroxy acid facial treatments (as above; names glycolic and lactic acids).

Caveat: the stinging line on DermNet names urea as the example acidic preparation; it is applied to lactic acid by analogy ("like other acidic creams"). The pregnancy line is DermNet's for AHA facial treatments generally.

## Mandelic acid (`mandelic_acid`) — weak evidence

- **May do:** It may help mild to moderate acne. Evidence is limited: in one small 12-week trial of clinic peels (45%), it worked about as well as a salicylic acid peel. Everyday-strength products have had little study.
- **To know:** In that trial it caused fewer side effects than the salicylic acid peel. As an AHA-type acid it may sting, and it may make skin more sun-sensitive, as the US FDA reports for AHAs in general.
- **Pregnancy:** (none; no source found)

Sources:
1. Sarkar R et al., J Cosmet Dermatol 2020, PMID 31553119, https://pubmed.ncbi.nlm.nih.gov/31553119/: 50 Indian patients, 45% mandelic vs 30% salicylic acid peels every 2 weeks for 12 weeks; similar efficacy; mandelic better on inflammatory lesions; fewer adverse effects with mandelic. **Note:** PubMed served a cookie page to the fetcher; the abstract was read from the Europe PMC record of the same PMID (https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:31553119).
2. US FDA, Alpha Hydroxy Acids (as above).

Caveat: no regulator, professional-body page or systematic review on mandelic acid was found. The sting and sun-sensitivity line is inferred from AHAs in general (the FDA page does not name mandelic acid). Treat this entry as weak.

## Retinol (`retinol`)

- **May do:** It may help fine lines, uneven texture and clogged pores over time. Evidence for cosmetic retinol is weaker than for prescription retinoids: reviews call its effect modest, and well-designed trials are few.
- **To know:** Retinol is usually milder than prescription retinoids, but some people get redness, dryness and peeling, and skin can become more sun-sensitive. It can sting near the eyes and lips and can make eczema worse.
- **Pregnancy:** Large amounts of vitamin A can affect an unborn baby. EU experts set the retinol limits in cosmetics with this in mind, and food adds to the total. If you are pregnant, trying or breastfeeding, a doctor or pharmacist can advise.

Sources:
1. DermNet NZ, Topical retinoids, https://dermnetnz.org/topics/topical-retinoids: retinoid dermatitis (redness, peeling, dry skin); photosensitivity; can worsen eczema; irritating near eyes or lips; retinol and retinaldehyde are named as cosmetic retinoids; some topical retinoids are contraindicated in pregnancy and need contraception because retinoids are teratogenic.
2. Milosheska D, Roskar R, Adv Ther 2022, PMID 36220974, https://pubmed.ncbi.nlm.nih.gov/36220974/: retinol, retinaldehyde and retinyl palmitate are in cosmetics without required efficacy studies; there is a lack of well-designed clinical trials supporting their claimed anti-ageing efficacy. (Abstract read via Europe PMC; PMC and PubMed pages served a bot check.)
3. EU SCCS, Revision of the opinion on Vitamin A (SCCS/1639/21), https://health.ec.europa.eu/publications/revision-scientific-opinion-sccs157616-vitamin-retinol-retinyl-acetate-retinyl-palmitate_en (PDF sccs_o_261.pdf read): 0.05% RE in body lotion and 0.3% RE in other products are acceptable; the most exposed 5% may already exceed the upper limit from food; teratogenic potential is one of the critical endpoints, and the upper limit used also applies in pregnancy and lactation.

Also supporting "modest" and "milder": Sorg O et al., Dermatol Ther 2006 (PMID 17014484): retinol and retinyl esters are not irritant but show only modest clinical efficacy.

Caveat: DermNet's side effects and the eye/lip and eczema points are for topical retinoids as a group (mainly prescribed). No source gives a time frame for cosmetic retinol, so none is stated (the current `load_initial_data` "12+ weeks" for ageing has no source here).

## Retinal / retinaldehyde (proposed key `retinal`)

- **May do:** Retinal (retinaldehyde) is a vitamin A form that the skin turns into retinoic acid. A review ranks it among the stronger cosmetic retinoids for skin renewal and photoageing, but the trials behind it are small and few.
- **To know:** In studies it caused less irritation than prescription tretinoin, but some people still get redness, scaling and peeling. Like other retinoids, it may make skin more sun-sensitive.
- **Pregnancy:** Retinal is a vitamin A form. Retinoids as a group can affect an unborn baby (DermNet NZ), so a doctor or pharmacist can advise if you are pregnant, trying for a baby or breastfeeding.

Sources:
1. Sorg O et al., Retinoids in cosmeceuticals, Dermatol Ther 2006, PMID 17014484, https://pubmed.ncbi.nlm.nih.gov/17014484/: retinaldehyde converts to retinoic acid; fairly well tolerated; seems the most efficient cosmeceutical retinoid (oxidative stress, bacterial flora, epidermal renewal, photoageing). (Abstract read via Europe PMC.)
2. Fluhr JW et al., Dermatology 1999, PMID 10473963, https://pubmed.ncbi.nlm.nih.gov/10473963/: retinol and retinaldehyde had low irritation; retinaldehyde caused more scaling than retinol; much less erythema, scaling and burning than retinoic acid over 44 weeks (n=355). (Abstract read via Europe PMC.)
3. DermNet NZ, Topical retinoids (as above): photosensitivity; teratogenic effects of retinoids.

Caveat (weak): the evidence for retinal is small and older; "small and few" also reflects Milosheska 2022. No source states a pregnancy point for retinal itself; the line rests on retinoids as a group.

## Adapalene (proposed key `adapalene`; 0.1% sold over the counter)

- **May do:** A retinoid medicine for acne: it may clear blackheads, whiteheads and spots. It works slowly; DermNet NZ says retinoids for acne may take 12 weeks or longer to show improvement.
- **To know:** Common: dry skin, irritation, burning and redness; some people sunburn more easily. Among retinoids it is one of the least irritating. If a doctor prescribed it, use it the way they advised.
- **Pregnancy:** The UK leaflet for adapalene 0.1% gel says it is not for use in pregnancy or when planning one. It says it can be used while breastfeeding, kept off the chest. A doctor or pharmacist can advise.

Sources:
1. Differin 0.1% Gel patient leaflet (MHRA-approved, electronic Medicines Compendium), https://www.medicines.org.uk/emc/product/921/pil: common side effects dry skin, irritation, burning, redness; sunburn uncommon; limit sunlight and UV; not for use if pregnant or thinking of becoming pregnant; can be used while breastfeeding, not on the chest; for ages 12 and over; see a doctor after three months.
2. DermNet NZ, Topical retinoids (as above): may take 12 weeks or longer for acne; adapalene the least irritating, tretinoin the most.
3. DermNet NZ, Acne in pregnancy (as above): lists adapalene among topical retinoids to leave out in pregnancy.

Caveat: NHS (nhs.uk/medicines/adapalene) and BNF/NICE pages could not be used (404 and 403). The EMC leaflet is the regulator-approved UK patient leaflet. AAD (adult acne page) agrees adapalene treats blackheads, whiteheads and pimples.

## Benzoyl peroxide (`benzoyl_peroxide`)

- **May do:** It may reduce acne spots by lowering acne bacteria. The NHS says it usually starts to work within 4 weeks; if acne is not better after 12 weeks, a pharmacist or GP can advise.
- **To know:** Skin can feel hot, itchy or sore, or turn red, dry or peel, often easing after a few days. It can bleach clothes, towels and hair, and makes skin more sun-sensitive. Starting at 2.5% may mean less dryness (AAD).
- **Pregnancy:** The NHS says it can usually be used in pregnancy after checking with a doctor. It may also be used while breastfeeding after checking with a pharmacist or doctor, kept off the breasts.

Sources:
1. NHS, Benzoyl peroxide, https://www.nhs.uk/medicines/benzoyl-peroxide/: usually starts to work within 4 weeks; see a pharmacist or GP if no better after 12 weeks; hot, itchy or painful skin, redness, dry or peeling skin, often easing; may bleach clothing, fabrics and hair; makes skin more sensitive to sunlight; pregnancy: usually usable, tell the doctor; breastfeeding: check first, not on the breasts.
2. AAD, Adult acne treatment dermatologists recommend, https://www.aad.org/public/diseases/acne/diy/adult-acne-treatment: start with 2.5% to limit dry, irritated skin; use one product 6 to 8 weeks.
3. DermNet NZ, Acne in pregnancy (as above): benzoyl peroxide listed among topical treatments usable in pregnancy.

Caveat: "lowering acne bacteria" is from AAD's won't-clear page (benzoyl peroxide decreases acne bacteria).

## Sulfur (`sulfur`) — limited evidence

- **May do:** It may help acne, dandruff and seborrhoeic dermatitis by gently peeling the skin and acting against germs. It is an old treatment, and a 2025 review says the clinical evidence for it is limited.
- **To know:** The most common side effects are a bad smell and dry, eczema-like skin. Some people get irritation, and rarely a skin allergy.
- **Pregnancy:** A 2025 review says sulfur products under 6% are considered likely acceptable in pregnancy and breastfeeding, though use over large areas of skin has not been studied. A doctor can advise.

Sources:
1. Chen YJ et al., J Cosmet Dermatol 2025, Sulfur and its derivatives in dermatology (narrative review), https://pmc.ncbi.nlm.nih.gov/articles/PMC12355337/: uses in acne, seborrhoeic dermatitis, rosacea, scabies; keratolytic, antifungal and anti-inflammatory; bad odour and xerotic eczema most common, plus irritation and contact allergy; under 6% potentially acceptable for pregnant and breastfeeding people and infants over 2 months; large-area use not shown; evidence limited.
2. AAD, How to treat dandruff (as above): sulfur is a dandruff shampoo active.
3. DermNet NZ, Topical treatment for acne, https://dermnetnz.org/topics/topical-treatment-for-acne: sulfur is antiseptic and keratolytic.

Caveat: a narrative review, not a systematic one; the review's own wording on pregnancy is hedged ("potentially").

## Tea tree oil (`melaleuca_alternifolia_leaf_oil`) — weak evidence

- **May do:** It may help mild acne a little. The evidence is low quality: a Cochrane review found one trial where a tea tree oil gel reduced spots more than a dummy gel.
- **To know:** Some people get redness or irritation, more often with old or air-exposed oil. It is a known cause of skin allergy (itchy, red, scaly rash), more so when used undiluted. Swallowed, it can cause confusion and loss of coordination.
- **Pregnancy:** The US NCCIH says skin products with tea tree oil may be acceptable during pregnancy and breastfeeding.

Sources:
1. US NCCIH (NIH), Tea tree oil, https://www.nccih.nih.gov/health/tea-tree-oil: a small amount of research suggests it might help acne; redness or irritation, more likely with old oil or oil exposed to heat, light or air; not to be swallowed (confusion, loss of coordination, coma in serious cases); topical products may be fine in pregnancy and breastfeeding.
2. Cao H et al., Cochrane 2015, Complementary therapies for acne vulgaris, PMID 25597924, https://pubmed.ncbi.nlm.nih.gov/25597924/: one trial (60 people) showed tea tree oil gel improved total lesion counts vs placebo, low-quality evidence; mild adverse effects reported. (Abstract read via Europe PMC.)
3. DermNet NZ, Allergic contact dermatitis to essential oils, https://dermnetnz.org/topics/allergic-contact-dermatitis-to-essential-oils: tea tree oil is a common cause; itching, redness and scaling; neat undiluted oils can sensitise; the allergen may be an oxidised component.

Caveat: newer reviews (2023, 2026) found in search also call the evidence limited and inconsistent; not opened, not cited.

## Ketoconazole (proposed key `ketoconazole`; shampoo)

- **May do:** An antifungal medicine for dandruff and seborrhoeic dermatitis. For dandruff, the NHS describes a shampoo every 3 to 4 days for 2 to 4 weeks, then every 1 to 2 weeks to help keep it from coming back.
- **To know:** Some people get an itchy, sore, red or burning scalp, watering eyes, hair loss or a change in hair texture. Serious reactions are rare. If a doctor prescribed it, use it the way they advised.
- **Pregnancy:** The NHS says ketoconazole shampoo can usually be used in pregnancy and while breastfeeding, after checking with a doctor or pharmacist.

Sources:
1. NHS, Ketoconazole, https://www.nhs.uk/medicines/ketoconazole/: treats dandruff, seborrhoeic dermatitis, pityriasis versicolor; dandruff: every 3 or 4 days for 2 to 4 weeks, then every 1 to 2 weeks; leave 3 to 5 minutes; side effects itchy, irritated, flaking, sore or red skin, burning, watering eyes, hair loss or texture change; serious reactions rare; pregnancy and breastfeeding usually fine after checking (breastfeeding: may need to keep it off breasts or chest).
2. AAD, How to treat dandruff (as above): ketoconazole is a dandruff shampoo active.

## Permethrin (proposed key `permethrin`)

- **May do:** A medicine for scabies. The treatment is usually repeated after about a week. Itching can carry on for up to 4 weeks after treatment; this alone does not mean the treatment failed.
- **To know:** Soon after putting it on, some people feel mild burning, stinging or tingling that passes. Everyone in the home is usually treated at the same time. If a doctor prescribed it, use it the way they advised.
- **Pregnancy:** UK pregnancy guidance (UKTIS) calls permethrin the usual first choice for scabies in pregnancy, and DermNet NZ says it is considered acceptable while breastfeeding too. A doctor or pharmacist can advise.

Sources:
1. DermNet NZ, Scabies, https://dermnetnz.org/topics/scabies: permethrin 5% first-line, whole body 8 to 12 hours, repeat after 7 to 10 days; itch may last several weeks and does not by itself mean failure; considered acceptable in pregnancy and while lactating.
2. Permethrin 5% w/w Cream SmPC (Sandoz; electronic Medicines Compendium), https://www.medicines.org.uk/emc/product/6540/smpc: mild, transient burning, stinging or tingling soon after use; itching may persist up to 4 weeks (reaction to dead mites, not necessarily failure); limited pregnancy data show no indication of risk, systemic absorption very low; milk levels unlikely to matter.
3. UKTIS, Treatment of scabies during pregnancy, https://medicinesinpregnancy.org/leaflets-a-z/scabies: permethrin usually first choice; few pregnant women studied; benefits likely outweigh possible risks.

Also checked: NHS Scabies, https://www.nhs.uk/conditions/scabies/ (repeat 7 days later; itching can carry on a few weeks; everyone in the home treated at the same time). Not in the module's source list (3 maximum); it supports the "everyone in the home" line and could replace the SmPC if the reviewer prefers NHS.

Caveat: NHS has no permethrin medicine page (nhs.uk/medicines/permethrin: 404); the AAD head lice page does not mention permethrin, so head lice is not claimed. Batch 2 products are permethrin soaps; these texts are for the cream and may need a soap note from the reviewer.

## Coal tar (proposed key `coal_tar`)

- **May do:** A long-used treatment for scaly, itchy skin such as psoriasis and eczema, and an active in some dandruff shampoos. It may ease scaling, itching and inflammation.
- **To know:** It smells and can stain skin and clothes. It can make skin and scalp more sun-sensitive, and tar shampoos can discolour light, bleached or tinted hair. Some get stinging at first. If a doctor prescribed it, use it as they advised.
- **Pregnancy:** (none; no source found)

Sources:
1. DermNet NZ, Coal tar, https://dermnetnz.org/topics/coal-tar: used for decades for scaling, itching and inflammation of psoriasis and eczema; characteristic smell; stains skin and clothing; mild stinging or irritation at first; may cause photosensitivity; controversy over cancer potential (raised skin cancer in animal studies, no rise in humans after 75 years of documented use).
2. AAD, How to treat dandruff (as above): coal tar is a dandruff shampoo active; coal tar shampoos can make the scalp more sensitive to UV.
3. AAD, Seborrheic dermatitis self-care, https://www.aad.org/public/diseases/a-z/seborrheic-dermatitis-self-care: tar shampoos can discolour light-coloured, bleached or tinted hair.

Caveat: the cancer-potential point is left out of the consumer text (contested; DermNet says no human increase); the reviewer may want it. EU cosmetics law does not allow coal tars in cosmetics (IC-12 spec); the products here are sold as medicated. EUR-Lex could not be opened to check the entry, so that point is not in the text.

## Zinc pyrithione (`zinc_pyrithione`)

- **May do:** An anti-dandruff ingredient in shampoos. The AAD lists it among the actives to look for in a dandruff shampoo; it may help control flaking with regular use.
- **To know:** It can mildly irritate the skin, and rarely causes a skin allergy. Dandruff shampoo actives can dry the hair; the AAD suggests putting it on the scalp only for curly or coily hair.
- **Pregnancy:** EU chemical experts class zinc pyrithione as a substance that may affect an unborn baby, based on animal studies at high doses. A doctor or pharmacist can advise on dandruff shampoos in pregnancy.

Sources:
1. AAD, How to treat dandruff (as above).
2. EU SCCS, Opinion on Zinc Pyrithione, submission III, SCCS/1614/19 (adopted 3-4 March 2020), https://health.ec.europa.eu/publications/zinc-pyrithione-zpt-submission-iii_en (PDF sccs_o_236.pdf read): acceptable as anti-dandruff in rinse-off hair products up to 1% under Article 15(d); ECHA's RAC adopted (2018) a proposal to classify ZPT as CMR 1B, Repr. 1B with H360D "may damage the unborn child"; ZPT is at least a mild skin irritant; low potential for contact allergy in people; "unlikely to be of concern with respect to fertility", but adverse effects on development were seen at higher doses.

**Discrepancy to flag:** `app/skin/ingredient_data/safety.py` (line 44) says zinc pyrithione "can harm fertility". The SCCS opinion says it is unlikely to be of concern for fertility; the classification is H360D (the unborn child). The safety.py text should be reviewed (not changed here).

Caveat: EU Regulation 2021/1902 (ZPT in Annex II from 1 March 2022, per safety.py) could not be opened (EUR-Lex returned an empty bot-check page), so the "not allowed in EU cosmetics since 2022" point is not in these texts. The SCCS PDF confirms Article 15(2) prohibits CMR 1A/1B substances unless an exception is granted.

## Triclosan (`triclosan`)

- **May do:** An antibacterial ingredient used as a preservative in some toothpastes, soaps and other cosmetics. For hand and body washes, the US FDA found no proof that antibacterial soaps work better than plain soap and water.
- **To know:** EU experts, looking at possible hormone effects, accept it as a preservative within set limits, but not in body lotions, nor in mouthwash for children. The US no longer allows it in consumer antibacterial washes (2016 rule).
- **Pregnancy:** (none; no source found)

Sources:
1. EU SCCS, Scientific advice on triclocarban and triclosan as substances with potential endocrine-disrupting properties, SCCS/1643/22, https://health.ec.europa.eu/document/download/b43f36b5-6a19-4b76-88f5-6c1bf8fd8ade_en?filename=sccs_o_265.pdf: at Annex V entry 25 levels, acceptable in dermally applied products except body lotions; toothpaste 0.3% acceptable alone but not in combination for under-3s; mouthwash 0.2% acceptable for adults alone, not for children and adolescents.
2. US FDA, Skip the antibacterial soap; use plain soap and water, https://www.fda.gov/consumers/consumer-updates/skip-antibacterial-soap-use-plain-soap-and-water: triclosan can no longer be marketed in OTC consumer antiseptic washes (2016 final rule); not enough evidence that antibacterial soaps beat plain soap and water.

Caveat: the "toothpaste and combination under 3" nuance is not in the consumer text (kept short); the reviewer may add it, as the app's under-3 rules note triclosan is not seeded yet (categories.py).

---

## Sources that could not be opened (dropped)

- nhs.uk/medicines/adapalene/ and nhs.uk/medicines/permethrin/ (404).
- NICE NG198 recommendations and BNF adapalene (403).
- dermnetnz.org/topics/adapalene, /permethrin, /tea-tree-oil, /acne-treatment-in-pregnancy (404).
- aad.org/public/diseases/a-z/dandruff-treat (404; replaced by the hair-and-scalp-problems page).
- EUR-Lex Regulation 2021/1902 (empty bot-check page).
- Bozzo et al. 2011, Can Fam Physician, Safety of skin care products during pregnancy (PMC full text not retrievable).
- PubMed abstract pages served a cookie wall; abstracts for PMIDs 31553119, 17014484, 10473963, 25597924 and 36220974 were read from Europe PMC records of the same PMIDs. The module keeps the PubMed URLs as the stable citation.
