"""
IC-8 (owner decision D1): product categories as data (ProductCategory) and the children's (under 3) rules
(ChildSafetyRule). The categories are seeded on every database (Product.category points to them next, 0036-0038); the
children's rules are clinical content, so a fresh install gets them from load_initial_data, like the other safety seeds.
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

LEAVE_ON, RINSE_OFF, EITHER = "leave_on", "rinse_off", "either"
D = datetime.date
EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"

# Frozen on 12 Dec 2026: later edits to skin/ingredient_data/categories.py never change this migration.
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

CHILD_RULES = (
    ("under3_parabens", ["propylparaben", "butylparaben", "sodium propylparaben", "sodium butylparaben"],
     "in the EU, leave-on products for children under three that contain it must say 'Do not use on the nappy area', and "
     "nappy-area leave-on products may not contain it.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের জন্য ত্বকে রেখে দেওয়া যে পণ্যে এটি আছে, তার গায়ে 'ন্যাপির জায়গায় ব্যবহার করবেন না' "
     "লেখা থাকতে হয়, আর ন্যাপির জায়গায় রেখে দেওয়া পণ্যে এটি থাকতে পারে না।",
     "EU Regulation 1004/2014 (Annex V entry 12a)", "https://eur-lex.europa.eu/eli/reg/2014/1004/oj", D(2014, 9, 18), "Annex V 12a"),
    ("under3_salicylic_acid", ["salicylic acid", "sodium salicylate", "potassium salicylate", "calcium salicylate",
                               "magnesium salicylate", "tea-salicylate", "mea-salicylate"],
     "in the EU, it must not be used in products for children under three, except shampoos.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, শ্যাম্পু ছাড়া।",
     "EU Regulation 2019/1966 (Annex III entry 98; Annex V entry 3)", "https://eur-lex.europa.eu/eli/reg/2019/1966/oj",
     D(2019, 11, 27), "Annex III 98; Annex V 3"),
    ("under3_ipbc", ["iodopropynyl butylcarbamate"],
     "in the EU, it must not be used in products for children under three, except bath products, shower gels and shampoo.",
     "ইউরোপে, তিন বছরের কম বয়সী শিশুদের পণ্যে এটি ব্যবহার করা যায় না, গোসলের পণ্য, শাওয়ার জেল ও শ্যাম্পু ছাড়া।",
     "EU Regulation 1223/2009 (Annex V entry 56)", EU_1223, D(2009, 11, 30), "Annex V 56"),
)


def seed_categories(apps, schema_editor):
    ProductCategory = apps.get_model("skin", "ProductCategory")
    have = set(ProductCategory.objects.values_list("key", flat=True))
    ProductCategory.objects.bulk_create([
        ProductCategory(key=key, name_en=name_en, name_bn=name_bn, application=application, personal_verdict=personal,
                        under_3=under_3, whitening=whitening, research_groups=list(groups))
        for key, name_en, name_bn, application, personal, under_3, whitening, groups in CATEGORIES if key not in have])
    clear_content_cache()


def seed_child_rules(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets them from load_initial_data
    ChildSafetyRule = get_model("ChildSafetyRule")
    have = set(ChildSafetyRule.objects.values_list("code", flat=True))
    ChildSafetyRule.objects.bulk_create([
        ChildSafetyRule(code=code, terms=list(terms), reason=reason, reason_bn=reason_bn, source_name=source_name,
                        source_url=source_url, source_date=source_date, annex_ref=annex_ref)
        for code, terms, reason, reason_bn, source_name, source_url, source_date, annex_ref in CHILD_RULES if code not in have])
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0034_ic_review_reason_texts"),
    ]

    operations = [
        migrations.CreateModel(
            name="ProductCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.SlugField(help_text="Stored on each product, e.g. cleanser. Don't rename a key in use.", max_length=30, unique=True)),
                ("name_en", models.CharField(max_length=80)),
                ("name_bn", models.CharField(blank=True, default="", help_text="PROVISIONAL until the Bangla review.", max_length=120)),
                ("application", models.CharField(choices=[("leave_on", "Leave-on"), ("rinse_off", "Rinse-off"), ("either", "Either (leave-on or rinse-off)")],
                                                 default="either", help_text="Leave-on, rinse-off, or either. The leave-on rules (MI, MCI/MI) read it.",
                                                 max_length=10)),
                ("personal_verdict", models.BooleanField(default=False, help_text="Show the personal verdict: face skincare only.")),
                ("under_3", models.BooleanField(default=False, help_text="Children's products: checked against the EU rules for children under 3.")),
                ("whitening", models.BooleanField(default=False, help_text="A whitening or beauty cream (the no-list mercury warning).")),
                ("research_groups", models.JSONField(blank=True, default=list, help_text='Group names in a research CSV that mean this category, e.g. ["face wash", "cleanser"]. End a name with * to match every group that starts with it, e.g. "makeup base:*".')),
            ],
            options={"verbose_name_plural": "Product categories", "ordering": ["key"]},
        ),
        migrations.CreateModel(
            name="ChildSafetyRule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.SlugField(max_length=40, unique=True)),
                ("terms", models.JSONField(default=list, help_text='Ingredient names it applies to, e.g. ["propylparaben", "butylparaben"].')),
                ("reason", models.CharField(help_text='Shown after the names, e.g. "in the EU, it must not be used ..."', max_length=400)),
                ("reason_bn", models.CharField(blank=True, default="", max_length=600)),
                ("source_name", models.CharField(max_length=200)),
                ("source_url", models.URLField(max_length=300)),
                ("source_date", models.DateField()),
                ("annex_ref", models.CharField(blank=True, default="", help_text="PROVISIONAL until checked against CosIng.", max_length=60)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["code"]},
        ),
        migrations.RunPython(seed_categories, migrations.RunPython.noop),
        migrations.RunPython(seed_child_rules, migrations.RunPython.noop),
    ]
