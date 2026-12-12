"""
IC-9 healthcare review follow-up (12 Dec 2026). Clinical content, matching the seed load_initial_data uses
(skin/ingredient_data/safety.py, skin/rx_only.py). Each data step runs only on a seeded database (a fresh install gets the
content from load_initial_data). Reversible. Texts frozen here: later edits to the seed never change this migration.

1. SafetySubstance.reason / reason_bn get room for the longer steroid reason (1000 / 1200 characters).
2. H4 and L8: the steroid reason says what long use does on the face and near the eyes, and that a doctor can advise how to
   stop slowly. Only rows still holding the 0042 text.
3. H7: eight more topical steroids are paste-scanned by generic name (restricted, medicine-only rows, with the steroid
   reason). Missing rows only; the way back removes only rows that still hold this migration's text.
4. As 0040 did: any seed row whose text was too long for the old 500-character column when 0028-0040 ran (load_safety
   skips those) is created now, with the current seed text. On a database already seeded this adds nothing new.
Wording PROVISIONAL for the dermatologist (N-15).
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

_STEROID_OLD = (
    "A steroid medicine: it calms itch and redness, usually within days. If a doctor prescribed it, use it the way, and "
    "for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with "
    "stretch marks and visible blood vessels) and cause acne and marks. On an itchy ring-shaped rash it can hide a "
    "fungal infection and let it spread. Stopping suddenly after long use can cause a flare.",
    "স্টেরয়েড ওষুধ: এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন "
    "বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার "
    "মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। "
    "অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে।")
_STEROID_NEW = (
    "A steroid medicine: it calms itch and redness, usually within days. If a doctor prescribed it, use it the way, and "
    "for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with "
    "stretch marks and visible blood vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and "
    "lighter or darker patches. Near the eyes, long use can raise eye pressure. On an itchy ring-shaped rash it can hide "
    "a fungal infection and let it spread. Stopping suddenly after long use can cause a flare; a doctor can advise how "
    "to stop slowly.",
    "স্টেরয়েড ওষুধ: এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন "
    "বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার "
    "মতো রক্তনালিসহ), আর ব্রণ, গালে বা মুখের চারপাশে লাল দানাদার ফুসকুড়ি, এবং ত্বকে হালকা বা গাঢ় ছোপ হতে পারে। চোখের কাছে "
    "অনেক দিন ব্যবহারে চোখের চাপ বাড়তে পারে। চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। "
    "অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে; কীভাবে ধীরে ধীরে বন্ধ করবেন, ডাক্তার তা বলে দিতে পারেন।")
NEW_TERMS = ("beclometasone", "beclomethasone", "diflucortolone", "alclometasone", "fluocinonide", "prednicarbate", "flumetasone",
             "flumethasone")
_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
           "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md", datetime.date(2026, 12, 11))


def _ingredient_ids(Ingredient):
    """{normalised INCI name: ingredient id}, as load_safety links a seed term to its ingredient."""
    from skin.ingredients.parse import norm

    return {norm(inci or key.replace("_", " ")): pk for pk, key, inci in Ingredient.objects.values_list("pk", "key", "inci_name")}


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    rows = SafetySubstance.objects.filter(level="restricted")
    rows.filter(reason=_STEROID_OLD[0]).update(reason=_STEROID_NEW[0])
    rows.filter(reason=_STEROID_NEW[0], reason_bn=_STEROID_OLD[1]).update(reason_bn=_STEROID_NEW[1])
    have = set(rows.values_list("term", flat=True))
    ids = _ingredient_ids(get_model("Ingredient"))
    SafetySubstance.objects.bulk_create([
        SafetySubstance(level="restricted", term=term, reason=_STEROID_NEW[0], reason_bn=_STEROID_NEW[1], rx_only=True,
                        source_name=_SOURCE[0], source_url=_SOURCE[1], source_date=_SOURCE[2], pregnancy_unsafe=False,
                        ingredient_id=ids.get(term))
        for term in NEW_TERMS if term not in have])
    from skin.ingredient_data.safety import load_safety

    load_safety(SafetySubstance, get_model("BannedProduct"), get_model("Ingredient"))
    clear_content_cache()


def backwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    rows = SafetySubstance.objects.filter(level="restricted")
    rows.filter(term__in=NEW_TERMS, reason=_STEROID_NEW[0], source_name=_SOURCE[0]).delete()
    rows.filter(reason=_STEROID_NEW[0], reason_bn=_STEROID_NEW[1]).update(reason_bn=_STEROID_OLD[1])
    rows.filter(reason=_STEROID_NEW[0]).update(reason=_STEROID_OLD[0])
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0044_ic9_medicine_seed_key'),
    ]

    operations = [
        migrations.AlterField(
            model_name='safetysubstance',
            name='reason',
            field=models.CharField(max_length=1000),
        ),
        migrations.AlterField(
            model_name='safetysubstance',
            name='reason_bn',
            field=models.CharField(blank=True, default='', max_length=1200),
        ),
        migrations.RunPython(forwards, backwards),
    ]
