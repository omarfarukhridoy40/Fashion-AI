from django.db import migrations

from fashion.migrations import _content_fa9


def forwards(apps, schema_editor):
    Shop = apps.get_model("fashion", "Shop")
    Shop.objects.filter(verified=True).update(last_checked=_content_fa9.SHOPS_CHECKED_ON)


class Migration(migrations.Migration):

    dependencies = [("fashion", "0005_shop_last_checked")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
