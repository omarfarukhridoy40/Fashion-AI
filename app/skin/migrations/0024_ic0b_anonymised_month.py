"""IC-0b (owner decision, 11 December 2026): anonymised results keep the month, not the day."""

from django.db import migrations, models


def round_to_month(apps, schema_editor):
    """Existing anonymised rows keep only their month (the first day of it)."""
    AnonymisedSkinResult = apps.get_model("skin", "AnonymisedSkinResult")
    for row in AnonymisedSkinResult.objects.exclude(day=None).only("id", "day").iterator():
        if row.day.day != 1:
            AnonymisedSkinResult.objects.filter(pk=row.pk).update(day=row.day.replace(day=1))


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0023_s8_11_clinical_decisions"),
    ]

    operations = [
        migrations.AlterField(
            model_name="anonymisedskinresult",
            name="day",
            field=models.DateField(help_text="The month the answers were given, stored as its first day (IC-0b).", null=True),
        ),
        migrations.RunPython(round_to_month, migrations.RunPython.noop),
    ]
