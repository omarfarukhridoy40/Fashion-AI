"""
I18N-2 healthcare review: three English content fixes (PROVISIONAL), Bangla wording
fixes and more Bangla/Banglish keywords, on an already-seeded database. On an empty
DB it does nothing; load_initial_data seeds the current content.

Forward-only, like 0004, 0007, 0009 and 0014.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, fill_bangla, sync_content
from skin.migrations._content_2026_12_bangla_review import BANGLA, CONTENT, FIELDS


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT)
    fill_bangla(get_model, BANGLA, overwrite=True, fields_by_model=FIELDS)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0014_bangla_content"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
