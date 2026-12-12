"""IC-11 part B: "both sides" texts for actives and medicated actives (N-15, N-16). Pure data, no imports.

Research and the check notes for every source: docs/research/ic11-actives-part-b.md (each page opened on 12 Dec 2026).
English texts are drafts for the healthcare reviewer and the dermatologist package. Every *_bn text is PROVISIONAL
(docs/review/bangla-review.md). An empty "pregnancy" means no source used here states a pregnancy point.

ACTIVES uses Ingredient keys that exist today (inci_1.py, inci_2.py). PROPOSED_KEY_ACTIVES holds actives with no
Ingredient row yet (keys proposed). SHAMPOO_VARIANTS holds the rinse-off scalp text for an active that has one key.
"""

ACTIVES = {
    "salicylic_acid": {
        "may_do": "It may help unclog pores and ease blackheads, whiteheads and mild spots. With acne treatments, some change "
                  "often shows in 4 to 6 weeks; clearing can take 2 to 3 months or longer.",
        "may_do_bn": "এটি লোমকূপ খুলতে এবং ব্ল্যাকহেড, হোয়াইটহেড ও হালকা ব্রণ কমাতে সাহায্য করতে পারে। ব্রণের চিকিৎসায় সাধারণত "
                     "৪ থেকে ৬ সপ্তাহে কিছু পরিবর্তন দেখা যায়; পুরোপুরি পরিষ্কার হতে ২ থেকে ৩ মাস বা তার বেশি লাগতে পারে।",
        "to_know": "It can sting or irritate the skin, more so on broken or sore skin. Children's skin gets irritated more easily "
                   "and absorbs more; DermNet NZ says it is generally not used under age 2. Heavy use raises how much is absorbed.",
        "to_know_bn": "এটি ত্বকে জ্বালা বা চুলকানি করতে পারে, বিশেষ করে কাটা বা ঘা থাকা ত্বকে। শিশুদের ত্বক সহজে জ্বালা করে এবং "
                      "বেশি শোষণ করে; DermNet NZ বলে, ২ বছরের কম বয়সে সাধারণত এটি ব্যবহার হয় না। বেশি ব্যবহারে শোষণও বাড়ে।",
        "pregnancy": "DermNet NZ lists low-strength salicylic acid as usable in pregnancy, but not high-strength products. It can be "
                     "absorbed through the skin, so a doctor can advise if you are pregnant or breastfeeding.",
        "pregnancy_bn": "DermNet NZ-এর মতে গর্ভাবস্থায় কম মাত্রার স্যালিসাইলিক অ্যাসিড (salicylic acid) ব্যবহার করা যায়, বেশি মাত্রার "
                        "পণ্য নয়। এটি ত্বক দিয়ে শরীরে যেতে পারে, তাই গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় ডাক্তার পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "DermNet NZ: Salicylic acid", "url": "https://dermnetnz.org/topics/salicylic-acid", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Acne in pregnancy", "url": "https://dermnetnz.org/topics/acne-in-pregnancy", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: 9 things to try when acne won't clear",
             "url": "https://www.aad.org/public/diseases/acne/diy/wont-clear", "checked": "2026-12-12"},
        ],
    },
    "glycolic_acid": {
        "may_do": "It may loosen dull surface skin cells so skin looks smoother, and may help acne-prone skin. DermNet NZ describes "
                  "the change from glycolic acid treatments as gradual, over a few months.",
        "may_do_bn": "এটি ত্বকের ওপরের মরা কোষ আলগা করে ত্বক মসৃণ দেখাতে পারে, এবং ব্রণপ্রবণ ত্বকে সাহায্য করতে পারে। DermNet NZ-এর মতে "
                     "গ্লাইকোলিক অ্যাসিড (glycolic acid) চিকিৎসার পরিবর্তন ধীরে, কয়েক মাস ধরে আসে।",
        "to_know": "It can sting and leave skin a little pink, with some peeling for a few days. AHAs can make skin more sensitive "
                   "to the sun; the US FDA advises sunscreen while using them and for a week after. Stronger products cause more reactions.",
        "to_know_bn": "এতে হালকা জ্বালা হতে পারে, ত্বক একটু গোলাপি হতে পারে এবং কয়েক দিন চামড়া উঠতে পারে। এএইচএ (AHA) ত্বককে রোদে বেশি "
                      "সংবেদনশীল করতে পারে; মার্কিন FDA ব্যবহারের সময় ও পরের এক সপ্তাহ সানস্ক্রিনের কথা বলে। বেশি শক্তির পণ্যে প্রতিক্রিয়া বেশি হয়।",
        "pregnancy": "DermNet NZ says glycolic acid facial treatments can be used in pregnancy. A doctor can advise about strong peels.",
        "pregnancy_bn": "DermNet NZ-এর মতে গর্ভাবস্থায় গ্লাইকোলিক অ্যাসিডের ফেসিয়াল চিকিৎসা নেওয়া যায়। কড়া পিলের ব্যাপারে ডাক্তার পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "DermNet NZ: Alpha hydroxy acid facial treatments",
             "url": "https://dermnetnz.org/topics/alpha-hydroxy-acid-facial-treatments", "checked": "2026-12-12"},
            {"name": "US FDA: Alpha Hydroxy Acids", "url": "https://www.fda.gov/cosmetics/cosmetic-ingredients/alpha-hydroxy-acids",
             "checked": "2026-12-12"},
        ],
    },
    "lactic_acid": {
        "may_do": "It may gently loosen dead surface cells for smoother-looking skin. It also draws water into the top layer of "
                  "skin, which is why it is used in moisturisers for dry, rough skin.",
        "may_do_bn": "এটি ত্বকের ওপরের মরা কোষ আলতোভাবে আলগা করে ত্বক মসৃণ দেখাতে পারে। এটি ত্বকের ওপরের স্তরে পানি টেনে ধরে রাখে, "
                     "তাই শুষ্ক ও খসখসে ত্বকের ময়েশ্চারাইজারে এটি ব্যবহার হয়।",
        "to_know": "Like other acidic creams, it may sting on scratched or cracked skin. AHAs can make skin more sensitive to the sun; "
                   "the US FDA advises sunscreen while using them and for a week after.",
        "to_know_bn": "অন্যান্য অ্যাসিডযুক্ত ক্রিমের মতো এটি আঁচড় লাগা বা ফাটা ত্বকে জ্বালা করতে পারে। এএইচএ (AHA) ত্বককে রোদে বেশি "
                      "সংবেদনশীল করতে পারে; মার্কিন FDA ব্যবহারের সময় ও পরের এক সপ্তাহ সানস্ক্রিনের কথা বলে।",
        "pregnancy": "DermNet NZ says AHA facial treatments, which include lactic acid, can be used in pregnancy.",
        "pregnancy_bn": "DermNet NZ-এর মতে ল্যাকটিক অ্যাসিডসহ (lactic acid) এএইচএ ফেসিয়াল চিকিৎসা গর্ভাবস্থায় নেওয়া যায়।",
        "sources": [
            {"name": "DermNet NZ: Emollients and moisturisers", "url": "https://dermnetnz.org/topics/emollients-and-moisturisers",
             "checked": "2026-12-12"},
            {"name": "US FDA: Alpha Hydroxy Acids", "url": "https://www.fda.gov/cosmetics/cosmetic-ingredients/alpha-hydroxy-acids",
             "checked": "2026-12-12"},
            {"name": "DermNet NZ: Alpha hydroxy acid facial treatments",
             "url": "https://dermnetnz.org/topics/alpha-hydroxy-acid-facial-treatments", "checked": "2026-12-12"},
        ],
    },
    "mandelic_acid": {
        "may_do": "It may help mild to moderate acne. Evidence is limited: in one small 12-week trial of clinic peels (45%), it worked "
                  "about as well as a salicylic acid peel. Everyday-strength products have had little study.",
        "may_do_bn": "এটি হালকা থেকে মাঝারি ব্রণে সাহায্য করতে পারে। প্রমাণ সীমিত: ১২ সপ্তাহের একটি ছোট গবেষণায় ক্লিনিকে দেওয়া ৪৫% পিল "
                     "স্যালিসাইলিক অ্যাসিড পিলের মতোই কাজ করেছে। সাধারণ মাত্রার পণ্য নিয়ে গবেষণা খুব কম।",
        "to_know": "In that trial it caused fewer side effects than the salicylic acid peel. As an AHA-type acid it may sting, and it "
                   "may make skin more sun-sensitive, as the US FDA reports for AHAs in general.",
        "to_know_bn": "ওই গবেষণায় স্যালিসাইলিক অ্যাসিড পিলের চেয়ে এতে পার্শ্বপ্রতিক্রিয়া কম ছিল। এএইচএ ধরনের অ্যাসিড হিসেবে এটি জ্বালা করতে "
                      "পারে এবং ত্বককে রোদে বেশি সংবেদনশীল করতে পারে, যেমনটা মার্কিন FDA সাধারণভাবে এএইচএ নিয়ে বলে।",
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {"name": "Sarkar R et al. (2020), J Cosmet Dermatol: 45% mandelic acid vs 30% salicylic acid peels in acne (PMID 31553119)",
             "url": "https://pubmed.ncbi.nlm.nih.gov/31553119/", "checked": "2026-12-12"},
            {"name": "US FDA: Alpha Hydroxy Acids", "url": "https://www.fda.gov/cosmetics/cosmetic-ingredients/alpha-hydroxy-acids",
             "checked": "2026-12-12"},
        ],
    },
    "retinol": {
        "may_do": "It may help fine lines, uneven texture and clogged pores over time. Evidence for cosmetic retinol is weaker than "
                  "for prescription retinoids: reviews call its effect modest, and well-designed trials are few.",
        "may_do_bn": "সময়ের সাথে এটি সূক্ষ্ম রেখা, অসমান ত্বক ও বন্ধ লোমকূপে সাহায্য করতে পারে। প্রসাধনীর রেটিনলের (retinol) প্রমাণ "
                     "প্রেসক্রিপশনের রেটিনয়েডের চেয়ে দুর্বল: গবেষণা পর্যালোচনায় এর প্রভাব সামান্য, আর ভালো মানের গবেষণা কম।",
        "to_know": "Retinol is usually milder than prescription retinoids, but some people get redness, dryness and peeling, and skin "
                   "can become more sun-sensitive. It can sting near the eyes and lips and can make eczema worse.",
        "to_know_bn": "রেটিনল সাধারণত প্রেসক্রিপশনের রেটিনয়েডের চেয়ে মৃদু, তবে কারও ত্বক লাল, শুষ্ক হতে ও চামড়া উঠতে পারে, এবং ত্বক রোদে "
                      "বেশি সংবেদনশীল হতে পারে। চোখ ও ঠোঁটের কাছে জ্বালা করতে পারে এবং একজিমা বাড়াতে পারে।",
        "pregnancy": "Large amounts of vitamin A can affect an unborn baby. EU experts set the retinol limits in cosmetics with this "
                     "in mind, and food adds to the total. If you are pregnant, trying or breastfeeding, a doctor or pharmacist can advise.",
        "pregnancy_bn": "বেশি পরিমাণ ভিটামিন এ গর্ভের শিশুর ওপর প্রভাব ফেলতে পারে। ইউরোপীয় বিশেষজ্ঞরা এ কথা মাথায় রেখেই প্রসাধনীতে রেটিনলের "
                        "সীমা ঠিক করেছেন, আর খাবার থেকেও ভিটামিন এ যোগ হয়। গর্ভাবস্থায়, গর্ভধারণের চেষ্টায় বা বুকের দুধ খাওয়ানোর সময় "
                        "ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "DermNet NZ: Topical retinoids", "url": "https://dermnetnz.org/topics/topical-retinoids", "checked": "2026-12-12"},
            {"name": "Milosheska D, Roskar R (2022), Adv Ther: Use of retinoids in topical antiaging treatments (PMID 36220974)",
             "url": "https://pubmed.ncbi.nlm.nih.gov/36220974/", "checked": "2026-12-12"},
            {"name": "EU SCCS: Revision of the opinion on Vitamin A (SCCS/1639/21)",
             "url": "https://health.ec.europa.eu/publications/revision-scientific-opinion-sccs157616-vitamin-retinol-retinyl-acetate-retinyl-palmitate_en",
             "checked": "2026-12-12"},
        ],
    },
    "benzoyl_peroxide": {
        "may_do": "It may reduce acne spots by lowering acne bacteria. The NHS says it usually starts to work within 4 weeks; if acne "
                  "is not better after 12 weeks, a pharmacist or GP can advise.",
        "may_do_bn": "এটি ব্রণের জীবাণু কমিয়ে ব্রণ কমাতে পারে। NHS-এর মতে এটি সাধারণত ৪ সপ্তাহের মধ্যে কাজ শুরু করে; ১২ সপ্তাহ পরেও ভালো "
                     "না হলে ফার্মাসিস্ট বা ডাক্তার পরামর্শ দিতে পারেন।",
        "to_know": "Skin can feel hot, itchy or sore, or turn red, dry or peel, often easing after a few days. It can bleach clothes, "
                   "towels and hair, and makes skin more sun-sensitive. Starting at 2.5% may mean less dryness (AAD).",
        "to_know_bn": "ত্বক গরম, চুলকানি বা ব্যথা লাগতে পারে, লাল বা শুষ্ক হতে ও চামড়া উঠতে পারে; প্রায়ই কয়েক দিনে কমে যায়। এটি কাপড়, "
                      "তোয়ালে ও চুলের রং উঠিয়ে দিতে পারে, এবং ত্বককে রোদে বেশি সংবেদনশীল করে। ২.৫% দিয়ে শুরু করলে শুষ্কতা কম হতে পারে (AAD)।",
        "pregnancy": "The NHS says it can usually be used in pregnancy after checking with a doctor. It may also be used while "
                     "breastfeeding after checking with a pharmacist or doctor, kept off the breasts.",
        "pregnancy_bn": "NHS-এর মতে ডাক্তারের সাথে কথা বলে সাধারণত গর্ভাবস্থায় এটি ব্যবহার করা যায়। ফার্মাসিস্ট বা ডাক্তারের সাথে কথা বলে "
                        "বুকের দুধ খাওয়ানোর সময়ও ব্যবহার করা যেতে পারে, তবে স্তনে না লাগিয়ে।",
        "sources": [
            {"name": "NHS: Benzoyl peroxide", "url": "https://www.nhs.uk/medicines/benzoyl-peroxide/", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: Adult acne treatment dermatologists recommend",
             "url": "https://www.aad.org/public/diseases/acne/diy/adult-acne-treatment", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Acne in pregnancy", "url": "https://dermnetnz.org/topics/acne-in-pregnancy", "checked": "2026-12-12"},
        ],
    },
    "sulfur": {
        "may_do": "It may help acne, dandruff and seborrhoeic dermatitis by gently peeling the skin and acting against germs. It is "
                  "an old treatment, and a 2025 review says the clinical evidence for it is limited.",
        "may_do_bn": "এটি ত্বক আলতোভাবে তুলে এবং জীবাণুর বিরুদ্ধে কাজ করে ব্রণ, খুশকি ও সেবোরিক ডার্মাটাইটিসে সাহায্য করতে পারে। এটি পুরোনো "
                     "চিকিৎসা; ২০২৫ সালের একটি পর্যালোচনা বলে এর পক্ষে ক্লিনিক্যাল প্রমাণ সীমিত।",
        "to_know": "The most common side effects are a bad smell and dry, eczema-like skin. Some people get irritation, and rarely a "
                   "skin allergy.",
        "to_know_bn": "সবচেয়ে সাধারণ পার্শ্বপ্রতিক্রিয়া হলো বাজে গন্ধ এবং শুষ্ক, একজিমার মতো ত্বক। কারও জ্বালা হয়, আর কদাচিৎ ত্বকের অ্যালার্জি।",
        "pregnancy": "A 2025 review says sulfur products under 6% are considered likely acceptable in pregnancy and breastfeeding, "
                     "though use over large areas of skin has not been studied. A doctor can advise.",
        "pregnancy_bn": "২০২৫ সালের একটি পর্যালোচনা বলে, ৬%-এর কম সালফারের (sulfur) পণ্য গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় সম্ভবত "
                        "ব্যবহার করা যায়, তবে শরীরের বড় অংশে ব্যবহার নিয়ে গবেষণা হয়নি। ডাক্তার পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "Chen YJ et al. (2025), J Cosmet Dermatol: Sulfur and its derivatives in dermatology, a narrative review",
             "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12355337/", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: How to treat dandruff",
             "url": "https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Topical treatment for acne", "url": "https://dermnetnz.org/topics/topical-treatment-for-acne",
             "checked": "2026-12-12"},
        ],
    },
    "melaleuca_alternifolia_leaf_oil": {
        "may_do": "It may help mild acne a little. The evidence is low quality: a Cochrane review found one trial where a tea tree oil "
                  "gel reduced spots more than a dummy gel.",
        "may_do_bn": "এটি হালকা ব্রণে কিছুটা সাহায্য করতে পারে। প্রমাণ দুর্বল: একটি কোক্রেন পর্যালোচনায় মাত্র একটি গবেষণা পাওয়া গেছে, "
                     "যেখানে টি ট্রি অয়েল (tea tree oil) জেল সাধারণ জেলের চেয়ে বেশি ব্রণ কমিয়েছে।",
        "to_know": "Some people get redness or irritation, more often with old or air-exposed oil. It is a known cause of skin allergy "
                   "(itchy, red, scaly rash), more so when used undiluted. Swallowed, it can cause confusion and loss of coordination.",
        "to_know_bn": "কারও ত্বক লাল হয় বা জ্বালা করে, বিশেষ করে পুরোনো বা বাতাসে খোলা থাকা তেলে। এটি ত্বকের অ্যালার্জির (চুলকানি, লাল, "
                      "খসখসে র‍্যাশ) একটি জানা কারণ, বিশেষ করে পাতলা না করে লাগালে। গিলে ফেললে বিভ্রান্তি ও ভারসাম্য হারানো হতে পারে।",
        "pregnancy": "The US NCCIH says skin products with tea tree oil may be acceptable during pregnancy and breastfeeding.",
        "pregnancy_bn": "মার্কিন NCCIH-এর মতে টি ট্রি অয়েলযুক্ত ত্বকের পণ্য গর্ভাবস্থায় ও বুকের দুধ খাওয়ানোর সময় সম্ভবত ব্যবহার করা যায়।",
        "sources": [
            {"name": "US NCCIH (NIH): Tea tree oil", "url": "https://www.nccih.nih.gov/health/tea-tree-oil", "checked": "2026-12-12"},
            {"name": "Cao H et al. (2015), Cochrane Database Syst Rev: Complementary therapies for acne vulgaris (PMID 25597924)",
             "url": "https://pubmed.ncbi.nlm.nih.gov/25597924/", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Allergic contact dermatitis to essential oils",
             "url": "https://dermnetnz.org/topics/allergic-contact-dermatitis-to-essential-oils", "checked": "2026-12-12"},
        ],
    },
    "zinc_pyrithione": {
        "may_do": "An anti-dandruff ingredient in shampoos. The AAD lists it among the actives to look for in a dandruff shampoo; it "
                  "may help control flaking with regular use.",
        "may_do_bn": "শ্যাম্পুতে ব্যবহৃত একটি খুশকি-রোধী উপাদান। AAD খুশকির শ্যাম্পুতে যেসব উপাদান দেখতে বলে, এটি তার একটি; নিয়মিত "
                     "ব্যবহারে খুশকি নিয়ন্ত্রণে সাহায্য করতে পারে।",
        "to_know": "It can mildly irritate the skin, and rarely causes a skin allergy. Dandruff shampoo actives can dry the hair; for "
                   "curly or coily hair, the AAD suggests putting it on the scalp only.",
        "to_know_bn": "এটি ত্বকে হালকা জ্বালা করতে পারে, আর কদাচিৎ অ্যালার্জি করে। খুশকির শ্যাম্পুর উপাদান চুল শুষ্ক করতে পারে; কোঁকড়া চুলে "
                      "AAD শুধু মাথার ত্বকে লাগানোর কথা বলে।",
        "pregnancy": "EU chemical experts class zinc pyrithione as a substance that may affect an unborn baby, based on animal studies "
                     "at high doses. A doctor or pharmacist can advise on dandruff shampoos in pregnancy.",
        "pregnancy_bn": "ইউরোপীয় রাসায়নিক বিশেষজ্ঞরা প্রাণীর ওপর বেশি মাত্রার গবেষণার ভিত্তিতে জিংক পাইরিথিওনকে (zinc pyrithione) গর্ভের "
                        "শিশুর ওপর প্রভাব ফেলতে পারে এমন উপাদান হিসেবে ধরেন। গর্ভাবস্থায় খুশকির শ্যাম্পু নিয়ে ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "American Academy of Dermatology: How to treat dandruff",
             "url": "https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat", "checked": "2026-12-12"},
            {"name": "EU SCCS: Opinion on Zinc Pyrithione (ZPT), submission III (SCCS/1614/19)",
             "url": "https://health.ec.europa.eu/publications/zinc-pyrithione-zpt-submission-iii_en", "checked": "2026-12-12"},
        ],
    },
    "triclosan": {
        "may_do": "An antibacterial ingredient used as a preservative in some toothpastes, soaps and other cosmetics. For hand and "
                  "body washes, the US FDA found no proof that antibacterial soaps work better than plain soap and water.",
        "may_do_bn": "একটি ব্যাকটেরিয়ারোধী উপাদান, কিছু টুথপেস্ট, সাবান ও প্রসাধনীতে প্রিজারভেটিভ হিসেবে থাকে। হাত ও শরীর ধোয়ার ক্ষেত্রে "
                     "মার্কিন FDA দেখেছে, ব্যাকটেরিয়ারোধী সাবান সাধারণ সাবান-পানির চেয়ে ভালো কাজ করে এমন প্রমাণ নেই।",
        "to_know": "EU experts, looking at possible hormone effects, accept it as a preservative within set limits, but not in body "
                   "lotions, nor in mouthwash for children. The US no longer allows it in consumer antibacterial washes (2016 rule).",
        "to_know_bn": "হরমোনের ওপর সম্ভাব্য প্রভাব বিবেচনা করে ইউরোপীয় বিশেষজ্ঞরা নির্দিষ্ট সীমার মধ্যে একে প্রিজারভেটিভ হিসেবে মেনে নেন, তবে "
                      "বডি লোশনে নয়, শিশুদের মাউথওয়াশেও নয়। যুক্তরাষ্ট্রে ২০১৬ সালের নিয়মে সাধারণ ব্যাকটেরিয়ারোধী হাত-শরীর ধোয়ার পণ্যে এটি আর অনুমোদিত নয়।",
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {"name": "EU SCCS: Scientific advice on triclocarban and triclosan, potential endocrine disruptors (SCCS/1643/22)",
             "url": "https://health.ec.europa.eu/document/download/b43f36b5-6a19-4b76-88f5-6c1bf8fd8ade_en?filename=sccs_o_265.pdf",
             "checked": "2026-12-12"},
            {"name": "US FDA: Skip the antibacterial soap; use plain soap and water",
             "url": "https://www.fda.gov/consumers/consumer-updates/skip-antibacterial-soap-use-plain-soap-and-water", "checked": "2026-12-12"},
        ],
    },
}

# Actives with no Ingredient row today. Proposed keys; an Ingredient row (and its synonyms) is needed before these can show.
# retinal: today "retinal" and "retinaldehyde" are synonyms of the "retinol" row (inci_1.py); adapalene is folded into the
# retinol family by skin/ingredients/match.py FAMILIES.
PROPOSED_KEY_ACTIVES = {
    "retinal": {
        "may_do": "Retinal (retinaldehyde) is a vitamin A form that the skin turns into retinoic acid. A review ranks it among the "
                  "stronger cosmetic retinoids for skin renewal and photoageing, but the trials behind it are small and few.",
        "may_do_bn": "রেটিনাল (retinaldehyde) ভিটামিন এ-এর একটি রূপ, যা ত্বক রেটিনোয়িক অ্যাসিডে বদলে নেয়। একটি পর্যালোচনায় একে প্রসাধনীর "
                     "শক্তিশালী রেটিনয়েডগুলোর একটি বলা হয়েছে, তবে এর পক্ষে গবেষণা ছোট ও কম।",
        "to_know": "In studies it caused less irritation than prescription tretinoin, but some people still get redness, scaling and "
                   "peeling. Like other retinoids, it may make skin more sun-sensitive.",
        "to_know_bn": "গবেষণায় এটি প্রেসক্রিপশনের ট্রেটিনয়িনের চেয়ে কম জ্বালা করেছে, তবু কারও ত্বক লাল হয়, খসখসে হয় ও চামড়া ওঠে। অন্য "
                      "রেটিনয়েডের মতো এটি ত্বককে রোদে বেশি সংবেদনশীল করতে পারে।",
        "pregnancy": "Retinal is a vitamin A form. Retinoids as a group can affect an unborn baby (DermNet NZ), so a doctor or "
                     "pharmacist can advise if you are pregnant, trying for a baby or breastfeeding.",
        "pregnancy_bn": "রেটিনাল ভিটামিন এ-এর একটি রূপ। রেটিনয়েড গর্ভের শিশুর ওপর প্রভাব ফেলতে পারে (DermNet NZ), তাই গর্ভাবস্থায়, গর্ভধারণের "
                        "চেষ্টায় বা বুকের দুধ খাওয়ানোর সময় ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "Sorg O et al. (2006), Dermatol Ther: Retinoids in cosmeceuticals (PMID 17014484)",
             "url": "https://pubmed.ncbi.nlm.nih.gov/17014484/", "checked": "2026-12-12"},
            {"name": "Fluhr JW et al. (1999), Dermatology: Tolerance profile of retinol, retinaldehyde and retinoic acid (PMID 10473963)",
             "url": "https://pubmed.ncbi.nlm.nih.gov/10473963/", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Topical retinoids", "url": "https://dermnetnz.org/topics/topical-retinoids", "checked": "2026-12-12"},
        ],
    },
    "adapalene": {
        "may_do": "A retinoid medicine for acne: it may clear blackheads, whiteheads and spots. It works slowly; DermNet NZ says "
                  "retinoids for acne may take 12 weeks or longer to show improvement.",
        "may_do_bn": "ব্রণের একটি রেটিনয়েড ওষুধ: এটি ব্ল্যাকহেড, হোয়াইটহেড ও ব্রণ কমাতে পারে। এটি ধীরে কাজ করে; DermNet NZ-এর মতে ব্রণে "
                     "রেটিনয়েডের ফল দেখতে ১২ সপ্তাহ বা তার বেশি লাগতে পারে।",
        "to_know": "Common: dry skin, irritation, burning and redness; some people sunburn more easily. Among retinoids it is one of the "
                   "least irritating. If a doctor prescribed it, use it the way they advised.",
        "to_know_bn": "সাধারণ পার্শ্বপ্রতিক্রিয়া: শুষ্ক ত্বক, জ্বালা, জ্বলুনি ও লালচে ভাব; কারও সহজে রোদে পোড়া হয়। রেটিনয়েডের মধ্যে এটি তুলনায় "
                      "কম জ্বালা করে। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন।",
        "pregnancy": "The UK leaflet for adapalene 0.1% gel says it is not for use in pregnancy or when planning one. It says it can be "
                     "used while breastfeeding, kept off the chest. A doctor or pharmacist can advise.",
        "pregnancy_bn": "অ্যাডাপালিন (adapalene) ০.১% জেলের যুক্তরাজ্যের লিফলেট বলে, গর্ভাবস্থায় বা গর্ভধারণের পরিকল্পনায় এটি ব্যবহারের জন্য নয়। "
                        "বুকের দুধ খাওয়ানোর সময় বুকে না লাগিয়ে ব্যবহার করা যায়। ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "Differin 0.1% Gel patient leaflet (electronic Medicines Compendium, UK)",
             "url": "https://www.medicines.org.uk/emc/product/921/pil", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Topical retinoids", "url": "https://dermnetnz.org/topics/topical-retinoids", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Acne in pregnancy", "url": "https://dermnetnz.org/topics/acne-in-pregnancy", "checked": "2026-12-12"},
        ],
    },
    "ketoconazole": {
        "may_do": "An antifungal medicine for dandruff and seborrhoeic dermatitis. For dandruff, the NHS describes a shampoo every 3 to "
                  "4 days for 2 to 4 weeks, then every 1 to 2 weeks to help keep it from coming back.",
        "may_do_bn": "খুশকি ও সেবোরিক ডার্মাটাইটিসের একটি ছত্রাকরোধী ওষুধ। খুশকির জন্য NHS বলে, ২ থেকে ৪ সপ্তাহ প্রতি ৩-৪ দিনে একবার শ্যাম্পু, "
                     "তারপর ফিরে আসা ঠেকাতে প্রতি ১-২ সপ্তাহে একবার।",
        "to_know": "Some people get an itchy, sore, red or burning scalp, watering eyes, hair loss or a change in hair texture. Serious "
                   "reactions are rare. If a doctor prescribed it, use it the way they advised.",
        "to_know_bn": "কারও মাথার ত্বকে চুলকানি, ব্যথা, লালচে ভাব বা জ্বলুনি হয়, চোখ দিয়ে পানি পড়ে, চুল পড়ে বা চুলের ধরন বদলায়। গুরুতর "
                      "প্রতিক্রিয়া বিরল। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন।",
        "pregnancy": "The NHS says ketoconazole shampoo can usually be used in pregnancy and while breastfeeding, after checking with "
                     "a doctor or pharmacist.",
        "pregnancy_bn": "NHS-এর মতে ডাক্তার বা ফার্মাসিস্টের সাথে কথা বলে কিটোকোনাজোল (ketoconazole) শ্যাম্পু সাধারণত গর্ভাবস্থায় ও বুকের দুধ "
                        "খাওয়ানোর সময় ব্যবহার করা যায়।",
        "sources": [
            {"name": "NHS: Ketoconazole", "url": "https://www.nhs.uk/medicines/ketoconazole/", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: How to treat dandruff",
             "url": "https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat", "checked": "2026-12-12"},
        ],
    },
    "permethrin": {
        "may_do": "A medicine for scabies. The treatment is usually repeated after about a week. Itching can carry on for up to 4 weeks "
                  "after treatment; this alone does not mean the treatment failed.",
        "may_do_bn": "স্ক্যাবিস বা খোসপাঁচড়ার একটি ওষুধ। সাধারণত প্রায় এক সপ্তাহ পরে আবার লাগাতে হয়। চিকিৎসার পরে ৪ সপ্তাহ পর্যন্ত চুলকানি "
                     "থাকতে পারে; শুধু এর মানে এই নয় যে চিকিৎসা কাজ করেনি।",
        "to_know": "Soon after putting it on, some people feel mild burning, stinging or tingling that passes. Everyone in the home is "
                   "usually treated at the same time. If a doctor prescribed it, use it the way they advised.",
        "to_know_bn": "লাগানোর পরপর কারও হালকা জ্বলুনি, জ্বালা বা ঝিনঝিন লাগে, যা চলে যায়। সাধারণত বাড়ির সবার একসাথে চিকিৎসা হয়। ডাক্তার "
                      "দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন।",
        "pregnancy": "UK pregnancy guidance (UKTIS) calls permethrin the usual first choice for scabies in pregnancy, and DermNet NZ "
                     "says it is considered acceptable while breastfeeding too. A doctor or pharmacist can advise.",
        "pregnancy_bn": "যুক্তরাজ্যের গর্ভাবস্থার নির্দেশিকা (UKTIS) গর্ভাবস্থায় স্ক্যাবিসে পারমেথ্রিনকে (permethrin) সাধারণত প্রথম পছন্দ বলে, "
                        "আর DermNet NZ-এর মতে বুকের দুধ খাওয়ানোর সময়ও এটি গ্রহণযোগ্য। ডাক্তার বা ফার্মাসিস্ট পরামর্শ দিতে পারেন।",
        "sources": [
            {"name": "DermNet NZ: Scabies", "url": "https://dermnetnz.org/topics/scabies", "checked": "2026-12-12"},
            {"name": "Permethrin 5% w/w Cream, Summary of Product Characteristics (electronic Medicines Compendium, UK)",
             "url": "https://www.medicines.org.uk/emc/product/6540/smpc", "checked": "2026-12-12"},
            {"name": "UKTIS / medicinesinpregnancy.org: Treatment of scabies during pregnancy",
             "url": "https://medicinesinpregnancy.org/leaflets-a-z/scabies", "checked": "2026-12-12"},
        ],
    },
    "coal_tar": {
        "may_do": "A long-used treatment for scaly, itchy skin such as psoriasis and eczema, and an active in some dandruff shampoos. "
                  "It may ease scaling, itching and inflammation.",
        "may_do_bn": "সোরিয়াসিস ও একজিমার মতো খসখসে, চুলকানো ত্বকের পুরোনো চিকিৎসা, আর কিছু খুশকির শ্যাম্পুর উপাদান। এটি খসখসে ভাব, "
                     "চুলকানি ও প্রদাহ কমাতে পারে।",
        "to_know": "It smells and can stain skin and clothes. It can make skin and scalp more sun-sensitive, and tar shampoos can "
                   "discolour light, bleached or tinted hair. Some get stinging at first. If a doctor prescribed it, use it as they advised.",
        "to_know_bn": "এর গন্ধ আছে, ত্বক ও কাপড়ে দাগ ফেলতে পারে। ত্বক ও মাথার ত্বক রোদে বেশি সংবেদনশীল হতে পারে, আর টার শ্যাম্পু হালকা, "
                      "ব্লিচ বা রং করা চুলের রং বদলাতে পারে। শুরুতে জ্বালা হতে পারে। ডাক্তার দিয়ে থাকলে তাঁর বলা নিয়মে ব্যবহার করুন।",
        "pregnancy": "",
        "pregnancy_bn": "",
        "sources": [
            {"name": "DermNet NZ: Coal tar", "url": "https://dermnetnz.org/topics/coal-tar", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: How to treat dandruff",
             "url": "https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat", "checked": "2026-12-12"},
            {"name": "American Academy of Dermatology: Seborrheic dermatitis, self-care",
             "url": "https://www.aad.org/public/diseases/a-z/seborrheic-dermatitis-self-care", "checked": "2026-12-12"},
        ],
    },
}

# Rinse-off scalp text for an active whose leave-on text is in ACTIVES (same key). Shown when the product is a shampoo.
SHAMPOO_VARIANTS = {
    "salicylic_acid": {
        "may_do": "In a dandruff shampoo it may loosen and lift flakes from the scalp. The AAD lists it among the dandruff shampoo "
                  "actives; some of these shampoos work best left on the scalp for 5 to 10 minutes before rinsing.",
        "may_do_bn": "খুশকির শ্যাম্পুতে এটি মাথার ত্বকের খুশকি আলগা করে তুলে দিতে পারে। AAD খুশকির শ্যাম্পুর উপাদানের তালিকায় এটি রাখে; "
                     "এমন কিছু শ্যাম্পু ধোয়ার আগে ৫ থেকে ১০ মিনিট রাখলে ভালো কাজ করে।",
        "to_know": "It can sting or irritate the scalp, more so where the skin is broken. Dandruff shampoo actives can dry the hair; "
                   "for curly or coily hair, the AAD suggests putting it on the scalp only.",
        "to_know_bn": "এটি মাথার ত্বকে জ্বালা করতে পারে, বিশেষ করে কাটা বা ঘা থাকলে। খুশকির শ্যাম্পুর উপাদান চুল শুষ্ক করতে পারে; কোঁকড়া "
                      "চুলে AAD শুধু মাথার ত্বকে লাগানোর কথা বলে।",
        "pregnancy": "DermNet NZ says salicylic acid can be absorbed through the skin, so it suggests talking to a doctor about it "
                     "if you are pregnant or breastfeeding.",
        "pregnancy_bn": "DermNet NZ-এর মতে স্যালিসাইলিক অ্যাসিড ত্বক দিয়ে শরীরে যেতে পারে, তাই গর্ভাবস্থায় বা বুকের দুধ খাওয়ানোর সময় "
                        "এ নিয়ে ডাক্তারের সাথে কথা বলার পরামর্শ দেয়।",
        "sources": [
            {"name": "American Academy of Dermatology: How to treat dandruff",
             "url": "https://www.aad.org/public/diseases/hair-and-scalp-problems/dandruff-how-to-treat", "checked": "2026-12-12"},
            {"name": "DermNet NZ: Salicylic acid", "url": "https://dermnetnz.org/topics/salicylic-acid", "checked": "2026-12-12"},
        ],
    },
}
