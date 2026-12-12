"""
IC-13 (owner decision N-19c; Sprint 12): ingredient rows for retinal, adapalene, ketoconazole, permethrin and coal tar, and
plain "Arbutin" (beta-arbutin) apart from alpha-arbutin. Matches the seed load_initial_data uses (inci_1.py, both_sides.py).

Data (frozen in _ic13_new_ingredients_2026_12_12.json; later seed edits never change this migration):
- creates each row that is missing (as load_knowledge would), with its family key: retinal and adapalene stay in the retinol
  family, arbutin in the alpha-arbutin family, so the pregnancy, reactive-skin and clash rules are unchanged;
- moves the names "retinal" and "retinaldehyde" from the retinol row, and "arbutin" from the alpha-arbutin row, to the new
  rows (load_knowledge never moves an existing name), and adds the other names;
- adds the rows' flags with their sources, and fills the both-sides texts (empty fields only, so admin edits stay).
Reverse moves the names back and deletes the new rows. An empty database is skipped (load_initial_data seeds it).
"""

import datetime
import json
from pathlib import Path

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

FROZEN = Path(__file__).with_name("_ic13_new_ingredients_2026_12_12.json")
CHECKED_ON = datetime.date(2026, 12, 11)        # skin.ingredient_data.CHECKED_ON, the flags' source date
FIELDS = (("may_do", "may_do"), ("may_do_bn", "may_do_bn"), ("to_know", "to_know"), ("to_know_bn", "to_know_bn"),
          ("pregnancy_note", "pregnancy"), ("pregnancy_note_bn", "pregnancy_bn"))


def forwards(apps, schema_editor):
    if not content_is_seeded(lambda name: apps.get_model("skin", name)):
        return
    data = json.loads(FROZEN.read_text(encoding="utf-8"))
    Ingredient = apps.get_model("skin", "Ingredient")
    IngredientAlias = apps.get_model("skin", "IngredientAlias")
    IngredientFlag = apps.get_model("skin", "IngredientFlag")
    for row in data["rows"]:
        flags = [f["flag"] for f in row["flags"]]
        ingredient, created = Ingredient.objects.get_or_create(key=row["key"], defaults={
            "label": row["inci_name"], "inci_name": row["inci_name"], "functions": row["functions"], "targets": ",".join(row["targets"]),
            "what_it_does": row["what_it_does"], "what_it_does_bn": row["what_it_does_bn"], "family_key": row["family_key"],
            "is_base": False, "is_routine": False, "why": "", "product_type": "", "time": "", "sensitivity_safe": True,
            "dehydrated_safe": True, "phase_min": 1, "pregnancy_safe": "pregnancy_avoid" not in flags})
        changed = []
        if not created and ingredient.family_key != row["family_key"]:
            ingredient.family_key = row["family_key"]
            changed.append("family_key")
        for field, name in FIELDS:
            if not getattr(ingredient, field) and row["both_sides"].get(name):
                setattr(ingredient, field, row["both_sides"][name])
                changed.append(field)
        if not ingredient.both_sides_sources:
            ingredient.both_sides_sources = row["both_sides"]["sources"]
            changed.append("both_sides_sources")
        if changed:
            ingredient.save(update_fields=changed)
        for alias in row["aliases"]:
            existing = IngredientAlias.objects.filter(norm=alias["norm"]).first()
            if existing is None:
                IngredientAlias.objects.create(ingredient=ingredient, alias=alias["alias"], norm=alias["norm"], lang=alias["lang"],
                                               kind=alias["kind"])
            elif existing.ingredient_id != ingredient.pk and alias["norm"] in data["moved_from"]:
                existing.ingredient = ingredient
                existing.save(update_fields=["ingredient"])
        for flag in row["flags"]:
            IngredientFlag.objects.get_or_create(ingredient=ingredient, flag=flag["flag"], defaults={
                "source_name": flag["source_name"], "source_url": flag["source_url"], "checked_on": CHECKED_ON})
    clear_content_cache()


def backwards(apps, schema_editor):
    data = json.loads(FROZEN.read_text(encoding="utf-8"))
    Ingredient = apps.get_model("skin", "Ingredient")
    IngredientAlias = apps.get_model("skin", "IngredientAlias")
    for name, old_key in data["moved_from"].items():
        old = Ingredient.objects.filter(key=old_key).first()
        if old is not None:
            IngredientAlias.objects.filter(norm=name).update(ingredient=old)
    Ingredient.objects.filter(key__in=[row["key"] for row in data["rows"]]).delete()
    clear_content_cache()


class Migration(migrations.Migration):
    dependencies = [("skin", "0050_s11_healthcare_review")]

    operations = [migrations.RunPython(forwards, backwards)]
