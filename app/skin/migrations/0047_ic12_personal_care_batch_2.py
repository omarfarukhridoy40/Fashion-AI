"""
IC-12 (Sprint 11): personal-care data, batch 2. Matches the seed load_initial_data uses (skin/ingredient_data/categories.py).

Schema: ProductCategory.name_words, Product.medicated_claim, ChildSafetyRule.categories.
Data (frozen here; later seed edits never change this migration; reversible; skips an empty database):
- ten new ProductCategory rows (rows that already exist are left as they are);
- the talc under-3 rule (EU Regulation 1223/2009 Annex III entry 59), for baby powders only;
- the IPBC under-3 rule becomes leave-on only (a rinse-off baby wash or shampoo is the EU exception), where still unchanged.
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

EU_1223 = "https://eur-lex.europa.eu/eli/reg/2009/1223/oj"
# (key, name_en, name_bn, application, personal_verdict, under_3, research_groups, name_words)
CATEGORIES = (
    ("shampoo", "Shampoo", "শ্যাম্পু", "rinse_off", False, False, ["shampoo"], []),
    ("conditioner", "Conditioner", "কন্ডিশনার", "rinse_off", False, False, ["conditioner"], []),
    ("body_wash", "Body wash", "বডি ওয়াশ", "rinse_off", False, False, ["body wash"], []),
    ("hand_wash", "Hand wash", "হ্যান্ড ওয়াশ", "rinse_off", False, False, ["hand wash"], []),
    ("deodorant", "Deodorant", "ডিওডোরেন্ট", "leave_on", False, False, ["deodorant"], []),
    ("powder", "Powder", "পাউডার", "leave_on", False, False, ["talc/prickly heat powder"], []),
    ("baby_powder", "Baby powder", "শিশুর পাউডার", "leave_on", False, True, ["talc/prickly heat powder"], ["baby", "kids", "infant"]),
    ("baby_wash", "Baby wash and shampoo", "শিশুর ওয়াশ ও শ্যাম্পু", "rinse_off", False, True, ["baby wash/shampoo"], []),
    ("nappy_cream", "Nappy cream", "ন্যাপি ক্রিম", "leave_on", False, True, ["nappy cream"], []),
    ("shaving", "Shaving", "শেভিং", "either", False, False, ["shaving"], []),
)
TALC = dict(code="under3_talc", terms=["talc", "sterilized talc", "sterilised talc", "purified talc", "talcum"],
            reason="In the EU, talc powders for children under 3 carry the label 'Keep powder away from children's nose and mouth'.",
            reason_bn="ইউরোপে, তিন বছরের কম বয়সী শিশুদের ট্যালক পাউডারের গায়ে লেখা থাকে: 'পাউডার শিশুর নাক ও মুখ থেকে দূরে রাখুন'।",
            source_name="EU Regulation 1223/2009 (Annex III entry 59)", source_url=EU_1223, source_date=datetime.date(2013, 7, 11),
            annex_ref="Annex III 59", caution_leave_on=False, leave_on_only=True, categories=["baby_powder"])


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    ProductCategory, ChildSafetyRule = get_model("ProductCategory"), get_model("ChildSafetyRule")
    have = set(ProductCategory.objects.values_list("key", flat=True))
    ProductCategory.objects.bulk_create([
        ProductCategory(key=key, name_en=name_en, name_bn=name_bn, application=application, personal_verdict=personal,
                        under_3=under_3, whitening=False, research_groups=groups, name_words=words, rinse_off_words=[])
        for key, name_en, name_bn, application, personal, under_3, groups, words in CATEGORIES if key not in have])
    if not ChildSafetyRule.objects.filter(code=TALC["code"]).exists():
        ChildSafetyRule.objects.create(**TALC)
    ChildSafetyRule.objects.filter(code="under3_ipbc", leave_on_only=False).update(leave_on_only=True)
    clear_content_cache()


def backwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    ProductCategory, ChildSafetyRule = get_model("ProductCategory"), get_model("ChildSafetyRule")
    ChildSafetyRule.objects.filter(code="under3_ipbc", leave_on_only=True).update(leave_on_only=False)
    ChildSafetyRule.objects.filter(code=TALC["code"]).delete()
    used = set(get_model("Product").objects.values_list("category_id", flat=True))
    ProductCategory.objects.filter(key__in=[row[0] for row in CATEGORIES]).exclude(key__in=used).delete()
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0046_od1_not_suggested_generic_names'),
    ]

    operations = [
        migrations.AddField(
            model_name='productcategory',
            name='name_words',
            field=models.JSONField(blank=True, default=list, help_text='Words in a product\'s name that send it to this category when its research group also names another one, e.g. ["baby", "kids", "infant"] for baby powders. Whole words.'),  # noqa: E501
        ),
        migrations.AddField(
            model_name='product',
            name='medicated_claim',
            field=models.CharField(blank=True, default='', help_text='Sold as a medicated product, as the listing says (e.g. anti-dandruff).', max_length=120),
        ),
        migrations.AddField(
            model_name='childsafetyrule',
            name='categories',
            field=models.JSONField(blank=True, default=list, help_text='Category keys it applies to, e.g. ["baby_powder"]; empty: all children\'s products.'),
        ),
        migrations.RunPython(forwards, backwards),
    ]
