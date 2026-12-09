"""
E-1: apply the September 2026 content review to an already-seeded database.

load_initial_data only ever creates rows, so a DB seeded before the review kept
the old texts, the old keywords and the two dropped conflict pairs. This brings
such a DB to the reviewed content: it updates rows by key, creates the new ones
(e.g. the `spf` ingredient, the red_flag keywords) and deactivates the retired
rows. On an empty DB it does nothing; load_initial_data seeds the current content.

The content is a frozen snapshot (_content_2026_09.py), not the live seed, so this
migration means the same thing forever.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_09 import CONTENT, RETIRED


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, RETIRED)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0003_ingredient_caution_ingredient_pregnancy_safe"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
