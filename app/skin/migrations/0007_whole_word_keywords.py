"""
E-13 + Q1: keyword content for whole-word matching, on an already-seeded database.

Adds the Q1 pigmentation phrases ("old acne", "acne mark(s)", "acne scar(s)"),
the whole words that replace the prefix keywords "dehydrat" and "irritat", and
the word forms the old substring test matched implicitly. Retires the two prefix
keywords. On an empty DB it does nothing; load_initial_data seeds the content.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_12_keywords import CONTENT, RETIRED


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, RETIRED)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0006_flag_fallback_mask"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
