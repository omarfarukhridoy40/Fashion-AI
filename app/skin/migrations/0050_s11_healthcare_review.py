"""
Sprint 11 healthcare review (batched), matching the seed (skin/ingredient_data/safety.py, both_sides_a.py, both_sides_b.py):
- zinc pyrithione: "it can harm fertility" -> the EU class is about an unborn baby (SCCS/1614/19: fertility unlikely to be
  of concern; Repr. 1B, H360D);
- tranexamic acid: no week-8 placebo claim (no cited source states it); tablets are a medicine taken on a doctor's advice;
- zinc pyrithione and salicylic acid in a shampoo: the AAD's curly-hair advice no longer reads as a condition.
Old and new texts are frozen in _s11_healthcare_review.json. A row changes only while it still has the old text (an
admin's edit is kept); reverse puts the old text back the same way. An empty database is skipped.
"""

import json
from pathlib import Path

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

FROZEN = Path(__file__).with_name("_s11_healthcare_review.json")


def _apply(apps, src, dst):
    if not content_is_seeded(lambda name: apps.get_model("skin", name)):
        return
    data = json.loads(FROZEN.read_text(encoding="utf-8"))
    SafetySubstance, Ingredient = apps.get_model("skin", "SafetySubstance"), apps.get_model("skin", "Ingredient")
    for term, fields in data["safety"].items():
        for field, texts in fields.items():
            SafetySubstance.objects.filter(term=term, **{field: texts[src]}).update(**{field: texts[dst]})
    for key, fields in data["ingredients"].items():
        for field, texts in fields.items():
            Ingredient.objects.filter(key=key, **{field: texts[src]}).update(**{field: texts[dst]})
    for key, fields in data["rinse_off"].items():
        for ingredient in Ingredient.objects.filter(key=key):
            variant = dict(ingredient.rinse_off_both_sides or {})
            changed = False
            for field, texts in fields.items():
                if variant.get(field) == texts[src]:
                    variant[field] = texts[dst]
                    changed = True
            if changed:
                ingredient.rinse_off_both_sides = variant
                ingredient.save(update_fields=["rinse_off_both_sides"])
    clear_content_cache()


def forwards(apps, schema_editor):
    _apply(apps, 0, 1)


def backwards(apps, schema_editor):
    _apply(apps, 1, 0)


class Migration(migrations.Migration):
    dependencies = [("skin", "0049_low_drop_unused_alias_trigram_index")]

    operations = [migrations.RunPython(forwards, backwards)]
