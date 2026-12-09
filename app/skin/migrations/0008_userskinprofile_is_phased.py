"""
Follow-up 5: UserSkinProfile.is_phased, phased_reason and questionnaire_version.

Backfill: before this migration, conflict_detected was True only for a phased
plan (before E-6 a concern pair was the only phased trigger; during Sprint 1 the
view stored "is phased" there). So is_phased = conflict_detected is right for
every existing row. phased_reason and questionnaire_version stay blank for old
rows: the reason and the form version weren't recorded.
"""

from django.db import migrations, models


def backfill_is_phased(apps, schema_editor):
    UserSkinProfile = apps.get_model("skin", "UserSkinProfile")
    UserSkinProfile.objects.filter(conflict_detected=True).update(is_phased=True)


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0007_whole_word_keywords"),
    ]

    operations = [
        migrations.AddField(
            model_name="userskinprofile",
            name="is_phased",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="userskinprofile",
            name="phased_reason",
            field=models.CharField(
                blank=True,
                choices=[("barrier_state", "Barrier state"), ("concern_conflict", "Conflicting concerns")],
                help_text="Why the plan is phased; blank for standard plans and rows saved before follow-up 5",
                max_length=30,
            ),
        ),
        migrations.AddField(
            model_name="userskinprofile",
            name="questionnaire_version",
            field=models.CharField(
                blank=True,
                help_text="Questionnaire the answers came from (2026-12 = RS-11 form); blank for older rows",
                max_length=20,
            ),
        ),
        migrations.RunPython(backfill_is_phased, migrations.RunPython.noop),
    ]
