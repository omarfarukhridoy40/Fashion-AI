"""
I18N-2: Bangla content and Bangla/Banglish free-text keywords on an already-seeded
database. On an empty DB it does nothing; load_initial_data seeds the content.

Forward-only, like 0004, 0007 and 0009: reversing to 0013 leaves the rows as they are.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, fill_bangla, sync_content
from skin.migrations._content_2026_12_bangla import BANGLA, CONTENT, FIELDS


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT)
    fill_bangla(get_model, BANGLA, fields_by_model=FIELDS)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0013_bangla_columns"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
