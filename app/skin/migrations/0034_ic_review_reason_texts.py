"""
Sprint 9 healthcare review 2 (item 10): a banned finding already says where and since, so each banned substance's
reason now says only why (EN and BN). Lilial's Bangla text gains "can harm fertility"; zinc pyrithione gets a reason.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data.safety import BANNED
from skin.ingredients.parse import norm


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    for term, _term_bn, reason, reason_bn, *_rest in BANNED:
        SafetySubstance.objects.filter(level="banned", term=norm(term)).update(reason=reason, reason_bn=reason_bn)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0033_ic6_search_and_suggestions"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
