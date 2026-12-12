"""
IC-11 (owner decision N-16; Sprint 11): both sides for the common actives. Matches the seed load_initial_data uses
(skin/ingredient_data/both_sides.py).

Schema: Ingredient.may_do(_bn), to_know(_bn), pregnancy_note(_bn), both_sides_sources, rinse_off_both_sides.
Data (frozen in _both_sides_2026_12_12.json; later seed edits never change this migration): fills those fields on the
existing ingredient rows, empty fields only. Reverse empties them again. An empty database is skipped (load_initial_data
seeds it).
"""

import json
from pathlib import Path

from django.db import migrations, models

from skin.content_sync import clear_content_cache, content_is_seeded

FROZEN = Path(__file__).with_name("_both_sides_2026_12_12.json")
FIELDS = (("may_do", "may_do"), ("may_do_bn", "may_do_bn"), ("to_know", "to_know"), ("to_know_bn", "to_know_bn"),
          ("pregnancy_note", "pregnancy"), ("pregnancy_note_bn", "pregnancy_bn"))


def forwards(apps, schema_editor):
    if not content_is_seeded(lambda name: apps.get_model("skin", name)):
        return
    data = json.loads(FROZEN.read_text(encoding="utf-8"))
    Ingredient = apps.get_model("skin", "Ingredient")
    for ingredient in Ingredient.objects.filter(key__in=data["both_sides"]):
        entry, changed = data["both_sides"][ingredient.key], []
        for field, name in FIELDS:
            if not getattr(ingredient, field) and entry.get(name):
                setattr(ingredient, field, entry[name])
                changed.append(field)
        if not ingredient.both_sides_sources:
            ingredient.both_sides_sources = entry["sources"]
            changed.append("both_sides_sources")
        if not ingredient.rinse_off_both_sides and ingredient.key in data["rinse_off"]:
            ingredient.rinse_off_both_sides = data["rinse_off"][ingredient.key]
            changed.append("rinse_off_both_sides")
        if changed:
            ingredient.save(update_fields=changed)
    clear_content_cache()


def backwards(apps, schema_editor):
    data = json.loads(FROZEN.read_text(encoding="utf-8"))
    apps.get_model("skin", "Ingredient").objects.filter(key__in=data["both_sides"]).update(
        may_do="", may_do_bn="", to_know="", to_know_bn="", pregnancy_note="", pregnancy_note_bn="",
        both_sides_sources=[], rinse_off_both_sides={})
    clear_content_cache()


class Migration(migrations.Migration):
    dependencies = [("skin", "0047_ic12_personal_care_batch_2")]

    operations = [
        migrations.AddField("ingredient", "may_do", models.TextField(
            blank=True, default="", help_text="What it may do (both sides, N-16). Calm words, no commands (N-15).")),
        migrations.AddField("ingredient", "may_do_bn", models.TextField(blank=True, default="")),
        migrations.AddField("ingredient", "to_know", models.TextField(
            blank=True, default="", help_text="What to know: side effects, how long, who should be careful.")),
        migrations.AddField("ingredient", "to_know_bn", models.TextField(blank=True, default="")),
        migrations.AddField("ingredient", "pregnancy_note", models.TextField(
            blank=True, default="", help_text="Only where a checked source states a pregnancy point.")),
        migrations.AddField("ingredient", "pregnancy_note_bn", models.TextField(blank=True, default="")),
        migrations.AddField("ingredient", "both_sides_sources", models.JSONField(
            blank=True, default=list, help_text='[{"name", "url", "checked"}] for the texts above.')),
        migrations.AddField("ingredient", "rinse_off_both_sides", models.JSONField(
            blank=True, default=dict, help_text="The same texts for a rinse-off product (salicylic acid in a dandruff shampoo).")),
        migrations.RunPython(forwards, backwards),
    ]
