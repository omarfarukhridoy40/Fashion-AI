"""
OD-1 (Sprint 11, owner decisions of 12 Dec 2026). Matches the seed load_initial_data uses (skin/ingredient_data/safety.py).

- N-18b: SafetySubstance.not_suggested (admin-editable). The mercury rows are flagged: a finding on them reads "Not suggested".
  Only rows that are not flagged yet are changed; an admin's later change is kept by load_initial_data (it creates missing rows only).
- N-18c: every prescription-medicine brand name leaves the paste scan, as IC-9 (0042) did for the four steroid brands: the
  restricted rows for Retin-A, Retino-A, Accutane, Roaccutane, Melacare and Tri-Luma are removed. Their generics (tretinoin,
  isotretinoin, hydroquinone, fluocinolone) stay. Doctor routine steps still treat the brands as prescriptions (skin/rx_only.py).

Frozen here: later edits to the seed never change this migration. Reversible. Skips an empty database.
"""

import datetime

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

MERCURY_TERMS = ("mercury", "mercuric chloride", "mercurous chloride", "calomel", "ammoniated mercury", "hydrargyri",
                 "mercuric iodide", "mercuric oxide", "hydrargyrum", "parod")
BRANDS = ("retin a", "retino a", "accutane", "roaccutane", "melacare", "tri luma")
# The brand rows as restricted_rows() made them before this migration, for the way back (all six are pregnancy-unsafe).
_RX_REASON = ("A prescription medicine in Bangladesh: if a doctor prescribed it, use it the way they advised.",
              "বাংলাদেশে এটি প্রেসক্রিপশনের ওষুধ: ডাক্তার দিয়ে থাকলে তাঁর পরামর্শমতো ব্যবহার করুন।")
_RX_SOURCE = ("Fashion AI prescription-only list (S8-6, skin/rx_only.py; RS-2)",
              "https://github.com/omarfarukhridoy40/Fashion-AI/blob/main/docs/review/clinical-decisions.md",
              datetime.date(2026, 12, 11))


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    SafetySubstance.objects.filter(level="banned", term__in=MERCURY_TERMS, not_suggested=False).update(not_suggested=True)
    SafetySubstance.objects.filter(level="restricted", term__in=BRANDS).delete()
    clear_content_cache()


def backwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    have = set(SafetySubstance.objects.filter(level="restricted").values_list("term", flat=True))
    SafetySubstance.objects.bulk_create([
        SafetySubstance(level="restricted", term=term, reason=_RX_REASON[0], reason_bn=_RX_REASON[1], rx_only=True,
                        source_name=_RX_SOURCE[0], source_url=_RX_SOURCE[1], source_date=_RX_SOURCE[2], pregnancy_unsafe=True)
        for term in BRANDS if term not in have])
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0045_ic9_healthcare_review'),
    ]

    operations = [
        migrations.AddField(
            model_name='safetysubstance',
            name='not_suggested',
            field=models.BooleanField(default=False, help_text='A finding reads "Not suggested" (mercury; the dermatologist may add more).'),
        ),
        migrations.RunPython(forwards, backwards),
    ]
