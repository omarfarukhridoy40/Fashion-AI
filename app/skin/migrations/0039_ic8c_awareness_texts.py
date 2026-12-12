"""
IC-8c (owner decisions N-15 "awareness, not alarm" and N-16, 12 Dec 2026): the checker's clinical texts stored in the
database say what was found and what it means, with no commands. Mercury's reason says what it does (the finding already
says where and since it is not allowed); a prescription medicine respects the doctor; the children's rules say what the EU
rule is instead of "must not". Matching skin/ingredient_data/safety.py and categories.py (load_initial_data seeds those).

Each text changes only where the row still holds the old seed text, so an admin's or reviewer's edit is kept. Reversible.
The flag label and help text are Django state only (no SQL). Wording PROVISIONAL for the healthcare-reviewer.
"""

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

# Frozen on 12 Dec 2026: later edits to the seed files never change this migration.
# (level, old reason, old reason_bn, new reason, new reason_bn)
SAFETY = (
    ("banned",
     "Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.",
     "পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।",
     "Mercury can damage the kidneys and nerves.",
     "পারদ কিডনি ও স্নায়ুর ক্ষতি করতে পারে।"),
    ("restricted",
     "A prescription medicine in Bangladesh: use it only on a doctor's advice.",
     "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: শুধু ডাক্তারের পরামর্শে ব্যবহার করুন।",
     "A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised.",
     "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন।"),
    ("restricted",
     "A steroid medicine: on the skin without a doctor it can thin the skin and cause acne and marks.",
     "স্টেরয়েড ওষুধ: ডাক্তার ছাড়া ত্বকে ব্যবহারে ত্বক পাতলা হয়, ব্রণ ও দাগ হতে পারে।",
     "A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long "
     "time on the face, or to lighten skin, it can thin the skin and cause acne and marks.",
     "স্টেরয়েড ওষুধ: ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা "
     "করতে ব্যবহার করলে ত্বক পাতলা হতে পারে, ব্রণ ও দাগ হতে পারে।"),
)

# (code, old reason, old reason_bn, new reason, new reason_bn)
CHILD = (
    ("under3_parabens",
     "in the EU, leave-on products for children under three that contain it must say 'Do not use on the nappy area', and "
     "nappy-area leave-on products may not contain it.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের জন্য ত্বকে রেখে দেওয়া যে পণ্যে এটি আছে, তার গায়ে 'ন্যাপির জায়গায় ব্যবহার করবেন না' "
     "লেখা থাকতে হয়, আর ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি থাকতে পারে না।",
     "in the EU it isn't allowed in leave-on products for the nappy area of children under three, and other leave-on "
     "products for children under three that contain it have to say on the label that they are not for the nappy area.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি অনুমোদিত নয়, আর এটি আছে এমন শিশুদের অন্য "
     "রেখে দেওয়া পণ্যের গায়ে লেখা থাকতে হয় যে সেগুলো ন্যাপির জায়গার জন্য নয়।"),
    ("under3_salicylic_acid",
     "in the EU, it must not be used in products for children under three, except shampoos.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, শ্যাম্পু ছাড়া।",
     "in the EU it isn't allowed in products for children under three, except shampoos.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, শ্যাম্পু ছাড়া।"),
    ("under3_ipbc",
     "in the EU, it must not be used in products for children under three, except bath products, shower gels and shampoo.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া।",
     "in the EU it isn't allowed in products for children under three, except bath products, shower gels and shampoo.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি অনুমোদিত নয়, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া।"),
)


def _apply(apps, forward):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets the new texts from load_initial_data
    SafetySubstance, ChildSafetyRule = get_model("SafetySubstance"), get_model("ChildSafetyRule")
    for level, old, old_bn, new, new_bn in SAFETY:
        old, old_bn, new, new_bn = (old, old_bn, new, new_bn) if forward else (new, new_bn, old, old_bn)
        SafetySubstance.objects.filter(level=level, reason=old).update(reason=new)
        SafetySubstance.objects.filter(level=level, reason=new, reason_bn=old_bn).update(reason_bn=new_bn)
    for code, old, old_bn, new, new_bn in CHILD:
        old, old_bn, new, new_bn = (old, old_bn, new, new_bn) if forward else (new, new_bn, old, old_bn)
        ChildSafetyRule.objects.filter(code=code, reason=old).update(reason=new)
        ChildSafetyRule.objects.filter(code=code, reason=new, reason_bn=old_bn).update(reason_bn=new_bn)
    clear_content_cache()


def forwards(apps, schema_editor):
    _apply(apps, True)


def backwards(apps, schema_editor):
    _apply(apps, False)


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0038_ic8_product_category_swap"),
    ]

    operations = [
        migrations.AlterField(
            model_name="childsafetyrule",
            name="reason",
            field=models.CharField(help_text='Shown after the names, e.g. "in the EU it isn\'t allowed in ..."', max_length=400),
        ),
        migrations.AlterField(
            model_name="ingredientflag",
            name="flag",
            field=models.CharField(choices=[
                ("pregnancy_avoid", "Not suggested in pregnancy or breastfeeding"), ("pregnancy_ask_doctor", "Ask a doctor in pregnancy"),
                ("reactive_irritant", "Often bothers reactive skin"), ("eu_fragrance_allergen", "EU-labelled fragrance allergen"),
                ("fragrance", "Fragrance (undisclosed parfum)"), ("essential_oil", "Essential oil"), ("exfoliant", "Exfoliant"),
                ("strong_active", "Strong active"), ("drying_alcohol", "Drying alcohol"), ("uv_filter", "UV filter"),
                ("eu_strength_limit", "EU strength limit (Annex III)")], max_length=30),
        ),
        migrations.RunPython(forwards, backwards),
    ]
