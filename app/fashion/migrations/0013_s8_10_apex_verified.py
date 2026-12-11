from django.db import migrations

from fashion.migrations import _content_s8_10


def forwards(apps, schema_editor):
    """S8-10 (owner decision 12): the Apex search link works again (re-checked 11 Dec 2026)."""
    Shop = apps.get_model("fashion", "Shop")
    for key, changes in _content_s8_10.SHOP_UPDATES.items():
        Shop.objects.filter(key=key).update(**changes)
    from fashion.content import _bump
    _bump()


class Migration(migrations.Migration):

    dependencies = [("fashion", "0012_palettecolour_hex_validator")]

    # Reverse is a no-op on purpose, like 0011: the flag is a data correction we keep.
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
