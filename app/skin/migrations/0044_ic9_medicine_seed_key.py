"""
IC-9 fix (architect, 12 Dec 2026): load_medicines keyed rows by brand, form, strength and company, so after an admin
edited one of those the next load created the seed row again next to the edited one. MedicineProduct gains seed_key
(non-editable, unique): the product's own MedEx brand page (the CSV's new brand_url column; the CSV's source_url is the
generic's brand-names page, shared by many rows), or "source_url#brand|form|strength" for a row without one.

1. Add the field, nullable and not yet unique.
2. Backfill the existing rows from the frozen CSV (skin/migrations/_medicines_2026_12_12.py):
   a. a row still exactly as seeded (brand, form, strength, company) gets that row's brand page;
   b. an edited row gets the brand page of the one CSV row (not taken by a) that matches 4 of its 5 fields (brand, form,
      strength, company, source_url), when exactly one CSV row is that close and no other row claims it;
   c. any other row (edited further, or added in the admin) gets the fallback key from its own values, made unique with
      "|company" and then "|#id" if it is already taken.
3. Make the field unique.

Reversible: the way back drops the field. 0042's reverse then matches by brand, form, strength and company as it always
did, so it deletes only rows still exactly as seeded and keeps an admin's edited rows (the safe side).
"""

import os

from django.db import migrations, models

from skin.migrations._medicines_2026_12_12 import FIELDS, SEED_KEY_LENGTH, fallback_key, read_rows, seed_key

# Frozen on 12 Dec 2026, the copy with brand_url (379 rows, all with their brand page).
MEDICINES_CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ingredient_data",
                             "steroid_medicines_2026_12_12.csv")
CLOSE = ("brand", "form", "strength", "company", "source_url")
HELP = ("IC-9 fix: which seed row this is (its own MedEx brand page). load_medicines matches on it, so editing the brand, "
        "form, strength or company never brings the seed row back. Empty for an entry added here.")


def plan_keys(entries, rows, taken=()):
    """{entry id: seed key} for entries (dicts with id and the CLOSE fields) against the CSV rows. Pure, for the tests."""
    taken = set(taken)
    keys, left = {}, []
    exact = {tuple(r[f] for f in FIELDS): seed_key(r) for r in rows}
    for entry in entries:
        key = exact.get(tuple(entry[f] for f in FIELDS))
        if key and key not in taken:
            keys[entry["id"]] = key
            taken.add(key)
        else:
            left.append(entry)
    picks = {}
    for entry in left:
        close = [seed_key(r) for r in rows if seed_key(r) not in taken and sum(entry[f] == r[f] for f in CLOSE) >= len(CLOSE) - 1]
        if len(close) == 1:
            picks[entry["id"]] = close[0]
    claimed = [key for key in picks.values()]
    for entry in left:
        key = picks.get(entry["id"])
        if key and claimed.count(key) == 1:
            keys[entry["id"]] = key
            taken.add(key)
    for entry in left:
        if entry["id"] in keys:
            continue
        key = fallback_key(entry["source_url"], entry["brand"], entry["form"], entry["strength"])
        for extra in (f"|{entry['company']}", f"|#{entry['id']}"):
            if key not in taken:
                break
            key = (key + extra)[:SEED_KEY_LENGTH]
        if key in taken:
            key = f"#{entry['id']}"
        keys[entry["id"]] = key
        taken.add(key)
    return keys


def forwards(apps, schema_editor):
    MedicineProduct = apps.get_model("skin", "MedicineProduct")
    taken = set(MedicineProduct.objects.exclude(seed_key=None).values_list("seed_key", flat=True))
    entries = list(MedicineProduct.objects.filter(seed_key=None).order_by("pk").values("id", *CLOSE))
    if not entries:
        return
    for pk, key in plan_keys(entries, read_rows(MEDICINES_CSV), taken).items():
        MedicineProduct.objects.filter(pk=pk).update(seed_key=key)


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0043_df1_camera_scan'),
    ]

    operations = [
        migrations.AddField(
            model_name='medicineproduct',
            name='seed_key',
            field=models.CharField(blank=True, editable=False, help_text=HELP, max_length=500, null=True),
        ),
        migrations.RunPython(forwards, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='medicineproduct',
            name='seed_key',
            field=models.CharField(blank=True, editable=False, help_text=HELP, max_length=500, null=True, unique=True),
        ),
    ]
