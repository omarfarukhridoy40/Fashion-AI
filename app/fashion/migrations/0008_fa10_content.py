from django.db import migrations

from fashion.migrations import _content_fa10

MODELS = ("SuitOption", "SuitColour", "SuitFabric", "SuitRule", "TailorMeasurement")
CONTENT = ("SUIT_OPTIONS", "SUIT_COLOURS", "SUIT_FABRICS", "SUIT_RULES", "TAILOR_MEASUREMENTS")


def forwards(apps, schema_editor):
    """Frozen copy of the FA-10 loader: later loader changes must not change this migration."""
    for name, attribute in zip(MODELS, CONTENT):
        model = apps.get_model("fashion", name)
        model.objects.all().delete()
        model.objects.bulk_create([model(position=index, **row) for index, row in enumerate(getattr(_content_fa10, attribute))])
    from fashion.content import _bump
    _bump()


class Migration(migrations.Migration):

    dependencies = [("fashion", "0007_fa10_suit")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
