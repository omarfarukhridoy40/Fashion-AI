"""
F1 (My Shelf, Sprint 12): the clash rules seeded into skin.models.ClashRule. Every rule is PROVISIONAL until the dermatologist
signs it (docs/review/dermatologist-package.md). Wording follows N-15: no commands; say what can happen and what people often do.

Sources (each opened on 13 Dec 2026 unless noted):
- Martin et al. 1998, Br J Dermatol 139 Suppl 52 (Europe PMC record of PubMed 9990414): benzoyl peroxide with light degrades
  tretinoin by more than half; adapalene stays stable.
- AAD, "Should I apply my skin care products in a certain order?": "Using too many products may irritate the skin", especially
  more than one anti-aging product. No date shown on the page.
- GoodRx, "Can you use salicylic acid with retinol?": the source the ingredient checker's own retinoid x acid clash cites
  (docs/design/ingredient-checker.md section 3.5). NOT re-opened on 13 Dec 2026: the site refuses automated reading, so this
  rule is flagged for the healthcare reviewer and the dermatologist (healthcare review M6: a person must open it and record the
  sentence and date, or the source is replaced).

Healthcare review (13 Dec 2026), migration 0055: the retinoid + acid rule checks both routines, like the checker (M1), and no
longer says "many dermatologists suggest" (M6); the AAD rules say only what the AAD says (M5); Bangla "স্থির" became
"স্থিতিশীল" (stable, not motionless). The code "retinoid_acid_evening" is kept (rows are found by it).
"""

import datetime

GOODRX_RETINOL_ACID = "https://www.goodrx.com/health-topic/dermatology/can-you-use-salicylic-acid-with-retinol"
MARTIN_1998 = "https://europepmc.org/article/MED/9990414"
AAD_ORDER = "https://www.aad.org/public/everyday-care/skin-care-basics/care/apply-skin-care-certain-order"
AAD_ORDER_NAME = 'American Academy of Dermatology, "Should I apply my skin care products in a certain order?"'

# (code, group_a, group_b, min_products, when, level, title, title_bn, text, text_bn, source_name, source_url, source_date)
CLASH_RULES = (
    ("retinoid_acid_evening", "retinoid", "exfoliating_acid", 2, "same_routine", "care",
     "A retinoid and an exfoliating acid in the same routine",
     "একই রুটিনে একটি রেটিনয়েড ও একটি এক্সফোলিয়েটিং অ্যাসিড",
     "Used at the same time of day, the two can irritate the skin. People often use them at different times of day or on "
     "different days.",
     "দিনের একই সময়ে ব্যবহার করলে দুটি মিলে ত্বকে জ্বালা হতে পারে। অনেকে এগুলো দিনের আলাদা সময়ে বা আলাদা দিনে ব্যবহার করেন।",
     'GoodRx, "Can you use salicylic acid with retinol?"', GOODRX_RETINOL_ACID, None),
    ("bp_retinoid_routine", "benzoyl_peroxide", "retinoid", 2, "same_routine", "care",
     "Benzoyl peroxide and a retinoid in the same routine",
     "একই রুটিনে বেনজয়েল পারক্সাইড ও একটি রেটিনয়েড",
     "Together with light, benzoyl peroxide can break down tretinoin; adapalene stays stable. When the retinoid is tretinoin, "
     "people often use one in the morning and the other at night.",
     "আলোর সংস্পর্শে বেনজয়েল পারক্সাইড ট্রেটিনয়িন ভেঙে দিতে পারে; অ্যাডাপালিন স্থিতিশীল থাকে। রেটিনয়েডটি ট্রেটিনয়িন হলে অনেকে "
     "একটি সকালে আর অন্যটি রাতে ব্যবহার করেন।",
     "Martin et al. 1998, British Journal of Dermatology 139 Suppl 52", MARTIN_1998, datetime.date(1998, 10, 1)),
    ("acids_routine", "exfoliating_acid", "", 2, "same_routine", "care",
     "More than one exfoliating-acid product in one routine",
     "এক রুটিনে একাধিক এক্সফোলিয়েটিং অ্যাসিডের পণ্য",
     "Using too many products may irritate the skin. If your skin stings or reddens, you could use fewer exfoliating acids at a "
     "time.",
     "অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে। ত্বক জ্বালা করলে বা লাল হলে একবারে কম এক্সফোলিয়েটিং অ্যাসিড ব্যবহার করতে "
     "পারেন।",
     AAD_ORDER_NAME, AAD_ORDER, None),
    ("strong_actives_routine", "strong_active", "", 3, "same_routine", "care",
     "More than two products with strong actives in one routine",
     "এক রুটিনে কড়া উপাদানের দুটির বেশি পণ্য",
     "Using too many products may irritate the skin, especially more than one anti-ageing product. If your skin stings or "
     "reddens, you could use fewer at a time.",
     "অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, বিশেষ করে একাধিক বয়সের ছাপ কমানোর পণ্য একসাথে ব্যবহার করলে। ত্বক "
     "জ্বালা করলে বা লাল হলে একবারে কম পণ্য ব্যবহার করতে পারেন।",
     AAD_ORDER_NAME, AAD_ORDER, None),
)

FIELDS = ("code", "group_a", "group_b", "min_products", "when", "level", "title", "title_bn", "text", "text_bn", "source_name",
          "source_url", "source_date")


def load_clash_rules(ClashRule, rules=CLASH_RULES):
    """Create the clash rules that are missing (an admin's edits are kept). Returns rows created."""
    have = set(ClashRule.objects.values_list("code", flat=True))
    new = [ClashRule(**dict(zip(FIELDS, rule))) for rule in rules if rule[0] not in have]
    ClashRule.objects.bulk_create(new)
    return len(new)
