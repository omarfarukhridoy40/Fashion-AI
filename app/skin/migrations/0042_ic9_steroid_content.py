"""
IC-9 "Is this cream a steroid?" (owner rules a-f, 12 Dec 2026). Clinical content, matching the seeds load_initial_data uses
(skin/ingredient_data/medicines.py, safety.py). Each step runs only on a seeded database (a fresh install gets the content
from load_initial_data). Reversible.

1. The medicine entries: 379 topical steroid and steroid-combination products sold in Bangladesh, from the dated CSV
   (every row checked against its MedEx page, docs/data/steroid-medicines-check-2026-12-12.md). Missing rows only.
2. Owner rule d: brand names are never paste-scanned. The restricted rows for the brand words Betnovate, Dermovate,
   Diprosone and Elocon go (generic names stay). "Elocon" in Bangladesh is econazole + triamcinolone (Amico), not
   mometasone; it is now a medicine entry found by its full name.
3. N-16 (both sides): the steroid reason says what it does fast first. Only rows still holding the IC-8 follow-up text.
Wording PROVISIONAL for the healthcare-reviewer and the dermatologist.
"""

import datetime
import os

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
# The loader as it was on 12 Dec 2026 (frozen: the live loader now matches on seed_key, a field added by 0044).
from skin.migrations._medicines_2026_12_12 import load_by_fields as load_medicines, read_rows

# Frozen on 12 Dec 2026: later edits to the seed files never change this migration.
MEDICINES_CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ingredient_data",
                             "steroid_medicines_2026_12_12.csv")
BRANDS = ("betnovate", "dermovate", "diprosone", "elocon")
_STEROID_OLD = (
    "A steroid medicine: if a doctor prescribed it, use it the way, and for as long as, they advised. Used for a long "
    "time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood vessels) and cause "
    "acne and marks. On an itchy ring-shaped rash it can hide a fungal infection and let it spread. Stopping suddenly "
    "after long use can cause a flare.",
    "স্টেরয়েড ওষুধ: ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা "
    "করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। চুলকানিওয়ালা গোল "
    "ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে।")
_STEROID_NEW = (
    "A steroid medicine: it calms itch and redness, usually within days. If a doctor prescribed it, use it the way, and "
    "for as long as, they advised. Used for a long time on the face, or to lighten skin, it can thin the skin (with "
    "stretch marks and visible blood vessels) and cause acne and marks. On an itchy ring-shaped rash it can hide a "
    "fungal infection and let it spread. Stopping suddenly after long use can cause a flare.",
    "স্টেরয়েড ওষুধ: এটি চুলকানি ও লালচে ভাব কমায়, সাধারণত কয়েক দিনের মধ্যে। ডাক্তার দিয়ে থাকলে তিনি যেভাবে ও যত দিন "
    "বলেছেন, সেভাবে ব্যবহার করুন। মুখে অনেক দিন, বা ত্বক ফর্সা করতে ব্যবহার করলে ত্বক পাতলা হতে পারে (ফাটা দাগ ও চোখে পড়ার "
    "মতো রক্তনালিসহ), ব্রণ ও দাগ হতে পারে। চুলকানিওয়ালা গোল ফুসকুড়িতে এটি ছত্রাকের সংক্রমণ ঢেকে রাখতে ও ছড়িয়ে দিতে পারে। "
    "অনেক দিন ব্যবহারের পর হঠাৎ বন্ধ করলে সমস্যা বেড়ে যেতে পারে।")
# (level, old reason, old reason_bn, new reason, new reason_bn), as 0039 lists them
SAFETY = (("restricted", *_STEROID_OLD, *_STEROID_NEW),)
# The brand rows as 0040 left them, for the way back.
_BRAND_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
                 "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md",
                 datetime.date(2026, 12, 11))


def _texts(SafetySubstance, forward):
    for level, old, old_bn, new, new_bn in SAFETY:
        old, old_bn, new, new_bn = (old, old_bn, new, new_bn) if forward else (new, new_bn, old, old_bn)
        rows = SafetySubstance.objects.filter(level=level)
        rows.filter(reason=old).update(reason=new)
        rows.filter(reason=new, reason_bn=old_bn).update(reason_bn=new_bn)


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    load_medicines(get_model("MedicineProduct"), MEDICINES_CSV)
    SafetySubstance = get_model("SafetySubstance")
    SafetySubstance.objects.filter(level="restricted", term__in=BRANDS).delete()
    _texts(SafetySubstance, True)
    clear_content_cache()


def backwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    MedicineProduct = get_model("MedicineProduct")
    for row in read_rows(MEDICINES_CSV):
        MedicineProduct.objects.filter(brand=row["brand"], form=row["form"], strength=row["strength"], company=row["company"]).delete()
    SafetySubstance = get_model("SafetySubstance")
    _texts(SafetySubstance, False)
    have = set(SafetySubstance.objects.filter(level="restricted").values_list("term", flat=True))
    SafetySubstance.objects.bulk_create([
        SafetySubstance(level="restricted", term=term, reason=_STEROID_OLD[0], reason_bn=_STEROID_OLD[1], rx_only=True,
                        source_name=_BRAND_SOURCE[0], source_url=_BRAND_SOURCE[1], source_date=_BRAND_SOURCE[2], pregnancy_unsafe=False)
        for term in BRANDS if term not in have])
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0041_ic9_medicine_product'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
