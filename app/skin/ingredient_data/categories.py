"""
IC-8 (owner decision D1, 12 Dec 2026): product categories as data, and the children's (under 3) rules.

A research file's group name ("face wash", "night cream", "makeup base: primer") maps to one ProductCategory row through
the row's `research_groups`, so a new group in a future file is a new row (or one more name on a row), not a code change.
A name ending in "*" matches every group that starts with it ("makeup base:*").

- application: leave_on / rinse_off / either (the MI and MCI/MI rules, addendum §3, read it);
- personal_verdict: true only for face skincare (the skin quiz is about the face);
- under_3: children's products, checked against the EU rules for children under 3 (CHILD_RULES);
- whitening: a whitening or beauty cream (the no-list mercury warning, healthcare review 1).

The Bangla names and the children's rules' wording are PROVISIONAL (docs/review/bangla-review.md; healthcare-reviewer).
"""

import datetime

from ..ingredients.parse import norm

LEAVE_ON, RINSE_OFF, EITHER = "leave_on", "rinse_off", "either"
APPLICATIONS = [(LEAVE_ON, "Leave-on"), (RINSE_OFF, "Rinse-off"), (EITHER, "Either (leave-on or rinse-off)")]

# (key, name_en, name_bn, application, personal_verdict, under_3, whitening, research_groups)
CATEGORIES = (
    ("cleanser", "Cleanser", "ক্লেনজার", RINSE_OFF, True, False, False, ["cleanser", "face wash"]),
    ("toner", "Toner", "টোনার", LEAVE_ON, True, False, False, ["toner"]),
    ("serum", "Serum", "সিরাম", LEAVE_ON, True, False, False, ["serum"]),
    ("moisturiser", "Moisturiser", "ময়েশ্চারাইজার", LEAVE_ON, True, False, False,
     ["moisturiser", "moisturizer", "body lotion", "night cream"]),
    ("sunscreen", "Sunscreen", "সানস্ক্রিন", LEAVE_ON, True, False, False, ["sunscreen"]),
    ("whitening_cream", "Whitening cream", "ফর্সাকারী ক্রিম", LEAVE_ON, True, False, True,
     ["fairness/whitening/beauty cream", "whitening cream", "fairness cream"]),
    # Kept for the rows and tests that name it (Sprint 9); the research files now say fairness/whitening/beauty cream.
    ("beauty_cream", "Beauty cream", "বিউটি ক্রিম", LEAVE_ON, True, False, True, ["beauty cream"]),
    ("soap", "Soap", "সাবান", RINSE_OFF, True, False, False, ["soap"]),
    ("mask", "Mask", "মাস্ক", EITHER, True, False, False, ["mask", "face mask"]),     # wash-off or sheet: either
    ("other", "Other", "অন্যান্য", EITHER, True, False, False, ["other"]),
    ("lip_care", "Lip care", "ঠোঁটের যত্ন", LEAVE_ON, False, False, False, ["lip care"]),
    ("baby", "Baby skincare", "শিশুর ত্বকের যত্ন", LEAVE_ON, False, True, False, ["baby skincare"]),
    ("hair", "Hair care", "চুলের যত্ন", LEAVE_ON, False, False, False, ["hair oil", "hair serum"]),
    ("makeup", "Makeup", "মেকআপ", LEAVE_ON, False, False, False, ["makeup base:*"]),
)

D = datetime.date
EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"
# Children's (under 3) rules, keyed on ProductCategory.under_3 (and a paste the user marks "for a baby"). Each finding
# reads "<names>: <reason>" (IC-8c, N-15: what the rule is, no commands). Wording PROVISIONAL for the healthcare-reviewer;
# Annex references PROVISIONAL until checked against CosIng. Triclosan is not seeded (spec §4: the reviewer confirms the allowed product types first).
# (code, terms, reason, reason_bn, source_name, source_url, source_date, annex_ref)
CHILD_RULES = (
    ("under3_parabens", ["propylparaben", "butylparaben", "sodium propylparaben", "sodium butylparaben"],
     "in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on "
     "products for children under three that contain it have to say on the label that they are not for the nappy area.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি অনুমোদিত নয়, আর এটি আছে এমন শিশুদের অন্য "
     "রেখে দেওয়া পণ্যের গায়ে লেখা থাকতে হয় যে সেগুলো ন্যাপির জায়গার জন্য নয়।",
     "EU Regulation 1004/2014 (Annex V entry 12a)", "https://eur-lex.europa.eu/eli/reg/2014/1004/oj", D(2014, 9, 18), "Annex V 12a"),
    ("under3_salicylic_acid", ["salicylic acid", "sodium salicylate", "potassium salicylate", "calcium salicylate",
                               "magnesium salicylate", "tea-salicylate", "mea-salicylate"],
     "in the EU it isn't allowed in products for children under three, except shampoos.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, শ্যাম্পু ছাড়া।",
     "EU Regulation 2019/1966 (Annex III entry 98; Annex V entry 3)", "https://eur-lex.europa.eu/eli/reg/2019/1966/oj",
     D(2019, 11, 27), "Annex III 98; Annex V 3"),
    ("under3_ipbc", ["iodopropynyl butylcarbamate"],
     "in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া।",
     "EU Regulation 1223/2009 (Annex V entry 56)", EU_1223, D(2009, 11, 30), "Annex V 56"),
)


def load_categories(ProductCategory, categories=CATEGORIES):
    """Create the category rows that are missing (an admin's edits are kept). Returns rows created."""
    have = set(ProductCategory.objects.values_list("key", flat=True))
    new = [ProductCategory(key=key, name_en=name_en, name_bn=name_bn, application=application, personal_verdict=personal,
                           under_3=under_3, whitening=whitening, research_groups=list(groups))
           for key, name_en, name_bn, application, personal, under_3, whitening, groups in categories if key not in have]
    ProductCategory.objects.bulk_create(new)
    return len(new)


def load_child_rules(ChildSafetyRule, rules=CHILD_RULES):
    """Create the children's rules that are missing (an admin's edits are kept). Returns rows created."""
    have = set(ChildSafetyRule.objects.values_list("code", flat=True))
    new = [ChildSafetyRule(code=code, terms=[norm(t) for t in terms], reason=reason, reason_bn=reason_bn, source_name=source_name,
                           source_url=source_url, source_date=source_date, annex_ref=annex_ref)
           for code, terms, reason, reason_bn, source_name, source_url, source_date, annex_ref in rules if code not in have]
    ChildSafetyRule.objects.bulk_create(new)
    return len(new)
