"""Sprint 9 addendum §3: the EU-banned parabens (358/2014) and "4-methylbenzylidene" (4-MBC split by a comma)."""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data.safety import load_safety


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets them from load_initial_data
    load_safety(get_model("SafetySubstance"), get_model("BannedProduct"), get_model("Ingredient"))
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0031_ic_addendum_product_research"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
