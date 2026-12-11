"""S8-9 healthcare review: more red-flag phrases for a changing mole and a sore that doesn't heal (seeded DBs only)."""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_12_s8_9_review import CONTENT


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, {})
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0021_s8_9_mole_sore_red_flags"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
