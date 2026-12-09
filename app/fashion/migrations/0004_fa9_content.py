from django.db import migrations

from fashion.content import load_capsule_content
from fashion.migrations import _content_fa9


def forwards(apps, schema_editor):
    load_capsule_content(lambda name: apps.get_model("fashion", name), _content_fa9)


class Migration(migrations.Migration):

    dependencies = [("fashion", "0003_fa9_planner")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
