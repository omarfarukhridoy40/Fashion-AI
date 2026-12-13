"""
F1 healthcare review (Sprint 12, 13 Dec 2026). Matches the seed load_initial_data uses (skin/ingredient_data/clash_rules.py).

- retinoid_acid_evening: checked in the morning and at night ("same_routine"), as the ingredient checker's own clash is (M1);
  "Many dermatologists suggest" taken out: its source (GoodRx) could not be re-opened (M6).
- bp_retinoid_routine: Bangla "স্থির" (still, motionless) became "স্থিতিশীল" (stable).
- acids_routine and strong_actives_routine: only what the cited AAD page says (M5).

Each field changes only while it still holds the 0054 seed value, so an admin's edit is kept. Frozen here: later edits to the
seed never change this migration. Reversible. Skips an empty database.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

# (code, {field: (old, new)})
CHANGES = (('retinoid_acid_evening',
  {'text': ('Used on the same evening, the two can irritate the skin. Many dermatologists suggest using them on different '
            'evenings.',
            'Used at the same time of day, the two can irritate the skin. People often use them at different times of day or on '
            'different days.'),
   'text_bn': ('একই সন্ধ্যায় ব্যবহার করলে দুটি মিলে ত্বকে জ্বালা হতে পারে। অনেক চর্মরোগ বিশেষজ্ঞ এগুলো আলাদা সন্ধ্যায় '
               'ব্যবহারের পরামর্শ দেন।',
               'দিনের একই সময়ে ব্যবহার করলে দুটি মিলে ত্বকে জ্বালা হতে পারে। অনেকে এগুলো দিনের আলাদা সময়ে বা আলাদা দিনে '
               'ব্যবহার করেন।'),
   'title': ('A retinoid and an exfoliating acid on the same evening', 'A retinoid and an exfoliating acid in the same routine'),
   'title_bn': ('একই সন্ধ্যায় একটি রেটিনয়েড ও একটি এক্সফোলিয়েটিং অ্যাসিড',
                'একই রুটিনে একটি রেটিনয়েড ও একটি এক্সফোলিয়েটিং অ্যাসিড'),
   'when': ('same_evening', 'same_routine')}),
 ('bp_retinoid_routine',
  {'text_bn': ('আলোর সংস্পর্শে বেনজয়েল পারক্সাইড ট্রেটিনয়িন ভেঙে দিতে পারে; অ্যাডাপালিন স্থির থাকে। রেটিনয়েডটি ট্রেটিনয়িন '
               'হলে অনেকে একটি সকালে আর অন্যটি রাতে ব্যবহার করেন।',
               'আলোর সংস্পর্শে বেনজয়েল পারক্সাইড ট্রেটিনয়িন ভেঙে দিতে পারে; অ্যাডাপালিন স্থিতিশীল থাকে। রেটিনয়েডটি '
               'ট্রেটিনয়িন হলে অনেকে একটি সকালে আর অন্যটি রাতে ব্যবহার করেন।')}),
 ('acids_routine',
  {'text': ('Using too many products may irritate the skin, and exfoliating acids are among the stronger ones. One '
            'exfoliating-acid product in a routine is often enough.',
            'Using too many products may irritate the skin. If your skin stings or reddens, you could use fewer exfoliating '
            'acids at a time.'),
   'text_bn': ('অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, আর এক্সফোলিয়েটিং অ্যাসিড তুলনামূলক কড়া পণ্যের মধ্যে পড়ে। এক '
               'রুটিনে একটি এক্সফোলিয়েটিং অ্যাসিডের পণ্যই প্রায়ই যথেষ্ট।',
               'অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে। ত্বক জ্বালা করলে বা লাল হলে একবারে কম এক্সফোলিয়েটিং অ্যাসিড '
               'ব্যবহার করতে পারেন।')}),
 ('strong_actives_routine',
  {'text': ('Using too many products may irritate the skin, especially more than one strong or anti-ageing product. If your skin '
            'stings or reddens, you could use fewer at a time.',
            'Using too many products may irritate the skin, especially more than one anti-ageing product. If your skin stings or '
            'reddens, you could use fewer at a time.'),
   'text_bn': ('অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, বিশেষ করে একাধিক কড়া বা বয়সের ছাপ কমানোর পণ্য একসাথে ব্যবহার '
               'করলে। ত্বক জ্বালা করলে বা লাল হলে একবারে কম পণ্য ব্যবহার করতে পারেন।',
               'অনেক বেশি পণ্য ব্যবহারে ত্বকে জ্বালা হতে পারে, বিশেষ করে একাধিক বয়সের ছাপ কমানোর পণ্য একসাথে ব্যবহার করলে। ত্বক '
               'জ্বালা করলে বা লাল হলে একবারে কম পণ্য ব্যবহার করতে পারেন।')}))


def _apply(apps, forward):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    ClashRule = get_model("ClashRule")
    for code, fields in CHANGES:
        for field, (old, new) in fields.items():
            before, after = (old, new) if forward else (new, old)
            ClashRule.objects.filter(code=code, **{field: before}).update(**{field: after})
    clear_content_cache()


def forwards(apps, schema_editor):
    _apply(apps, True)


def backwards(apps, schema_editor):
    _apply(apps, False)


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0054_f1_clash_rules'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
