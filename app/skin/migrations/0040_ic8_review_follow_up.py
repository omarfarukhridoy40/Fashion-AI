"""
IC-8 / IC-8c review follow-up (healthcare-reviewer and django-reviewer, 12 Dec 2026).

Schema: SafetySubstance.reason 500 / reason_bn 800 characters (the specific texts); ProductCategory.rinse_off_words (M7: "shampoo" in a baby product's name makes it rinse-off for the leave-on rules and
the children's rule exceptions); ChildSafetyRule.caution_leave_on and leave_on_only (M8: salicylic acid and IPBC in a
leave-on children's product are a caution; the paraben rule is about leave-on products only).

Content, matching skin/ingredient_data/safety.py and categories.py (load_initial_data seeds those):
- H2 mercury, H4 steroid creams, M10 hydroquinone (reasons); L12 the Bangla of the 2022 BSTI notice says "named";
- M5 dates and sources of the children's rules (checked on EUR-Lex), M6 the potassium parabens, M8 the IPBC text.
Each text changes only where the row still holds the old seed text, so an admin's or reviewer's edit is kept; a fresh install
gets the new texts from load_initial_data. The baby category's rinse-off words are set on any database (0035 seeds the
categories even on a fresh install, and load_initial_data only adds missing rows) where the row has none. Reversible.
Then the safety seed rows that are missing are created (load_safety, as 0028/0030/0032 did): on a database that ran those
migrations with the shorter columns, a seed text too long for them was skipped there. Wording PROVISIONAL for the dermatologist.
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data.safety import load_safety

D = datetime.date
# Frozen on 12 Dec 2026: later edits to the seed files never change this migration.
_MERCURY_OLD = ("Mercury can damage the kidneys and nerves.", "পারদ কিডনি ও স্নায়ুর ক্ষতি করতে পারে।")
_RX_OLD = ("A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised.",
           "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন।")
# (level, term ("" for every term holding the old text), old reason, old reason_bn, new reason, new reason_bn)
SAFETY = (
    ("banned", "", *_MERCURY_OLD,
     "Mercury is absorbed through the skin with regular use. It can damage the kidneys and nerves, cause rashes, skin "
     "discolouration and scarring, and harm an unborn baby.",
     "নিয়মিত ব্যবহারে পারদ ত্বক দিয়ে শরীরে ঢোকে। এটি কিডনি ও স্নায়ুর ক্ষতি করতে পারে, ফুসকুড়ি, ত্বকের রং বদলে যাওয়া ও "
     "দাগ সৃষ্টি করতে পারে, আর গর্ভের শিশুর ক্ষতি করতে পারে।"),
    ("restricted", "",
     "A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long "
     "time on the face, or to lighten skin, it can thin the skin and cause acne and marks.",
     "স্টেরয়েড ওষুধ: ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা "
     "করতে ব্যবহার করলে ত্বক পাতলা হতে পারে, ব্রণ ও দাগ হতে পারে।",
     "A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long "
     "time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause "
     "acne and marks. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly "
     "after long use can cause a flare.",
     "স্টেরয়েড ওষুধ: ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা "
     "করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। চুলকানিওয়ালা গোল "
     "ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে।"),
    ("restricted", "hydroquinone", *_RX_OLD,
     _RX_OLD[0] + " Used for months, at high strength or mixed into other creams, it can irritate the skin and, rarely, cause "
     "a blue-black darkening (ochronosis) that is hard to treat. Not suggested in pregnancy.",
     _RX_OLD[1] + " কয়েক মাস ধরে, বেশি মাত্রায় বা অন্য ক্রিমের সঙ্গে মিশিয়ে ব্যবহার করলে এটি ত্বকে জ্বালা করতে পারে, আর কখনো "
     "কখনো ত্বকে নীলচে-কালো দাগ (ওক্রোনোসিস) হতে পারে, যা সারানো কঠিন। গর্ভাবস্থায় এটি পরামর্শ দেওয়া হয় না।"),
)
# code: {field: (old, new)}
CHILD = {
    "under3_parabens": {
        "terms": (["propylparaben", "butylparaben", "sodium propylparaben", "sodium butylparaben"],
                  ["propylparaben", "butylparaben", "sodium propylparaben", "sodium butylparaben", "potassium propylparaben",
                   "potassium butylparaben"]),
        "source_date": (D(2014, 9, 18), D(2015, 4, 16)),
    },
    "under3_salicylic_acid": {
        "reason": ("in the EU it isn't allowed in products for children under three, except shampoos.",
                   "in the EU it isn't allowed in products for children under three (its salts, used as preservatives, are "
                   "allowed in shampoos)."),
        "reason_bn": ("ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, শ্যাম্পু ছাড়া।",
                      "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয় (প্রিজারভেটিভ হিসেবে এর লবণগুলো শ্যাম্পুতে অনুমোদিত)।"),
        "source_name": ("EU Regulation 2019/1966 (Annex III entry 98; Annex V entry 3)",
                        "EU Regulation 1223/2009, Annex V entry 3 and Annex III entry 98 (as amended by 2019/1966)"),
        "source_date": (D(2019, 11, 27), D(2020, 5, 1)),
    },
    "under3_ipbc": {
        "reason": ("in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo.",
                   "in the EU it isn't allowed in products for children under three, except bath products, shower gels and "
                   "shampoo, and not in body lotions or body creams."),
        "reason_bn": ("ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া।",
                      "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া; আর বডি "
                      "লোশন বা বডি ক্রিমেও এটি অনুমোদিত নয়।"),
        "source_date": (D(2009, 11, 30), D(2013, 7, 11)),
    },
}
# (code, caution_leave_on, leave_on_only): new fields, so every row with the code gets them.
CHILD_LEVELS = (("under3_parabens", False, True), ("under3_salicylic_acid", True, False), ("under3_ipbc", True, False))
BSTI_DAY = D(2022, 7, 13)
BSTI_BN = ("বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় নিষিদ্ধ করেছে।",
           "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় এর নাম প্রকাশ করেছে।")
BABY_RINSE_OFF_WORDS = ["shampoo", "wash", "bath", "soap", "শ্যাম্পু", "ওয়াশ", "সাবান"]


def _apply(apps, forward):
    def get_model(name):
        return apps.get_model("skin", name)

    ProductCategory = get_model("ProductCategory")
    words = (BABY_RINSE_OFF_WORDS, []) if forward else ([], BABY_RINSE_OFF_WORDS)
    ProductCategory.objects.filter(key="baby", rinse_off_words=words[1]).update(rinse_off_words=words[0])
    if content_is_seeded(get_model):
        SafetySubstance, ChildSafetyRule, BannedProduct = get_model("SafetySubstance"), get_model("ChildSafetyRule"), get_model("BannedProduct")
        for level, term, old, old_bn, new, new_bn in SAFETY:
            old, old_bn, new, new_bn = (old, old_bn, new, new_bn) if forward else (new, new_bn, old, old_bn)
            rows = SafetySubstance.objects.filter(level=level, **({"term": term} if term else {}))
            rows.filter(reason=old).update(reason=new)
            rows.filter(reason=new, reason_bn=old_bn).update(reason_bn=new_bn)
        for code, fields in CHILD.items():
            for field, (old, new) in fields.items():
                old, new = (old, new) if forward else (new, old)
                ChildSafetyRule.objects.filter(code=code, **{field: old}).update(**{field: new})
        if forward:
            for code, caution, leave_on_only in CHILD_LEVELS:
                ChildSafetyRule.objects.filter(code=code).update(caution_leave_on=caution, leave_on_only=leave_on_only)
        old, new = BSTI_BN if forward else BSTI_BN[::-1]
        BannedProduct.objects.filter(source_date=BSTI_DAY, reason_bn=old).update(reason_bn=new)
        if forward:
            # Rows whose seed text was too long for the old columns when 0028/0030/0032 ran (load_safety skips them there).
            load_safety(SafetySubstance, BannedProduct, get_model("Ingredient"))
    clear_content_cache()


def forwards(apps, schema_editor):
    _apply(apps, True)


def backwards(apps, schema_editor):
    _apply(apps, False)      # the new columns go when the AddField operations are reversed


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0039_ic8c_awareness_texts'),
    ]

    operations = [
        migrations.AddField(
            model_name='childsafetyrule',
            name='caution_leave_on',
            field=models.BooleanField(default=False, help_text='In a leave-on children\'s product the note is a "Caution" (otherwise "Good to know").'),
        ),
        migrations.AddField(
            model_name='childsafetyrule',
            name='leave_on_only',
            field=models.BooleanField(default=False, help_text='The rule is about leave-on products only (not shown for a rinse-off one, such as a baby shampoo).'),
        ),
        migrations.AddField(
            model_name='productcategory',
            name='rinse_off_words',
            field=models.JSONField(blank=True, default=list, help_text='Words in a product\'s name that make it rinse-off whatever the application says, e.g. ["shampoo", "wash"] for baby products. The leave-on rules and the children\'s rule exceptions read it.'),
        ),
        migrations.AlterField(
            model_name='safetysubstance',
            name='reason',
            field=models.CharField(max_length=500),
        ),
        migrations.AlterField(
            model_name='safetysubstance',
            name='reason_bn',
            field=models.CharField(blank=True, default='', max_length=800),
        ),
        migrations.RunPython(forwards, backwards),
    ]
