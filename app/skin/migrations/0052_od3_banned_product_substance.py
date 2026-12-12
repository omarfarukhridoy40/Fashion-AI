"""
OD-3 (Sprint 12, owner decision N-19b of 12 Dec 2026). Matches the seed load_initial_data uses (skin/ingredient_data/safety.py
BSTI_SUBSTANCE).

BannedProduct.substance (admin-editable): the substance the regulator's notice names. Each notice's own text was checked:
BSTI 13 July 2022 names all 17 products for mercury (two also for hydroquinone); BSTI 4 August 2026 names all 8 creams for
mercury. So every row of those two notices is linked to the banned "mercury" row (25 rows in the seed). A product named for a
not_suggested substance reads "Not suggested"; any other stays "Caution".

Only rows with no substance yet are changed. Frozen here: later edits to the seed never change this migration. Reversible
(the column goes). Skips an empty database.
"""

import datetime

import django.db.models.deletion
from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

NOTICES = {datetime.date(2022, 7, 13): "mercury", datetime.date(2026, 8, 4): "mercury"}


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance, BannedProduct = get_model("SafetySubstance"), get_model("BannedProduct")
    for day, term in NOTICES.items():
        substance = SafetySubstance.objects.filter(level="banned", term=term).first()
        if substance is not None:
            BannedProduct.objects.filter(regulator="BSTI", source_date=day, substance__isnull=True).update(substance=substance)
    clear_content_cache()


def backwards(apps, schema_editor):
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0051_ic13_new_ingredients'),
    ]

    operations = [
        migrations.AddField(
            model_name='bannedproduct',
            name='substance',
            field=models.ForeignKey(blank=True, help_text="The substance the regulator's notice names (check the notice's own text).", null=True,
                                    on_delete=django.db.models.deletion.SET_NULL, related_name='named_products', to='skin.safetysubstance'),
        ),
        migrations.RunPython(forwards, backwards),
    ]
