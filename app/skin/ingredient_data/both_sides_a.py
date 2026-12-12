"""IC-11 part A: both sides (N-16) for common actives: what it may do, what to know, and a pregnancy point only where a source states one.

Pure data, no imports. English texts follow N-15 (calm, no commands). Bangla texts (*_bn) are PROVISIONAL drafts for the Bangla review.
Every clinical text is PROVISIONAL until the dermatologist review. Sources and what each page says: docs/research/ic11-actives-part-a.md.
"""

ACTIVES = {
    "niacinamide": {
        "may_do": (
            "In studies, 4-5% niacinamide used twice a day helped fade dark spots and even out tone in about 8 weeks, and "
            "helped fine lines and texture over about 12 weeks. It may also help oiliness and a weak skin barrier."
        ),
        "may_do_bn": (
            "গবেষণায় দিনে দুবার ৪-৫% নিয়াসিনামাইড (niacinamide) ব্যবহারে প্রায় ৮ সপ্তাহে কালো দাগ হালকা ও ত্বকের রং "
            "সমান হয়েছে, আর প্রায় ১২ সপ্তাহে সূক্ষ্ম রেখা ও ত্বকের মসৃণতায় উন্নতি দেখা গেছে। তেলতেলে ভাব ও দুর্বল "
            "ত্বকের সুরক্ষা স্তরেও সাহায্য করতে পারে।"
        ),
        "to_know": (
            "Usually well tolerated. In one melasma study, about 1 in 5 people using 4% niacinamide noticed a side effect, "
            "fewer than with hydroquinone. Reviews say good-quality evidence is still limited."
        ),
        "to_know_bn": (
            "সাধারণত ত্বকে ভালোভাবে সহ্য হয়। মেছতার একটি গবেষণায় ৪% নিয়াসিনামাইড ব্যবহারকারীদের প্রায় ৫ জনে ১ জনের "
            "কোনো পার্শ্বপ্রতিক্রিয়া হয়েছিল, হাইড্রোকুইনোনের চেয়ে কম। পর্যালোচনা বলছে, ভালো মানের প্রমাণ এখনও সীমিত।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "Boo YC. Nicotinamide (niacinamide) for skin aging and pigmentation, review. Antioxidants (Basel) "
                    "2021;10:1315"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/34439563/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Wohlrab J, Kreft D. Niacinamide: mechanisms of action and topical use in dermatology. Skin "
                    "Pharmacol Physiol 2014;27:311-5"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/24993939/",
                "checked": "2026-12-12",
            },
        ],
    },
    "kojic_acid": {
        "may_do": (
            "May help fade dark spots and patches such as melasma, often in combination creams; a 2023 melasma review "
            "rated 2% kojic acid cream well. Like other spot treatments, it works slowly."
        ),
        "may_do_bn": (
            "কালো দাগ ও মেছতার মতো ছোপ হালকা করতে সাহায্য করতে পারে, প্রায়ই অন্য উপাদানের সঙ্গে মিশ্র ক্রিমে। ২০২৩ সালের "
            "একটি মেছতা-বিষয়ক পর্যালোচনায় ২% কোজিক অ্যাসিড (kojic acid) ক্রিম ভালো মান পেয়েছে। অন্য দাগের চিকিৎসার মতো "
            "এটিও ধীরে কাজ করে।"
        ),
        "to_know": (
            "Some people develop a skin allergy to it (an itchy, red rash), more likely at higher strengths. EU experts "
            "accept up to 1% in cosmetics, partly because of open questions about hormone effects; US experts expect skin "
            "reactions to be rare below 1%."
        ),
        "to_know_bn": (
            "কারও কারও এতে ত্বকের অ্যালার্জি (চুলকানিসহ লাল র‍্যাশ) হতে পারে, বেশি মাত্রায় সম্ভাবনা বেশি। হরমোনের ওপর "
            "প্রভাব নিয়ে কিছু প্রশ্ন থাকায় ইউরোপের বিশেষজ্ঞরা প্রসাধনীতে ১% পর্যন্ত গ্রহণযোগ্য মনে করেন; যুক্তরাষ্ট্রের "
            "বিশেষজ্ঞদের মতে ১%-এর নিচে ত্বকের প্রতিক্রিয়া কম।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "EU SCCS. Opinion on kojic acid, SCCS/1637/21 (final, adopted 15-16 March 2022)",
                "url": "https://health.ec.europa.eu/publications/kojic-acid_en",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Burnett CL et al. Cosmetic Ingredient Review Expert Panel final report on kojic acid as used in "
                    "cosmetics, 2010 (PMID 21164073)"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/21164073/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol "
                    "Online J 2023;14:769-81"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/",
                "checked": "2026-12-12",
            },
        ],
    },
    "alpha_arbutin": {
        "may_do": (
            "May help fade dark spots and uneven tone, but the evidence is modest: a 2023 melasma review gave arbutin "
            "cream a low (D) grade. Studies ran for months, often alongside other actives."
        ),
        "may_do_bn": (
            "কালো দাগ ও অসমান রং হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ সীমিত: ২০২৩ সালের একটি মেছতা-বিষয়ক পর্যালোচনায় "
            "আরবুটিন (arbutin) ক্রিম নিম্ন (D) মান পেয়েছে। গবেষণাগুলো কয়েক মাস ধরে চলেছে, প্রায়ই অন্য উপাদানের সঙ্গে।"
        ),
        "to_know": (
            "EU experts judged alpha-arbutin acceptable up to 2% in face creams and 0.5% in body lotions. It can release "
            "small amounts of hydroquinone, so makers are asked to keep hydroquinone to the lowest possible traces."
        ),
        "to_know_bn": (
            "ইউরোপের বিশেষজ্ঞরা মুখের ক্রিমে ২% ও বডি লোশনে ০.৫% পর্যন্ত আলফা-আরবুটিন (alpha-arbutin) গ্রহণযোগ্য মনে করেন। "
            "এ থেকে সামান্য হাইড্রোকুইনোন তৈরি হতে পারে, তাই প্রস্তুতকারকদের তা যতটা সম্ভব কম রাখতে বলা হয়।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "EU SCCS. Final opinion on alpha-arbutin and beta-arbutin in cosmetic products, SCCS/1642/22 "
                    "(adopted 31 January 2023)"
                ),
                "url": "https://health.ec.europa.eu/publications/safety-alpha-arbutin-and-beta-arbutin-cosmetic-products_en",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol "
                    "Online J 2023;14:769-81"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/",
                "checked": "2026-12-12",
            },
        ],
    },
    "arbutin": {
        "may_do": (
            "Arbutin (beta-arbutin) may help fade dark spots and uneven tone, but the evidence is modest: a 2023 melasma "
            "review gave arbutin cream a low (D) grade. In one study, a 1% gel was used twice a day for 6 months."
        ),
        "may_do_bn": (
            "আরবুটিন (beta-arbutin) কালো দাগ ও অসমান রং হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ সীমিত: ২০২৩ সালের একটি "
            "মেছতা-বিষয়ক পর্যালোচনায় আরবুটিন ক্রিম নিম্ন (D) মান পেয়েছে। একটি গবেষণায় ১% জেল দিনে দুবার ৬ মাস ব্যবহার "
            "করা হয়েছিল।"
        ),
        "to_know": (
            "EU experts judged arbutin acceptable up to 7% in face creams. Like alpha-arbutin, it can release small "
            "amounts of hydroquinone, so makers are asked to keep hydroquinone to the lowest possible traces."
        ),
        "to_know_bn": (
            "ইউরোপের বিশেষজ্ঞরা মুখের ক্রিমে ৭% পর্যন্ত আরবুটিন গ্রহণযোগ্য মনে করেন। আলফা-আরবুটিনের মতো এ থেকেও সামান্য "
            "হাইড্রোকুইনোন তৈরি হতে পারে, তাই প্রস্তুতকারকদের তা যতটা সম্ভব কম রাখতে বলা হয়।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "EU SCCS. Final opinion on alpha-arbutin and beta-arbutin in cosmetic products, SCCS/1642/22 "
                    "(adopted 31 January 2023)"
                ),
                "url": "https://health.ec.europa.eu/publications/safety-alpha-arbutin-and-beta-arbutin-cosmetic-products_en",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol "
                    "Online J 2023;14:769-81"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/",
                "checked": "2026-12-12",
            },
        ],
    },
    "vitamin_c": {
        "may_do": (
            "Vitamin C on the skin (ascorbic acid, or forms such as sodium ascorbyl phosphate or ethyl ascorbic acid) may "
            "fade dark spots, even out tone and soften fine lines; a 2023 review says long-term use may be needed. "
            "Clinical studies are still limited."
        ),
        "may_do_bn": (
            "ত্বকে ভিটামিন সি (ascorbic acid, বা sodium ascorbyl phosphate, ethyl ascorbic acid-এর মতো রূপ) কালো দাগ "
            "হালকা, রং সমান ও সূক্ষ্ম রেখা নরম করতে পারে; ২০২৩ সালের একটি পর্যালোচনা বলছে, লম্বা সময় ব্যবহার লাগতে পারে। "
            "ক্লিনিক্যাল গবেষণা এখনও সীমিত।"
        ),
        "to_know": (
            "Pure ascorbic acid sometimes causes stinging, redness or dryness; above 20% it may irritate without working "
            "better. Products can turn yellow as they oxidise and may stain skin or clothes. Hives have been reported "
            "rarely."
        ),
        "to_know_bn": (
            "খাঁটি অ্যাসকরবিক অ্যাসিডে কখনো কখনো জ্বালা, লালচে ভাব বা শুষ্কতা হয়; ২০%-এর বেশি হলে বেশি কাজ না করে জ্বালা "
            "করতে পারে। বাতাসে নষ্ট হয়ে পণ্য হলুদ হতে পারে এবং ত্বকে বা কাপড়ে দাগ ফেলতে পারে। খুব কম ক্ষেত্রে আমবাত "
            "(hives) দেখা গেছে।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "Telang PS. Vitamin C in dermatology. Indian Dermatol Online J 2013;4:143-6",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3673383/",
                "checked": "2026-12-12",
            },
            {
                "name": "Al-Niaimi F, Chiang NYZ. Topical vitamin C and the skin. J Clin Aesthet Dermatol 2017;10:14-17",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5605218/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Correia G, Magina S. Topical vitamin C in melasma and photoaging: a systematic review. J Cosmet "
                    "Dermatol 2023;22:1938-45"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/37128827/",
                "checked": "2026-12-12",
            },
        ],
    },
    "tranexamic_acid": {
        # Sprint 11 healthcare review: no cited source states a week-8 difference from placebo; tablets are a medicine.
        "may_do": (
            "A tranexamic acid serum may help fade melasma patches, but the evidence is mixed: a 2024 meta-analysis found "
            "the serum no better than usual care at 8 and 12 weeks. Tablets did better; they are a medicine taken on a "
            "doctor's advice."
        ),
        "may_do_bn": (
            "ট্রানেক্সামিক অ্যাসিড (tranexamic acid) সিরাম মেছতার ছোপ হালকা করতে সাহায্য করতে পারে, তবে প্রমাণ মিশ্র: "
            "২০২৪ সালের একটি বিশ্লেষণে সিরামটি ৮ ও ১২ সপ্তাহে সাধারণ চিকিৎসার চেয়ে ভালো ছিল না। ট্যাবলেট ভালো ছিল; "
            "সেটি ডাক্তারের পরামর্শে খাওয়ার ওষুধ।"
        ),
        "to_know": (
            "Some people get skin irritation, dryness, scaling or redness where it is applied. The AAD notes it comes as a "
            "cream or a pill, and a dermatologist will want to know about any past blood clot."
        ),
        "to_know_bn": (
            "কারও কারও লাগানোর জায়গায় জ্বালা, শুষ্কতা, চামড়া ওঠা বা লালচে ভাব হয়। আমেরিকান একাডেমি অব ডার্মাটোলজি "
            "(AAD) জানায়, এটি ক্রিম বা ট্যাবলেট হিসেবে আসে; আগে কখনো রক্ত জমাট (blood clot) বেঁধে থাকলে চর্মরোগ বিশেষজ্ঞ "
            "তা জানতে চাইবেন।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "Panchal VS et al. Oral, topical and intradermal tranexamic acid in melasma: a meta-analysis. Indian "
                    "Dermatol Online J 2024;15:55-63"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10810386/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Zhang L et al. Tranexamic acid for adults with melasma: a systematic review and meta-analysis. "
                    "Biomed Res Int 2018;2018:1683414"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6247725/",
                "checked": "2026-12-12",
            },
            {
                "name": "American Academy of Dermatology. Melasma: diagnosis and treatment",
                "url": "https://www.aad.org/public/diseases/a-z/melasma-treatment",
                "checked": "2026-12-12",
            },
        ],
    },
    "glutathione": {
        "may_do": (
            "There is little good evidence that glutathione on the skin works. Reviews found small studies where topical "
            "glutathione gave a modest, local evening of tone, and the effect may not last once use ends. Better studies "
            "are needed."
        ),
        "may_do_bn": (
            "ত্বকে লাগানো গ্লুটাথায়ন (glutathione) কাজ করে, এমন ভালো প্রমাণ খুব কম। পর্যালোচনায় কিছু ছোট গবেষণায় লাগানো "
            "জায়গায় সামান্য রং সমান হওয়া দেখা গেছে, আর বন্ধ করলে সেই ফল টিকে নাও থাকতে পারে। আরও ভালো গবেষণা দরকার।"
        ),
        "to_know": (
            "Topical glutathione had few side effects in studies. Glutathione injections are a different matter: a review "
            "found no proof they work, and their side effects led the Philippines FDA to speak out against their use for "
            "skin tone."
        ),
        "to_know_bn": (
            "গবেষণায় ত্বকে লাগানো গ্লুটাথায়নে পার্শ্বপ্রতিক্রিয়া কম দেখা গেছে। ইনজেকশন আলাদা বিষয়: একটি পর্যালোচনায় "
            "এর কার্যকারিতার প্রমাণ পাওয়া যায়নি, আর পার্শ্বপ্রতিক্রিয়ার কারণে ফিলিপাইনের এফডিএ ত্বকের রঙের জন্য এর "
            "ব্যবহারের বিরুদ্ধে প্রকাশ্যে বলেছে।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "Sarkar R et al. Glutathione in skin tone and melasma: a systematic review. Int J Dermatol "
                    "2025;64:992-1004"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/39444151/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Dilokthornsakul W et al. The clinical effect of glutathione on skin color: a systematic review. J "
                    "Cosmet Dermatol 2019;18:728-37"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/30895708/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Sonthalia S et al. Glutathione: facts, myths, evidence and controversies (review). Indian J "
                    "Dermatol Venereol Leprol 2016;82:262-72"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/27088927/",
                "checked": "2026-12-12",
            },
        ],
    },
    "azelaic_acid": {
        "may_do": (
            "May help acne, rosacea redness and dark marks after pimples or melasma. For acne, some improvement often "
            "shows after about 4 weeks, with the best results after months of steady use; rosacea can take up to 12 weeks."
        ),
        "may_do_bn": (
            "ব্রণ, রোসেশিয়ার লালচে ভাব এবং ব্রণের পরের দাগ বা মেছতায় সাহায্য করতে পারে। ব্রণে সাধারণত প্রায় ৪ সপ্তাহে "
            "কিছু উন্নতি দেখা যায়, কয়েক মাস নিয়মিত ব্যবহারে সবচেয়ে ভালো ফল; রোসেশিয়ায় ১২ সপ্তাহ পর্যন্ত লাগতে পারে।"
        ),
        "to_know": (
            "Burning, itching and redness where it is applied are very common with the 20% medicine, often mild. Very "
            "sensitive or eczema-prone skin may get irritated. It can lighten skin a little, more visible on darker skin; "
            "asthma flares are reported."
        ),
        "to_know_bn": (
            "২০% ওষুধটিতে লাগানোর জায়গায় জ্বালা, চুলকানি ও লালচে ভাব খুবই সাধারণ, প্রায়ই মৃদু। খুব সংবেদনশীল বা "
            "একজিমাপ্রবণ ত্বকে জ্বালা হতে পারে। ত্বক কিছুটা হালকা হতে পারে, গাঢ় ত্বকে বেশি চোখে পড়ে; হাঁপানি বেড়ে "
            "যাওয়ার খবরও আছে।"
        ),
        "pregnancy": (
            "Studies in pregnancy are limited, so a doctor can advise. For breastfeeding, the medicine leaflet says the "
            "baby should not touch treated skin or the breast."
        ),
        "pregnancy_bn": (
            "গর্ভাবস্থায় গবেষণা সীমিত, তাই একজন ডাক্তার পরামর্শ দিতে পারেন। বুকের দুধ খাওয়ানোর সময়, ওষুধের লিফলেট বলে, "
            "শিশু যেন লাগানো ত্বক বা স্তন স্পর্শ না করে।"
        ),
        "sources": [
            {
                "name": "DermNet. Azelaic acid",
                "url": "https://dermnetnz.org/topics/azelaic-acid",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Skinoren 20% cream (azelaic acid), Summary of Product Characteristics, electronic medicines "
                    "compendium (UK)"
                ),
                "url": "https://www.medicines.org.uk/emc/product/285/smpc",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Sarkar R et al. Topical and systemic therapies in melasma: a systematic review. Indian Dermatol "
                    "Online J 2023;14:769-81"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10718129/",
                "checked": "2026-12-12",
            },
        ],
    },
    "glycyrrhiza_glabra_root_extract": {
        "may_do": (
            "Licorice root extract may help even out tone and has calming effects in lab studies. Evidence is limited: the "
            "main clinical study (60 days, melasma) used a cream that combined licorice with other plant extracts."
        ),
        "may_do_bn": (
            "যষ্টিমধুর মূলের নির্যাস (licorice extract) ত্বকের রং সমান করতে সাহায্য করতে পারে, আর ল্যাবের গবেষণায় এর "
            "প্রশান্তিদায়ক প্রভাব দেখা গেছে। প্রমাণ সীমিত: মূল ক্লিনিক্যাল গবেষণাটি (৬০ দিন, মেছতা) যষ্টিমধুর সঙ্গে অন্য "
            "উদ্ভিজ্জ নির্যাস মেশানো ক্রিম দিয়ে করা।"
        ),
        "to_know": (
            "Side effects are rarely reported, but there are few good studies in people, so how well it works and for whom "
            "is still uncertain."
        ),
        "to_know_bn": (
            "পার্শ্বপ্রতিক্রিয়ার খবর কম, তবে মানুষের ওপর ভালো গবেষণাও কম, তাই এটি কতটা কাজ করে এবং কার জন্য, তা এখনও "
            "নিশ্চিত নয়।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "Murphy MJ et al. Natural cosmeceutical ingredients for hyperpigmentation in Hispanic and Latino "
                    "women. J Clin Aesthet Dermatol 2021;14:52-56"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8570660/",
                "checked": "2026-12-12",
            },
            {
                "name": "Chan LKW et al. Cosmeceuticals in photoaging: a review. Skin Res Technol 2024;30:e13730",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11375026/",
                "checked": "2026-12-12",
            },
        ],
    },
    "hyaluronic_acid": {
        "may_do": (
            "Hyaluronic acid (sodium hyaluronate) holds water and may help skin feel more hydrated and plump; "
            "dermatologists suggest looking for it in a moisturiser for dry skin."
        ),
        "may_do_bn": (
            "হায়ালুরোনিক অ্যাসিড (sodium hyaluronate) পানি ধরে রাখে এবং ত্বককে আরও আর্দ্র ও টানটান অনুভব করাতে পারে; "
            "শুষ্ক ত্বকের ময়েশ্চারাইজারে চর্মরোগ বিশেষজ্ঞরা এটি খুঁজতে বলেন।"
        ),
        "to_know": (
            "Studies describe it as well tolerated. Much of the published research on wrinkles is by makers of these "
            "products, so benefits beyond hydration are less certain."
        ),
        "to_know_bn": (
            "গবেষণায় এটি সাধারণত ভালোভাবে সহ্য হয় বলে দেখা গেছে। বলিরেখা নিয়ে প্রকাশিত গবেষণার বড় অংশ এসব পণ্যের "
            "প্রস্তুতকারকদের করা, তাই আর্দ্রতার বাইরে উপকার কম নিশ্চিত।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "American Academy of Dermatology. How to pick the right moisturizer for your skin",
                "url": "https://www.aad.org/public/everyday-care/skin-care-basics/dry/pick-moisturizer",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Bravo B et al. Benefits of topical hyaluronic acid for skin quality and signs of skin aging. "
                    "Dermatol Ther 2022;35:e15903"
                ),
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10078143/",
                "checked": "2026-12-12",
            },
        ],
    },
    "ceramides": {
        "may_do": (
            "Ceramides are natural fats of the skin barrier. In a moisturiser they may help dry skin hold moisture and "
            "look less dull or greyish; acne experts suggest ceramide cleansers and moisturisers alongside acne treatment."
        ),
        "may_do_bn": (
            "সেরামাইড (ceramides) ত্বকের সুরক্ষা স্তরের স্বাভাবিক চর্বি। ময়েশ্চারাইজারে থাকলে শুষ্ক ত্বকে আর্দ্রতা ধরে "
            "রাখতে এবং নিষ্প্রভ বা ধূসর ভাব কমাতে সাহায্য করতে পারে; ব্রণ বিশেষজ্ঞরা ব্রণের চিকিৎসার সঙ্গে সেরামাইডযুক্ত "
            "ক্লেনজার ও ময়েশ্চারাইজারের কথা বলেন।"
        ),
        "to_know": (
            "Problems are uncommon, and these sources report no specific side effect. If a ceramide cream stings, "
            "fragrance or alcohol in it is a more likely cause; the AAD notes these can irritate dry, sensitive skin."
        ),
        "to_know_bn": (
            "সমস্যা কম দেখা যায়, আর এই উৎসগুলোতে নির্দিষ্ট কোনো পার্শ্বপ্রতিক্রিয়ার উল্লেখ নেই। সেরামাইড ক্রিমে জ্বালা "
            "করলে এর সুগন্ধি বা অ্যালকোহল বেশি সম্ভাব্য কারণ; AAD জানায়, এগুলো শুষ্ক, সংবেদনশীল ত্বকে জ্বালা করতে পারে।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "American Academy of Dermatology. Dry skin remedies for darker skin tones",
                "url": "https://www.aad.org/public/darker-skin/secrets/dry-skin/dry-skin-remedies-darker-skin",
                "checked": "2026-12-12",
            },
            {
                "name": "American Academy of Dermatology. How to pick the right moisturizer for your skin",
                "url": "https://www.aad.org/public/everyday-care/skin-care-basics/dry/pick-moisturizer",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Schachner LA et al. Acne and the skin barrier: ceramide-containing skincare (consensus review). J "
                    "Cosmet Dermatol 2023;22:2902-9"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/37605504/",
                "checked": "2026-12-12",
            },
        ],
    },
    "panthenol": {
        "may_do": (
            "Panthenol (provitamin B5) may help skin hold moisture, ease dryness and irritation, and support healing of "
            "small wounds; in studies, irritated skin improved over 3-4 weeks."
        ),
        "may_do_bn": (
            "প্যানথেনল (provitamin B5) ত্বকে আর্দ্রতা ধরে রাখতে, শুষ্কতা ও জ্বালা কমাতে এবং ছোট ক্ষত সারাতে সাহায্য করতে "
            "পারে; গবেষণায় জ্বালা হওয়া ত্বক ৩-৪ সপ্তাহে ভালো হয়েছে।"
        ),
        "to_know": "Usually well tolerated, with a low chance of irritation or skin allergy.",
        "to_know_bn": "সাধারণত ভালোভাবে সহ্য হয়; জ্বালা বা ত্বকের অ্যালার্জির সম্ভাবনা কম।",
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "Ebner F et al. Topical use of dexpanthenol in skin disorders. Am J Clin Dermatol 2002;3:427-33",
                "url": "https://pubmed.ncbi.nlm.nih.gov/12113650/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Proksch E et al. Topical use of dexpanthenol: a 70th anniversary article. J Dermatolog Treat "
                    "2017;28:766-73"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/28503966/",
                "checked": "2026-12-12",
            },
        ],
    },
    "centella": {
        "may_do": (
            "Centella asiatica (thankuni) may help small wounds and scars heal and is used to calm skin. Most evidence is "
            "on wound healing; studies on everyday skincare claims are fewer."
        ),
        "may_do_bn": (
            "থানকুনি (centella asiatica) ছোট ক্ষত ও দাগ সারাতে সাহায্য করতে পারে এবং ত্বক শান্ত করতে ব্যবহার হয়। বেশিরভাগ "
            "প্রমাণ ক্ষত সারানো নিয়ে; দৈনন্দিন ত্বকচর্চার দাবি নিয়ে গবেষণা কম।"
        ),
        "to_know": (
            "Side effects are rare. Reported cases include eczema on the hands after 3 months of a centella cream and an "
            "itchy, blistering rash after 20 days."
        ),
        "to_know_bn": (
            "পার্শ্বপ্রতিক্রিয়া বিরল। জানা ঘটনার মধ্যে আছে থানকুনির ক্রিম ৩ মাস ব্যবহারের পর হাতে একজিমা, এবং ২০ দিন পর "
            "চুলকানিসহ ফোসকাযুক্ত র‍্যাশ।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": "Bylka W et al. Centella asiatica in cosmetology. Postepy Dermatol Alergol 2013;30:46-9",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3834700/",
                "checked": "2026-12-12",
            },
        ],
    },
    "bakuchiol": {
        "may_do": (
            "In a 12-week study, 0.5% bakuchiol cream used twice a day reduced wrinkles and dark spots about as much as "
            "0.5% retinol. It may also help acne and marks after pimples; only a few clinical studies exist."
        ),
        "may_do_bn": (
            "১২ সপ্তাহের একটি গবেষণায় দিনে দুবার ০.৫% বাকুচিওল (bakuchiol) ক্রিম বলিরেখা ও কালো দাগ প্রায় ০.৫% রেটিনলের "
            "মতোই কমিয়েছে। ব্রণ ও ব্রণের পরের দাগেও সাহায্য করতে পারে; তবে ক্লিনিক্যাল গবেষণা অল্প কয়েকটি।"
        ),
        "to_know": (
            "Tends to be gentler than retinol: in that study, retinol users had more peeling and stinging. One case of an "
            "allergic skin rash (contact dermatitis) has been reported."
        ),
        "to_know_bn": (
            "রেটিনলের চেয়ে মৃদু হওয়ার প্রবণতা আছে: ওই গবেষণায় রেটিনল ব্যবহারকারীদের বেশি চামড়া ওঠা ও জ্বালা হয়েছে। "
            "একটি ক্ষেত্রে ত্বকের অ্যালার্জিজনিত র‍্যাশ (contact dermatitis) পাওয়া গেছে।"
        ),
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {
                "name": (
                    "Dhaliwal S et al. Randomized double-blind trial of topical bakuchiol and retinol for facial "
                    "photoageing. Br J Dermatol 2019;180:289-96"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/29947134/",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Puyana C et al. Applications of bakuchiol in dermatology: systematic review. J Cosmet Dermatol "
                    "2022;21:6636-43"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/36176207/",
                "checked": "2026-12-12",
            },
        ],
    },
    "zinc_oxide": {
        "may_do": (
            "A mineral sunscreen filter that covers UVB and the full UVA range. With enough sunscreen, it helps protect "
            "against sunburn and sun-related skin ageing."
        ),
        "may_do_bn": (
            "জিংক অক্সাইড (zinc oxide) একটি খনিজ সানস্ক্রিন উপাদান, যা UVB ও পুরো UVA রশ্মি থেকে সুরক্ষা দেয়। যথেষ্ট "
            "পরিমাণে লাগালে রোদে পোড়া ও রোদের কারণে ত্বক বুড়িয়ে যাওয়া থেকে রক্ষা করতে সাহায্য করে।"
        ),
        "to_know": (
            "Can leave a white cast; smaller (nano) particles are much less visible. It is not absorbed through the skin, "
            "so the health risk is low; breathing in spray sunscreen is the main concern. Less likely to irritate than "
            "chemical filters."
        ),
        "to_know_bn": (
            "ত্বকে সাদা আভা রেখে যেতে পারে; ছোট (ন্যানো) কণা অনেক কম চোখে পড়ে। এটি ত্বক দিয়ে শরীরে ঢোকে না, তাই "
            "স্বাস্থ্যঝুঁকি কম; স্প্রে সানস্ক্রিন নিঃশ্বাসে টেনে নেওয়াই মূল চিন্তা। রাসায়নিক উপাদানের চেয়ে জ্বালা করার "
            "সম্ভাবনা কম।"
        ),
        "pregnancy": (
            "DermNet says mineral sunscreens such as zinc oxide may be preferred in pregnancy and breastfeeding, and "
            "suggests keeping sunscreen away from the areola while breastfeeding."
        ),
        "pregnancy_bn": (
            "ডার্মনেট (DermNet) বলছে, গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় জিংক অক্সাইডের মতো খনিজ সানস্ক্রিন বেশি "
            "উপযুক্ত হতে পারে, আর দুধ খাওয়ানোর সময় স্তনবৃন্তের চারপাশে সানস্ক্রিন না লাগানোর পরামর্শ দেয়।"
        ),
        "sources": [
            {
                "name": "DermNet. Topical sunscreen agents (reviewed June 2023)",
                "url": "https://dermnetnz.org/topics/topical-sunscreen-agents",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Schneider SL, Lim HW. A review of inorganic UV filters zinc oxide and titanium dioxide. "
                    "Photodermatol Photoimmunol Photomed 2019;35:442-6"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/30444533/",
                "checked": "2026-12-12",
            },
        ],
    },
    "titanium_dioxide": {
        "may_do": (
            "A mineral sunscreen filter that protects well against UVB and shorter UVA rays, but only partly against "
            "longer UVA rays. With enough sunscreen, it helps protect against sunburn and sun-related skin ageing."
        ),
        "may_do_bn": (
            "টাইটানিয়াম ডাইঅক্সাইড (titanium dioxide) একটি খনিজ সানস্ক্রিন উপাদান, যা UVB ও ছোট তরঙ্গের UVA থেকে ভালো, "
            "কিন্তু লম্বা তরঙ্গের UVA থেকে আংশিক সুরক্ষা দেয়। যথেষ্ট পরিমাণে লাগালে রোদে পোড়া ও রোদের কারণে ত্বক "
            "বুড়িয়ে যাওয়া থেকে রক্ষা করতে সাহায্য করে।"
        ),
        "to_know": (
            "Can leave a white cast; smaller (nano) particles are much less visible. It is not absorbed through the skin, "
            "so the health risk is low; breathing in spray sunscreen is the main concern. Less likely to irritate than "
            "chemical filters."
        ),
        "to_know_bn": (
            "ত্বকে সাদা আভা রেখে যেতে পারে; ছোট (ন্যানো) কণা অনেক কম চোখে পড়ে। এটি ত্বক দিয়ে শরীরে ঢোকে না, তাই "
            "স্বাস্থ্যঝুঁকি কম; স্প্রে সানস্ক্রিন নিঃশ্বাসে টেনে নেওয়াই মূল চিন্তা। রাসায়নিক উপাদানের চেয়ে জ্বালা করার "
            "সম্ভাবনা কম।"
        ),
        "pregnancy": (
            "DermNet says mineral sunscreens such as titanium dioxide may be preferred in pregnancy and breastfeeding, and "
            "suggests keeping sunscreen away from the areola while breastfeeding."
        ),
        "pregnancy_bn": (
            "ডার্মনেট (DermNet) বলছে, গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় টাইটানিয়াম ডাইঅক্সাইডের মতো খনিজ সানস্ক্রিন "
            "বেশি উপযুক্ত হতে পারে, আর দুধ খাওয়ানোর সময় স্তনবৃন্তের চারপাশে সানস্ক্রিন না লাগানোর পরামর্শ দেয়।"
        ),
        "sources": [
            {
                "name": "DermNet. Topical sunscreen agents (reviewed June 2023)",
                "url": "https://dermnetnz.org/topics/topical-sunscreen-agents",
                "checked": "2026-12-12",
            },
            {
                "name": (
                    "Schneider SL, Lim HW. A review of inorganic UV filters zinc oxide and titanium dioxide. "
                    "Photodermatol Photoimmunol Photomed 2019;35:442-6"
                ),
                "url": "https://pubmed.ncbi.nlm.nih.gov/30444533/",
                "checked": "2026-12-12",
            },
        ],
    },
}
