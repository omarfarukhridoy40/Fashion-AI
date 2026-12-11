"""
S8-9 (owner decision 11): red-flag keywords for a changing mole, a bleeding mole and a sore that doesn't heal, on an
already-seeded database. On an empty DB it does nothing; load_initial_data seeds the content.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_12_s8_9_red_flags import CONTENT


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, {})
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0020_s8_7_anonymised_result"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
