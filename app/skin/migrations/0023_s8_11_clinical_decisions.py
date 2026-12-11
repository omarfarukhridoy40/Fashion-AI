"""
S8-11 (owner decision 13): clinical wording and avoid-list changes on an already-seeded database. On an empty DB it
does nothing; load_initial_data seeds the content.

The Bangla of every changed text is set from the snapshot (blank where it has none yet), so the old text's Bangla
never stays next to the new English. Forward-only, like 0015.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded, sync_content
from skin.migrations._content_2026_12_s8_11 import BANGLA, CONTENT, FIELDS


def set_bangla(get_model):
    for model_name, fields in FIELDS:
        model = get_model(model_name)
        for field in fields:
            limit = model._meta.get_field(field).max_length      # a text longer than a CharField can't be in it
            for english, bangla in BANGLA.items():
                if limit and len(english) > limit:
                    continue
                model.objects.filter(**{field: english}).update(**{f"{field}_bn": bangla})


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    sync_content(get_model, CONTENT, {})
    set_bangla(get_model)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0022_s8_9_review_red_flags"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
