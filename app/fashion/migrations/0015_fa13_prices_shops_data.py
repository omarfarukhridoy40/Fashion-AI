"""
FA-13 (decision N-9): import the 64 fashion price rows and merge the 26 research shops into the 14 FA-9 shops, from
the dated copies of docs/data/fashion/ (collected 11 Dec 2026). Like every fashion content migration, it runs on every
database (the FA-9 shops are loaded by migration 0004). The FA-9 shops get RS-4d §5.2 as their first source.

Reverse: the price rows and the shops this migration added go; the FA-9 shops lose the CSV fields again.
"""

import os

from django.db import migrations

from fashion.price_data import load_all

# Frozen on 11 Dec 2026: a later data update gets its own dated files and migration.
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
PRICES_CSV = os.path.join(DATA, "fashion_item_prices_2026_12_11.csv")
SHOPS_CSV = os.path.join(DATA, "fashion_shops_2026_12_11.csv")


def forwards(apps, schema_editor):
    load_all(lambda name: apps.get_model("fashion", name), PRICES_CSV, SHOPS_CSV)


def backwards(apps, schema_editor):
    from fashion.migrations._content_fa9 import SHOPS

    apps.get_model("fashion", "ItemPrice").objects.all().delete()
    Shop = apps.get_model("fashion", "Shop")
    Shop.objects.exclude(key__in=[row["key"] for row in SHOPS]).delete()
    Shop.objects.update(website="", sources=[], research={})


class Migration(migrations.Migration):

    dependencies = [("fashion", "0014_fa13_prices_shops")]

    operations = [migrations.RunPython(forwards, backwards)]
