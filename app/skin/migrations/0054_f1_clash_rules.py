"""
F1 (Sprint 12, My Shelf): the ClashRule table and its four PROVISIONAL rules. Matches the seed load_initial_data uses
(skin/ingredient_data/clash_rules.py); the rows are frozen here (later seed edits never change this migration). Missing rows
only (an admin's edit is kept); reversible; skips an empty database.
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

FIELDS = ('code', 'group_a', 'group_b', 'min_products', 'when', 'level', 'title', 'title_bn', 'text', 'text_bn', 'source_name', 'source_url', 'source_date')
RULES = (('retinoid_acid_evening',
  'retinoid',
  'exfoliating_acid',
  2,
  'same_evening',
  'care',
  'A retinoid and an exfoliating acid on the same evening',
  'একই সন্ধ্যায় একটি রেটিনয়েড ও একটি এক্সফোলিয়েটিং অ্যাসিড',
  'Used on the same evening, the two can irritate the skin. Many dermatologists suggest using them on different evenings.',
  'একই সন্ধ্যায় ব্যবহার করলে দুটি মিলে ত্বকে জ্বালা হতে পারে। অনেক চর্মরোগ বিশেষজ্ঞ এগুলো আলাদা সন্ধ্যায় ব্যবহারের পরামর্শ দেন।',
  'GoodRx, "Can you use salicylic acid with retinol?"',
  'https://www.goodrx.com/health-topic/dermatology/can-you-use-salicylic-acid-with-retinol',
  None),
 ('bp_retinoid_routine',
  'benzoyl_peroxide',
  'retinoid',
  2,
  'same_routine',
  'care',
  'Benzoyl peroxide and a retinoid in the same routine',
  'একই রুটিনে বেনজয়েল পারক্সাইড ও একটি রেটিনয়েড',
  'Together with light, benzoyl peroxide can break down tretinoin; adapalene stays stable. When the retinoid is tretinoin, people often '
  'use one in the morning and the other at night.',
  'আলোর সংস্পর্শে বেনজয়েল পারক্সাইড ট্রেটিনয়িন ভেঙে দিতে পারে; অ্যাডাপালিন স্থির থাকে। রেটিনয়েডটি ট্রেটিনয়িন হলে অনেকে একটি সকালে আর '
  'অন্যটি রাতে ব্যবহার করেন।',
  'Martin et al. 1998, British Journal of Dermatology 139 Suppl 52',
  'https://europepmc.org/article/MED/9990414',
  datetime.date(1998, 10, 1)),
 ('acids_routine',
  'exfoliating_acid',
  '',
  2,
  'same_routine',
  'care',
  'More than one exfoliating-acid product in one routine',
  'এক রুটিনে একাধিক এক্সফোলিয়েটিং অ্যাসিডের পণ্য',
  'Using too many products may irritate the skin, and exfoliating acids are among the stronger ones. One exfoliating-acid product in a '
  'routine is often enough.',
  'অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, আর এক্সফোলিয়েটিং অ্যাসিড তুলনামূলক কড়া পণ্যের মধ্যে পড়ে। এক রুটিনে একটি '
  'এক্সফোলিয়েটিং অ্যাসিডের পণ্যই প্রায়ই যথেষ্ট।',
  'American Academy of Dermatology, "Should I apply my skin care products in a certain order?"',
  'https://www.aad.org/public/everyday-care/skin-care-basics/care/apply-skin-care-certain-order',
  None),
 ('strong_actives_routine',
  'strong_active',
  '',
  3,
  'same_routine',
  'care',
  'More than two products with strong actives in one routine',
  'এক রুটিনে কড়া উপাদানের দুটির বেশি পণ্য',
  'Using too many products may irritate the skin, especially more than one strong or anti-ageing product. If your skin stings or reddens, '
  'you could use fewer at a time.',
  'অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, বিশেষ করে একাধিক কড়া বা বয়সের ছাপ কমানোর পণ্য একসাথে ব্যবহার করলে। ত্বক জ্বালা করলে বা '
  'লাল হলে একবারে কম পণ্য ব্যবহার করতে পারেন।',
  'American Academy of Dermatology, "Should I apply my skin care products in a certain order?"',
  'https://www.aad.org/public/everyday-care/skin-care-basics/care/apply-skin-care-certain-order',
  None))


def forwards(apps, schema_editor):
    if not content_is_seeded(lambda name: apps.get_model("skin", name)):
        return
    ClashRule = apps.get_model("skin", "ClashRule")
    have = set(ClashRule.objects.values_list("code", flat=True))
    ClashRule.objects.bulk_create([ClashRule(**dict(zip(FIELDS, rule))) for rule in RULES if rule[0] not in have])
    clear_content_cache()


def backwards(apps, schema_editor):
    apps.get_model("skin", "ClashRule").objects.filter(code__in=[rule[0] for rule in RULES]).delete()
    clear_content_cache()



class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0053_od3_bsti_2022_reasons'),
    ]

    operations = [
        migrations.CreateModel(
            name='ClashRule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.SlugField(max_length=40, unique=True)),
                ('group_a', models.CharField(choices=[('retinoid', 'Retinoid'), ('exfoliating_acid', 'Exfoliating acid (AHA/BHA)'), ('benzoyl_peroxide', 'Benzoyl peroxide'), ('strong_active', 'Strong active')], max_length=30)),
                ('group_b', models.CharField(blank=True, choices=[('retinoid', 'Retinoid'), ('exfoliating_acid', 'Exfoliating acid (AHA/BHA)'), ('benzoyl_peroxide', 'Benzoyl peroxide'), ('strong_active', 'Strong active')], default='', help_text='Blank: a count rule (at least `min products` products with group A).', max_length=30)),
                ('min_products', models.PositiveSmallIntegerField(default=2, help_text='Count rules only: 2 means more than one product.')),
                ('when', models.CharField(choices=[('same_evening', 'Same evening'), ('same_routine', 'Same routine (morning or night)'), ('any', 'Anywhere on the shelf')], max_length=20)),
                ('level', models.CharField(choices=[('care', 'Use with care'), ('info', 'Good to know')], default='care', max_length=10)),
                ('title', models.CharField(help_text='Short, e.g. "A retinoid and an exfoliating acid on the same evening".', max_length=120)),
                ('title_bn', models.CharField(blank=True, default='', max_length=200)),
                ('text', models.CharField(help_text='No commands (N-15): say what can happen and what people often do.', max_length=400)),
                ('text_bn', models.CharField(blank=True, default='', max_length=600)),
                ('source_name', models.CharField(max_length=200)),
                ('source_url', models.URLField(max_length=300)),
                ('source_date', models.DateField(blank=True, help_text="The page's date, when it shows one.", null=True)),
                ('provisional', models.BooleanField(default=True, help_text='True until the dermatologist signs the rule.')),
                ('is_active', models.BooleanField(default=True)),
            ],
            options={
                'ordering': ['code'],
            },
        ),
        migrations.RunPython(forwards, backwards),
    ]
