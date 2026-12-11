"""
IC-2: the safety lists' seed (docs/design/ingredient-checker.md §1.2, RS-20 §2-3). Each entry has its source and date.

- Banned (red): mercury compounds (Minamata Convention Annex A; EU Annex II) and EU Annex II substances that still turn
  up on labels sold in Bangladesh.
- Restricted / medicine-only (orange): one row per term of skin/rx_only.py (the S8-6 prescription list, the code
  floor) plus "oral tranexamic acid". The database can add terms; it never removes the floor (test_ic2).
- BSTI-named products: only names published in a BSTI notice (RS-20 §3.1). Never a name without a regulator source.
Annex entry numbers are PROVISIONAL until checked against CosIng (RS-20 open question).
"""

import datetime

from ..ingredients.parse import norm
from ..rx_only import ISOTRETINOIN_TERMS, PREGNANCY_UNSAFE_TERMS, RX_ONLY_TERMS, term_key

EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"
MINAMATA = "https://minamataconvention.org/en/topics/mercury-cosmetics"
D = datetime.date

_MERCURY = ("Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.",
            "পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।")
_MERCURY_SOURCE = ("Minamata Convention Annex A; EU Regulation 1223/2009 Annex II", MINAMATA, D(2020, 12, 31))

# (term, term_bn, reason, reason_bn, source_name, source_url, source_date, pregnancy_unsafe)
BANNED = (
    *[(t, bn, *_MERCURY, *_MERCURY_SOURCE, True) for t, bn in (
        ("mercury", "পারদ"), ("mercuric chloride", ""), ("mercurous chloride", ""), ("calomel", ""), ("ammoniated mercury", ""),
        ("hydrargyri", ""), ("mercuric iodide", ""), ("mercuric oxide", ""), ("hydrargyrum", ""), ("parod", ""))],
    ("butylphenyl methylpropional", "", "Lilial: banned in EU cosmetics since March 2022 (harmful to fertility).",
     "লিলিয়াল: ২০২২ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ।",
     "EU Regulation 2021/1902 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2021/1902/oj", D(2022, 3, 1), True),
    ("zinc pyrithione", "", "Banned in EU cosmetics since March 2022.", "২০২২ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ।",
     "EU Regulation 2021/1902 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2021/1902/oj", D(2022, 3, 1), True),
    ("hydroxyisohexyl 3-cyclohexene carboxaldehyde", "", "Lyral: a fragrance banned in EU cosmetics since August 2021.",
     "লাইরাল: ২০২১ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ সুগন্ধি।",
     "EU Regulation 2017/1410 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2017/1410/oj", D(2021, 8, 23), False),
    ("methyldibromo glutaronitrile", "", "A preservative banned in EU cosmetics (strong skin allergen).",
     "ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি প্রিজারভেটিভ (তীব্র অ্যালার্জি করে)।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), False),
    ("dibutyl phthalate", "", "A phthalate banned in EU cosmetics (harmful to fertility).",
     "ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি থ্যালেট।", "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    ("diethylhexyl phthalate", "", "A phthalate banned in EU cosmetics (harmful to fertility).",
     "ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি থ্যালেট।", "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    ("hexachlorophene", "", "An antibacterial banned in EU cosmetics.", "ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি জীবাণুনাশক।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
    # Healthcare review 4 (PROVISIONAL until checked against CosIng): moved to Annex II.
    ("4-methylbenzylidene camphor", "", "A UV filter banned in EU cosmetics since 2025 (hormone concerns).",
     "হরমোন-সংক্রান্ত উদ্বেগের কারণে ২০২৫ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি ইউভি ফিল্টার।",
     "EU Regulation 2024/996 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2024/996/oj", D(2025, 5, 1), True),
    # Addendum §3: in one real list 4-MBC is split by a comma ("4-Methylbenzylidene, Camphor").
    ("4-methylbenzylidene", "", "4-MBC: a UV filter banned in EU cosmetics since 2025 (hormone concerns).",
     "৪-এমবিসি: হরমোন-সংক্রান্ত উদ্বেগের কারণে ২০২৫ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি ইউভি ফিল্টার।",
     "EU Regulation 2024/996 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2024/996/oj", D(2025, 5, 1), True),
    # Addendum §3: five parabens banned by EU Regulation 358/2014 (Annex II entries 1374-1378).
    *[(name, "", "A paraben banned in EU cosmetics since 2014 (not enough safety data).",
       "যথেষ্ট নিরাপত্তা-তথ্য না থাকায় ২০১৪ সাল থেকে ইউরোপের প্রসাধনীতে নিষিদ্ধ একটি প্যারাবেন।",
       "EU Regulation 358/2014 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2014/358/oj", D(2014, 10, 30), False)
      for name in ("isopropylparaben", "isobutylparaben", "phenylparaben", "benzylparaben", "pentylparaben")],
    ("quaternium-15", "", "A formaldehyde-releasing preservative banned in EU cosmetics.",
     "ফরমালডিহাইড ছাড়ে এমন একটি প্রিজারভেটিভ, ইউরোপের প্রসাধনীতে নিষিদ্ধ।",
     "EU Regulation 2019/831 (Annex II)", "https://eur-lex.europa.eu/eli/reg/2019/831/oj", D(2019, 5, 22), False),
    ("lead acetate", "", "Lead compounds are banned in EU cosmetics.", "সীসার যৌগ ইউরোপের প্রসাধনীতে নিষিদ্ধ।",
     "EU Regulation 1223/2009 Annex II", EU_1223, D(2009, 11, 30), True),
)

# Addendum §3 (PROVISIONAL until the healthcare-reviewer confirms the Annex entries): not allowed in EU leave-on
# products (creams, serums, toners, sunscreens); allowed in rinse-off products such as face wash, within a limit.
# key: (reason, reason_bn, source_name, source_url, source_date)
LEAVE_ON_BANNED = {
    "methylisothiazolinone": (
        "The EU does not allow it in leave-on products because it often causes skin allergy.",
        "ত্বকে প্রায়ই অ্যালার্জি করে বলে ইউরোপ এটি ত্বকে রেখে দেওয়া পণ্যে অনুমোদন দেয় না।",
        "EU Regulation 2016/1198 (Annex V)", "https://eur-lex.europa.eu/eli/reg/2016/1198/oj", D(2017, 2, 12)),
    "methylchloroisothiazolinone": (
        "The EU allows the MCI/MI mix only in rinse-off products because it often causes skin allergy.",
        "ত্বকে প্রায়ই অ্যালার্জি করে বলে ইউরোপ এমসিআই/এমআই মিশ্রণ শুধু ধুয়ে ফেলার পণ্যে অনুমোদন দেয়।",
        "EU Regulation 1003/2014 (Annex V)", "https://eur-lex.europa.eu/eli/reg/2014/1003/oj", D(2015, 7, 16)),
}
LEAVE_ON_CATEGORIES = {"moisturiser", "sunscreen", "serum", "toner", "whitening_cream", "beauty_cream"}   # wash-off masks are rinse-off

_RX_REASON = ("A prescription medicine in Bangladesh: use it only on a doctor's advice.",
              "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: শুধু ডাক্তারের পরামর্শে ব্যবহার করুন।")
_RX_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
              "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md", D(2026, 12, 11))
# Medicine-only terms that are also on an EU list get that source instead (reason stays the medicine one).
_RX_EU = {"hydroquinone": ("EU Regulation 1223/2009 Annex III (not allowed in skin products); prescription in Bangladesh",
                           EU_1223, D(2009, 11, 30)),
          "tretinoin": ("EU Regulation 1223/2009 Annex II; prescription in Bangladesh", EU_1223, D(2009, 11, 30))}
_STEROID = ("A steroid medicine: on the skin without a doctor it can thin the skin and cause acne and marks.",
            "স্টেরয়েড ওষুধ: ডাক্তার ছাড়া ত্বকে ব্যবহারে ত্বক পাতলা হয়, ব্রণ ও দাগ হতে পারে।")
_STEROIDS = {"clobetasol", "clobetasone", "halobetasol", "betamethasone", "mometasone", "fluocinolone", "fluticasone",
             "triamcinolone", "hydrocortisone", "desonide", "desoximetasone", "dexamethasone", "prednisolone", "steroid",
             "betnovate", "dermovate", "diprosone", "elocon"}


def restricted_rows():
    """(term, reason, reason_bn, source_name, source_url, source_date, pregnancy_unsafe), one per rx_only spelling."""
    rows = []
    for term in dict.fromkeys(term_key(t) for t in RX_ONLY_TERMS):
        reason, reason_bn = _STEROID if term in _STEROIDS else _RX_REASON
        rows.append((term, reason, reason_bn, *_RX_EU.get(term, _RX_SOURCE), term in PREGNANCY_UNSAFE_TERMS | ISOTRETINOIN_TERMS))
    rows.append(("oral tranexamic acid", *_RX_REASON, *_RX_SOURCE, False))
    return rows


_BSTI_2022 = ("Named by BSTI on 13 July 2022 for mercury and hydroquinone above the legal limits.",
              "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় নিষিদ্ধ করেছে।",
              "https://www.tbsnews.net/bangladesh/bangladesh-bans-17-pakistani-face-creams-dangerous-levels-mercury-457510",
              D(2022, 7, 13))
_BSTI_2026 = ("Named by BSTI on 4 August 2026 for mercury above the BDS 1382 limit.",
              "বিএসটিআই ৪ আগস্ট ২০২৬ তারিখে বিডিএস ১৩৮২ সীমার বেশি পারদ পাওয়ায় সতর্ক করেছে।",
              "https://unb.com.bd/category/Bangladesh/bsti-finds-dangerously-high-mercury-levels-in-eight-skin-whitening-creams-warns-consumers/192341",
              D(2026, 8, 4))
# Names exactly as the notices were reported (RS-20 §3.1).
BSTI_PRODUCTS = (
    *[(name, _BSTI_2022) for name in (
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
    new = []
    for term, term_bn, reason, reason_bn, source_name, source_url, source_date, pregnancy in BANNED:
        if ("banned", norm(term)) not in have:
            new.append(SafetySubstance(level="banned", term=norm(term), term_bn=term_bn, reason=reason, reason_bn=reason_bn,
                                       source_name=source_name, source_url=source_url, source_date=source_date,
                                       pregnancy_unsafe=pregnancy, rx_only=False))
    for term, reason, reason_bn, source_name, source_url, source_date, pregnancy in restricted_rows():
        if ("restricted", term) not in have:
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
    products = [BannedProduct(name=name, norm=norm(f" {name}"), regulator="BSTI", reason=reason, reason_bn=reason_bn,
                              source_url=url, source_date=day)
                for name, (reason, reason_bn, url, day) in BSTI_PRODUCTS if (norm(f" {name}"), day) not in have_products]
    BannedProduct.objects.bulk_create(products)
    return len(new) + len(products)
