"""IC-1: the checker's ingredient knowledge (skin.ingredient_data), with aliases and sourced flags."""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data import load_knowledge


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets the knowledge from load_initial_data
    load_knowledge(get_model("Ingredient"), get_model("IngredientAlias"), get_model("IngredientFlag"))
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0025_ic1_ingredient_knowledge"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
