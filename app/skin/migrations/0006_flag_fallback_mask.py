"""
E-11: flag the fallback face mask on an already-seeded database.

masks.py used to fall back to a mask found by its hard-coded name. The fallback
is now the mask with is_fallback=True. This flags the same mask the old code
used, so existing databases behave exactly as before. On an empty DB it does
nothing; load_initial_data seeds the flag. If an admin already flagged a mask,
that choice is kept.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

# Frozen: the name masks.py hard-coded before E-11.
FALLBACK_MASK_NAME = "Aloe Vera and Cucumber Calm Mask"


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    FaceMask = get_model("FaceMask")
    if FaceMask.objects.filter(is_fallback=True).exists():
        return
    FaceMask.objects.filter(name=FALLBACK_MASK_NAME).update(is_fallback=True)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0005_facemask_is_fallback"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
