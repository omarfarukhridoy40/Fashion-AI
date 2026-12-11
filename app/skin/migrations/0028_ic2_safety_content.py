"""IC-2: seed the safety lists (banned, restricted / medicine-only, BSTI-named products) with sources and dates."""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data.safety import load_safety


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets the lists from load_initial_data
    load_safety(get_model("SafetySubstance"), get_model("BannedProduct"), get_model("Ingredient"))
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0027_ic2_safety_lists"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
