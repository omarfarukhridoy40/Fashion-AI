"""
IC-8 (owner decision D1, 12 Dec 2026): product categories as data, and the children's (under 3) rules.

A research file's group name ("face wash", "night cream", "makeup base: primer") maps to one ProductCategory row through
the row's `research_groups`, so a new group in a future file is a new row (or one more name on a row), not a code change.
A name ending in "*" matches every group that starts with it ("makeup base:*").

- application: leave_on / rinse_off / either (the MI and MCI/MI rules, addendum §3, read it);
- personal_verdict: true only for face skincare (the skin quiz is about the face);
- under_3: children's products, checked against the EU rules for children under 3 (CHILD_RULES);
- whitening: a whitening or beauty cream (the no-list mercury warning, healthcare review 1);
- rinse_off_words (review follow-up M7): words in a product's name that make it rinse-off whatever the category says, e.g.
  a baby shampoo in the leave-on "baby" category. The leave-on rules and the children's rule exceptions read it.

The Bangla names and the children's rules' wording are PROVISIONAL (docs/review/bangla-review.md; healthcare-reviewer).
"""

import datetime

from ..ingredients.parse import norm

LEAVE_ON, RINSE_OFF, EITHER = "leave_on", "rinse_off", "either"
APPLICATIONS = [(LEAVE_ON, "Leave-on"), (RINSE_OFF, "Rinse-off"), (EITHER, "Either (leave-on or rinse-off)")]

# (key, name_en, name_bn, application, personal_verdict, under_3, whitening, research_groups); rinse-off words below.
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
    # IC-12 (batch 2, 12 Dec 2026; docs/design/ingredient-checker.md "Batch 2"). Safety check only, no personal verdict.
    # The batch's "soap" group maps to the existing soap row (IC-8). Bangla names PROVISIONAL.
    ("shampoo", "Shampoo", "শ্যাম্পু", RINSE_OFF, False, False, False, ["shampoo"]),
    ("conditioner", "Conditioner", "কন্ডিশনার", RINSE_OFF, False, False, False, ["conditioner"]),
    ("body_wash", "Body wash", "বডি ওয়াশ", RINSE_OFF, False, False, False, ["body wash"]),
    ("hand_wash", "Hand wash", "হ্যান্ড ওয়াশ", RINSE_OFF, False, False, False, ["hand wash"]),
    ("deodorant", "Deodorant", "ডিওডোরেন্ট", LEAVE_ON, False, False, False, ["deodorant"]),
    ("powder", "Powder", "পাউডার", LEAVE_ON, False, False, False, ["talc/prickly heat powder"]),
    ("baby_powder", "Baby powder", "শিশুর পাউডার", LEAVE_ON, False, True, False, ["talc/prickly heat powder"]),
    ("baby_wash", "Baby wash and shampoo", "শিশুর ওয়াশ ও শ্যাম্পু", RINSE_OFF, False, True, False, ["baby wash/shampoo"]),
    ("nappy_cream", "Nappy cream", "ন্যাপি ক্রিম", LEAVE_ON, False, True, False, ["nappy cream"]),
    ("shaving", "Shaving", "শেভিং", EITHER, False, False, False, ["shaving"]),     # foam rinses off, aftershave stays on
)
# key: words in the product name that mean rinse-off (matched at the start of a word in the normalised name).
RINSE_OFF_WORDS = {"baby": ["shampoo", "wash", "bath", "soap", "শ্যাম্পু", "ওয়াশ", "সাবান"]}
# IC-12: the only name-based mapping. In a group two categories share, a name with one of these whole words goes here.
NAME_WORDS = {"baby_powder": ["baby", "kids", "infant"]}

D = datetime.date
EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"
# Children's (under 3) rules, keyed on ProductCategory.under_3 (and a paste the user marks "for a baby"). Each finding
# reads "<names>: <reason>" (IC-8c, N-15: what the rule is, no commands). Wording PROVISIONAL for the healthcare-reviewer.
# Triclosan is not seeded (spec §4: the reviewer confirms the allowed product types first).
# Review follow-up M5/M6/M8, checked on EUR-Lex on 12 Dec 2026:
# - parabens: Reg 1004/2014 Art 2 (placed on the market from 16 April 2015); entry 12a lists the sodium and potassium salts;
# - salicylic acid: Reg 2019/1966 Art 3 (its Article 1 applies from 1 May 2020): Annex III 98 and Annex V 3 now say "not to be
#   used in products for children under 3" for the acid; its salts keep the shampoo exception. Reference stays PROVISIONAL;
# - IPBC: Reg 1223/2009 Annex V 56 (the regulation applies from 11 July 2013, Art 40): not under 3 except bath products,
#   shower gels and shampoo; not in body lotion or body cream. IC-12: leave_on_only, so it is not shown on a rinse-off
#   baby wash or shampoo, which is the exception (migration 0047; healthcare-reviewer).
# - talc (IC-12): Reg 1223/2009 Annex III 59: powdery products for children under 3 carry "Keep powder away from children's
#   nose and mouth". A note, for baby powders only (CHILD_RULE_CATEGORIES). Wording per N-15 (no "must").
# caution_leave_on: in a leave-on children's product the finding is a caution (level "restricted", label "Caution"), else
# a note. leave_on_only: the rule is about leave-on products only (skipped for a rinse-off one).
# (code, terms, reason, reason_bn, source_name, source_url, source_date, annex_ref, caution_leave_on, leave_on_only)
CHILD_RULES = (
    ("under3_parabens", ["propylparaben", "butylparaben", "sodium propylparaben", "sodium butylparaben", "potassium propylparaben",
                         "potassium butylparaben"],
     "in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on "
     "products for children under three that contain it have to say on the label that they are not for the nappy area.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি অনুমোদিত নয়, আর এটি আছে এমন শিশুদের অন্য "
     "রেখে দেওয়া পণ্যের গায়ে লেখা থাকতে হয় যে সেগুলো ন্যাপির জায়গার জন্য নয়।",
     "EU Regulation 1004/2014 (Annex V entry 12a)", "https://eur-lex.europa.eu/eli/reg/2014/1004/oj", D(2015, 4, 16), "Annex V 12a",
     False, True),
    ("under3_salicylic_acid", ["salicylic acid", "sodium salicylate", "potassium salicylate", "calcium salicylate",
                               "magnesium salicylate", "tea-salicylate", "mea-salicylate"],
     "in the EU it isn't allowed in products for children under three (its salts, used as preservatives, are allowed in "
     "shampoos).",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয় (প্রিজারভেটিভ হিসেবে এর লবণগুলো শ্যাম্পুতে অনুমোদিত)।",
     "EU Regulation 1223/2009, Annex V entry 3 and Annex III entry 98 (as amended by 2019/1966)",
     "https://eur-lex.europa.eu/eli/reg/2019/1966/oj", D(2020, 5, 1), "Annex III 98; Annex V 3", True, False),
    ("under3_ipbc", ["iodopropynyl butylcarbamate"],
     "in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo, and "
     "not in body lotions or body creams.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া; আর বডি লোশন বা "
     "বডি ক্রিমেও এটি অনুমোদিত নয়।",
     "EU Regulation 1223/2009 (Annex V entry 56)", EU_1223, D(2013, 7, 11), "Annex V 56", True, True),
    ("under3_talc", ["talc", "sterilized talc", "sterilised talc", "purified talc", "talcum"],     # names as printed (Meril: "Sterilized Talc")
     "In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের ট্যালক পাউডারের গায়ে লেখা থাকে: 'পাউডার শিশুর নাক ও মুখ থেকে দূরে রাখুন'।",
     "EU Regulation 1223/2009 (Annex III entry 59)", EU_1223, D(2013, 7, 11), "Annex III 59", False, True),
)
# IC-12: a rule listed here applies only to products of these categories (ChildSafetyRule.categories).
CHILD_RULE_CATEGORIES = {"under3_talc": ["baby_powder"]}


def load_categories(ProductCategory, categories=CATEGORIES):
    """Create the category rows that are missing (an admin's edits are kept). Returns rows created."""
    have = set(ProductCategory.objects.values_list("key", flat=True))
    new = [ProductCategory(key=key, name_en=name_en, name_bn=name_bn, application=application, personal_verdict=personal,
                           under_3=under_3, whitening=whitening, research_groups=list(groups),
                           rinse_off_words=list(RINSE_OFF_WORDS.get(key, ())), name_words=list(NAME_WORDS.get(key, ())))
           for key, name_en, name_bn, application, personal, under_3, whitening, groups in categories if key not in have]
    ProductCategory.objects.bulk_create(new)
    return len(new)


def load_child_rules(ChildSafetyRule, rules=CHILD_RULES):
    """Create the children's rules that are missing (an admin's edits are kept). Returns rows created."""
    have = set(ChildSafetyRule.objects.values_list("code", flat=True))
    new = [ChildSafetyRule(code=code, terms=[norm(t) for t in terms], reason=reason, reason_bn=reason_bn, source_name=source_name,
                           source_url=source_url, source_date=source_date, annex_ref=annex_ref, caution_leave_on=caution,
                           leave_on_only=leave_on_only, categories=list(CHILD_RULE_CATEGORIES.get(code, ())))
           for code, terms, reason, reason_bn, source_name, source_url, source_date, annex_ref, caution, leave_on_only in rules
           if code not in have]
    ChildSafetyRule.objects.bulk_create(new)
    return len(new)
