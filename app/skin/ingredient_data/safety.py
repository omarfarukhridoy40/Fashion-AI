"""
IC-2: the safety lists' seed (docs/design/ingredient-checker.md §1.2, RS-20 §2-3). Each entry has its source and date.

- Banned (shown as "Caution", amber since IC-8c): mercury compounds (Minamata Convention Annex A; EU Annex II) and EU Annex II substances that still turn
  up on labels sold in Bangladesh.
- Restricted / medicine-only ("Caution" / "Caution: medicine"): one row per term of skin/rx_only.py (the S8-6 prescription list, the code
  floor) plus "oral tranexamic acid". The database can add terms; it never removes the floor (test_ic2).
- BSTI-named products: only names published in a BSTI notice (RS-20 §3.1). Never a name without a regulator source.
Annex entry numbers are PROVISIONAL until checked against CosIng (RS-20 open question).
"""

import datetime

from ..ingredients.parse import norm
from ..rx_only import ISOTRETINOIN_TERMS, PREGNANCY_UNSAFE_TERMS, RX_BRAND_TERMS, RX_ONLY_TERMS, STEROID_TERMS, term_key

EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"
MINAMATA = "https://minamataconvention.org/en/topics/mercury-cosmetics"
D = datetime.date

# IC-8c (owner decision N-15): the finding already says where and since it is not allowed; the reason says what it does.
# Review follow-up H2 (healthcare-reviewer, N-16 "calm but specific"): how it gets in and what it can do. Further reading:
# WHO, "Mercury in skin lightening products" (2019), https://www.who.int/publications/i/item/WHO-CED-PHE-EPE-19.13 (the row
# keeps its regulatory source; the WHO note is listed in docs/review/dermatologist-package.md). Wording PROVISIONAL.
_MERCURY = ("Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin "
            "discolouration and scarring, and harm an unborn baby.",
            "নিয়মিত ব্যবহারে পারদ ত্বক দিয়ে শরীরে ঢোকে। এটি কিডনি ও স্নায়ুর ক্ষতি করতে পারে, ফুসকুড়ি, ত্বকের রং বদলে যাওয়া ও "
            "দাগ সৃষ্টি করতে পারে, আর গর্ভের শিশুর ক্ষতি করতে পারে।")
_MERCURY_SOURCE = ("Minamata Convention Annex A; EU Regulation 1223/2009 Annex II", MINAMATA, D(2020, 12, 31))

_MERCURY_TERMS = (("mercury", "পারদ"), ("mercuric chloride", ""), ("mercurous chloride", ""), ("calomel", ""),
                  ("ammoniated mercury", ""), ("hydrargyri", ""), ("mercuric iodide", ""), ("mercuric oxide", ""),
                  ("hydrargyrum", ""), ("parod", ""))
# OD-1 (owner decision N-18b, 12 Dec 2026): a finding on these reads "Not suggested" (safety label and personal label), not
# "Caution" / "Use with care". Calm, no command, nothing blocked. SafetySubstance.not_suggested is admin-editable: the
# dermatologist may flag more substances as data (docs/review/dermatologist-package.md).
NOT_SUGGESTED_TERMS = frozenset(term for term, _ in _MERCURY_TERMS)
# (term, term_bn, reason, reason_bn, source_name, source_url, source_date, pregnancy_unsafe)
BANNED = (
    *[(t, bn, *_MERCURY, *_MERCURY_SOURCE, True) for t, bn in _MERCURY_TERMS],
    ("butylphenyl methylpropional", "", "Lilial, a fragrance: it can harm fertility.",
     "লিলিয়াল, একটি সুগন্ধি: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।",
     "EU Regulation 2021/1902 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2021/1902/oj", D(2022, 3, 1), True),
    # Sprint 11 healthcare review: SCCS/1614/19 finds fertility unlikely to be of concern; the EU class (Repr. 1B, H360D) is
    # about the unborn child.
    ("zinc pyrithione", "", "An anti-dandruff ingredient: the EU classes it as a substance that may harm an unborn baby, based on animal studies.",
     "খুশকি-রোধী একটি উপাদান: প্রাণীর ওপর গবেষণার ভিত্তিতে ইউরোপ একে গর্ভের শিশুর ক্ষতি করতে পারে এমন উপাদান হিসেবে ধরে।",
     "EU Regulation 2021/1902 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2021/1902/oj", D(2022, 3, 1), True),
    ("hydroxyisohexyl 3-cyclohexene carboxaldehyde", "", "Lyral, a fragrance: a common cause of skin allergy.",
     "লাইরাল, একটি সুগন্ধি: ত্বকের অ্যালার্জির একটি সাধারণ কারণ।",
     "EU Regulation 2017/1410 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2017/1410/oj", D(2021, 8, 23), False),
    ("methyldibromo glutaronitrile", "", "A preservative: a strong cause of skin allergy.",
     "একটি প্রিজারভেটিভ: ত্বকে তীব্র অ্যালার্জি করে।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), False),
    ("dibutyl phthalate", "", "A phthalate: it can harm fertility.",
     "একটি থ্যালেট: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।", "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    ("diethylhexyl phthalate", "", "A phthalate: it can harm fertility.",
     "একটি থ্যালেট: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।", "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    ("hexachlorophene", "", "An antibacterial that can harm the nerves.", "একটি জীবাণুনাশক, যা স্নায়ুর ক্ষতি করতে পারে।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    # Healthcare review 4 (PROVISIONAL until checked against CosIng): moved to Annex II.
    ("4-methylbenzylidene camphor", "", "A UV filter that may disturb hormones.",
     "একটি ইউভি ফিল্টার, যা হরমোনে প্রভাব ফেলতে পারে।",
     "EU Regulation 2024/996 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2024/996/oj", D(2025, 5, 1), True),
    # Addendum §3: in one real list 4-MBC is split by a comma ("4-Methylbenzylidene, Camphor").
    ("4-methylbenzylidene", "", "4-MBC, a UV filter that may disturb hormones.",
     "৪-এমবিসি, একটি ইউভি ফিল্টার, যা হরমোনে প্রভাব ফেলতে পারে।",
     "EU Regulation 2024/996 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2024/996/oj", D(2025, 5, 1), True),
    # Addendum §3: five parabens banned by EU Regulation 358/2014 (Annex II entries 1374-1378).
    *[(name, "", "A paraben without enough safety data.",
       "একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।",
       "EU Regulation 358/2014 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2014/358/oj", D(2014, 10, 30), False)
      for name in ("isopropylparaben", "isobutylparaben", "phenylparaben", "benzylparaben", "pentylparaben")],
    ("quaternium-15", "", "A preservative that releases formaldehyde.",
     "ফরমালডিহাইড ছাড়ে এমন একটি প্রিজারভেটিভ।",
     "EU Regulation 2019/831 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2019/831/oj", D(2019, 5, 22), False),
    ("lead acetate", "", "Lead compounds harm the nerves and kidneys.", "সীসার যৌগ স্নায়ু ও কিডনির ক্ষতি করে।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
)

# Addendum §3: not allowed in EU leave-on products (creams, serums, toners, sunscreens); allowed in rinse-off products
# such as face wash, within a limit. Annex V entries 57 (MI) and 39 (MCI/MI), rinse-off only, and the dates (Reg 2016/1198
# Art 2: 12 Feb 2017; Reg 1003/2014 Art 2: 16 Jul 2015) checked on EUR-Lex on 12 Dec 2026 (review follow-up). Wording PROVISIONAL.
# key: (reason, reason_bn, source_name, source_url, source_date)
LEAVE_ON_BANNED = {
    "methylisothiazolinone": (
        "The EU does not allow it in leave-on products because it often causes skin allergy.",
        "ত্বকে প্রায়ই অ্যালার্জি করে বলে ইউরোপ এটি ত্বকে রেখে দেওয়া পণ্যে অনুমোদন দেয় না।",
        "EU Regulation 2016/1198 (Annex V entry 57)", "https://eur-lex.europa.eu/eli/reg/2016/1198/oj", D(2017, 2, 12)),
    "methylchloroisothiazolinone": (
        "The EU allows the MCI/MI mix only in rinse-off products because it often causes skin allergy.",
        "ত্বকে প্রায়ই অ্যালার্জি করে বলে ইউরোপ এমসিআই/এমআই মিশ্রণ শুধু ধুয়ে ফেলার পণ্যে অনুমোদন দেয়।",
        "EU Regulation 1003/2014 (Annex V entry 39)", "https://eur-lex.europa.eu/eli/reg/2014/1003/oj", D(2015, 7, 16)),
}
# IC-8: which categories are leave-on or rinse-off is data now (ProductCategory.application, skin/ingredient_data/categories.py).

# IC-8c rule 4 (owner decision N-15): respect the doctor.
_RX_REASON = ("A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised.",
              "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন।")
_RX_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
              "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md", D(2026, 12, 11))
# Medicine-only terms that are also on an EU list get that source instead (reason stays the medicine one).
_RX_EU = {"hydroquinone": ("EU Regulation 1223/2009 Annex III (not allowed in skin products); prescription in Bangladesh",
                           EU_1223, D(2009, 11, 30)),
          "tretinoin": ("EU Regulation 1223/2009 Annex II; prescription in Bangladesh", EU_1223, D(2009, 11, 30))}
# M10 (healthcare-reviewer): hydroquinone gets what long or strong use can do, after the medicine sentence.
_HYDROQUINONE = (_RX_REASON[0] + " Used for months, at high strength or mixed into other creams, it can irritate the skin and, "
                 "rarely, cause a blue-black darkening (ochronosis) that is hard to treat. Not suggested in pregnancy.",
                 _RX_REASON[1] + " কয়েক মাস ধরে, বেশি মাত্রায় বা অন্য ক্রিমের সঙ্গে মিশিয়ে ব্যবহার করলে এটি ত্বকে জ্বালা করতে পারে, "
                 "আর কখনো কখনো ত্বকে নীলচে-কালো দাগ (ওক্রোনোসিস) হতে পারে, যা সারানো কঠিন। গর্ভাবস্থায় এটি পরামর্শ দেওয়া হয় না।")
# IC-8c: the owner's wording from the Sprint 10 addendum (IC-9 table). H4 (healthcare-reviewer): the specific effects of long
# use, the ring-shaped rash and stopping suddenly (N-16: calm but specific). IC-9 (N-16, both sides): what it does fast comes
# first. IC-9 healthcare review follow-up (12 Dec 2026, migration 0045): H4 long use on the face and near the eyes, L8 how to
# stop. The medicine entries' page says the same in parts (skin/ingredients/medicine.py). Wording PROVISIONAL.
_STEROID = ("A steroid medicine: it calms itch and redness, usually within days. If a doctor prescribed it, use it the way, and "
            "for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with "
            "stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and "
            "lighter or darker patches. Near the eyes, long use can raise eye pressure. On an itchy ring-shaped rash it can hide "
            "a fungal infection and let it spread. Stopping suddenly after long use can cause a flare; a doctor can advise how "
            "to stop slowly.",
            "স্টেরয়েড ওষুধ: এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন "
            "বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার "
            "মতো রক্তনালিসহ), আর ব্রণ, গালে বা মুখের চারপাশে লাল দানাদার ফুসকুড়ি, এবং ত্বকে হালকা বা গাঢ় ছোপ হতে পারে। চোখের কাছে "
            "অনেক দিন ব্যবহারে চোখের চাপ বাড়তে পারে। চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। "
            "অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে; কীভাবে ধীরে ধীরে বন্ধ করবেন, ডাক্তার তা বলে দিতে পারেন।")
# IC-9 (owner rule d): generic names only. The brand names (Betnovate, Dermovate, Diprosone, Elocon) are no longer restricted
# terms the paste scanner matches (migration 0042 removes their rows); brands are matched only as whole medicine-entry names.
_STEROIDS = STEROID_TERMS


def restricted_rows():
    """(term, reason, reason_bn, source_name, source_url, source_date, pregnancy_unsafe), one per rx_only spelling (no brands)."""
    rows = []
    for term in dict.fromkeys(term_key(t) for t in RX_ONLY_TERMS if term_key(t) not in RX_BRAND_TERMS):
        reason, reason_bn = _STEROID if term in _STEROIDS else _HYDROQUINONE if term == "hydroquinone" else _RX_REASON
        rows.append((term, reason, reason_bn, *_RX_EU.get(term, _RX_SOURCE), term in PREGNANCY_UNSAFE_TERMS | ISOTRETINOIN_TERMS))
    rows.append(("oral tranexamic acid", *_RX_REASON, *_RX_SOURCE, False))
    return rows


# L12 (healthcare-reviewer): the Bangla says "named" like the English (it said "banned").
# OD-3 follow-up (13 Dec 2026): each row names only what its own notice found in it. The 13 July 2022 notice, as TBS News
# reported it, gives a mercury figure for all 17 products and a hydroquinone figure (over the 5 ppm limit) for two only.
_BSTI_2022_SOURCE = ("https://www.tbsnews.net/bangladesh/bangladesh-bans-17-pakistani-face-creams-dangerous-levels-mercury-457510",
                     D(2022, 7, 13))
_BSTI_2022 = ("Named by BSTI on 13 July 2022 for mercury above the legal limit.",
              "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে আইনি সীমার বেশি পারদ পাওয়ায় এর নাম প্রকাশ করেছে।", *_BSTI_2022_SOURCE)
_BSTI_2022_HYDROQUINONE = ("Named by BSTI on 13 July 2022 for mercury and hydroquinone above the legal limits.",
                           "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় এর নাম প্রকাশ করেছে।",
                           *_BSTI_2022_SOURCE)
# The two 2022 products the notice also names for hydroquinone (30.25 ppm and 8.20 ppm as reported).
BSTI_2022_HYDROQUINONE = ("Aneeza Gold Whitening Cream", "Gold Whitening Cream")
_BSTI_2026 = ("Named by BSTI on 4 August 2026 for mercury above the BDS 1382 limit.",
              "বিএসটিআই ৪ আগস্ট ২০২৬ তারিখে বিডিএস ১৩৮২ সীমার বেশি পারদ পাওয়ায় সতর্ক করেছে।",
              "https://unb.com.bd/category/Bangladesh/bsti-finds-dangerously-high-mercury-levels-in-eight-skin-whitening-creams-warns-consumers/192341",
              D(2026, 8, 4))
# OD-3 (owner decision N-19b): the substance each notice names, from the notice's own text (checked 12 Dec 2026). 13 July
# 2022: all 17 products for mercury (two also for hydroquinone). 4 August 2026: all 8 creams for mercury.
BSTI_SUBSTANCE = {_BSTI_2022[3]: "mercury", _BSTI_2026[3]: "mercury"}
# Names exactly as the notices were reported (RS-20 §3.1).
BSTI_PRODUCTS = (
    *[(name, _BSTI_2022_HYDROQUINONE if name in BSTI_2022_HYDROQUINONE else _BSTI_2022) for name in (
        "Goree Whitening Cream", "Chandni Whitening Cream", "New Face Whitening Cream", "Due Cream", "Golden Pearl Cream",
        "Faiza Cream", "Noor Herbal Beauty Cream", "Noor Herbal Gold Cream", "White Pearl Plus Whitening Cream",
        "Pax Whitening Cream", "Fresh and White Whitening Cream", "Face Lift Whitening Cream", "Face Fresh Whitening Cream",
        "Chinese Dr Rashel Night Cream", "4K Plus Whitening Cream", "Aneeza Gold Whitening Cream", "Gold Whitening Cream")],
    *[(name, _BSTI_2026) for name in (
        "Chandni Whitening Cream", "New Face Beauty Cream", "Navia Beauty Cream", "Navia Whitening Cream",
        "Noor Whitening Cream", "Dew Beauty Cream", "Goree Beauty Cream", "Natural Pearl Screen Cream")],
)


def load_safety(SafetySubstance, BannedProduct, Ingredient=None):
    """Create the seed rows that are missing (an admin's edits and additions are kept). Returns rows created."""
    keys = {}
    if Ingredient is not None:
        for key, inci in Ingredient.objects.values_list("key", "inci_name"):
            keys[norm(inci or key.replace("_", " "))] = key
    have = set(SafetySubstance.objects.values_list("level", "term"))
    # IC-8 review follow-up: the older data migrations (0028, 0030, 0032) call this with historical models whose reason
    # columns were shorter (300 / 500). A seed text that doesn't fit yet is skipped there; migration 0040 widens the
    # columns and calls this again, so the row is created then, with the current text.
    max_reason = SafetySubstance._meta.get_field("reason").max_length
    max_reason_bn = SafetySubstance._meta.get_field("reason_bn").max_length

    def fits(reason, reason_bn):
        return len(reason) <= max_reason and len(reason_bn) <= max_reason_bn

    # OD-1: older migrations call this with historical models that have no not_suggested column yet (0046 adds it).
    flag = {f.name for f in SafetySubstance._meta.get_fields()} >= {"not_suggested"}

    new = []
    for term, term_bn, reason, reason_bn, source_name, source_url, source_date, pregnancy in BANNED:
        if ("banned", norm(term)) not in have and fits(reason, reason_bn):
            new.append(SafetySubstance(level="banned", term=norm(term), term_bn=term_bn, reason=reason, reason_bn=reason_bn,
                                       source_name=source_name, source_url=source_url, source_date=source_date,
                                       pregnancy_unsafe=pregnancy, rx_only=False,
                                       **({"not_suggested": norm(term) in NOT_SUGGESTED_TERMS} if flag else {})))
    for term, reason, reason_bn, source_name, source_url, source_date, pregnancy in restricted_rows():
        if ("restricted", term) not in have and fits(reason, reason_bn):
            new.append(SafetySubstance(level="restricted", term=term, reason=reason, reason_bn=reason_bn, rx_only=True,
                                       source_name=source_name, source_url=source_url, source_date=source_date,
                                       pregnancy_unsafe=pregnancy))
    ids = {}
    if Ingredient is not None:
        ids = dict(Ingredient.objects.filter(key__in=[keys[r.term] for r in new if r.term in keys]).values_list("key", "pk"))
    for row in new:
        if row.term in keys and keys[row.term] in ids:
            row.ingredient_id = ids[keys[row.term]]
    SafetySubstance.objects.bulk_create(new)
    have_products = set(BannedProduct.objects.values_list("norm", "source_date"))
    # OD-3: older migrations call this with historical models that have no substance column yet (0052 adds it). Only a new
    # row gets its substance here, so an admin's change to an existing row is kept.
    linked = {}
    if "substance" in {f.name for f in BannedProduct._meta.get_fields()}:
        linked = dict(SafetySubstance.objects.filter(level="banned", term__in=set(BSTI_SUBSTANCE.values())).values_list("term", "pk"))
    products = [BannedProduct(name=name, norm=norm(f" {name}"), regulator="BSTI", reason=reason, reason_bn=reason_bn,
                              source_url=url, source_date=day,
                              **({"substance_id": linked.get(BSTI_SUBSTANCE.get(day))} if linked else {}))
                for name, (reason, reason_bn, url, day) in BSTI_PRODUCTS if (norm(f" {name}"), day) not in have_products]
    BannedProduct.objects.bulk_create(products)
    return len(new) + len(products)
