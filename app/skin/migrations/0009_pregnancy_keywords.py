"""
E-15 (owner decision 6): pregnancy words in the free text leave the red_flag
keyword group for the information-only "pregnancy" group, on an already-seeded
database. On an empty DB it does nothing; load_initial_data seeds the content.

Forward-only, like 0004 and 0007: reversing to 0008 leaves the keyword rows as
they are. Rolling back the code without this content would lose pregnancy
handling for typed text, so roll back content and code together.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_12_pregnancy import CONTENT, RETIRED


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, RETIRED)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0008_userskinprofile_is_phased"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
