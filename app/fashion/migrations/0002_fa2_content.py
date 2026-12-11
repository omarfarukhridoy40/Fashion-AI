from django.db import migrations

from fashion.content import load_content
from fashion.migrations import _content_fa2


def forwards(apps, schema_editor):
    load_content(lambda name: apps.get_model("fashion", name), _content_fa2)


class Migration(migrations.Migration):

    dependencies = [("fashion", "0001_initial")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
