"""
IC-9: the medicine entries' seed (owner rules a-b, 12 Dec 2026). One row per topical steroid or steroid combination sold
in Bangladesh and applied to the skin, as listed on MedEx (medex.com.bd), every row checked against the raw page
(docs/data/steroid-medicines-check-2026-12-12.md). Columns: brand, generics (";"-separated), form, strength, company,
source_url, checked_on. Facts only.

load_medicines() is the one writer: the data migration 0042 (with its own dated file) and load_initial_data (with
CURRENT) both call it. It creates the missing rows only, so an admin's edits are kept.
"""

import csv
import datetime
import os

HERE = os.path.dirname(__file__)
CURRENT = os.path.join(HERE, "steroid_medicines_2026_12_12.csv")


def read_rows(path=CURRENT):
    """The CSV rows as dicts (generics a list, checked_on a date)."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = []
        for row in csv.DictReader(handle):
            rows.append({
                "brand": row["brand"].strip(), "generics": [g.strip() for g in row["generics"].split(";") if g.strip()],
                "form": row["form"].strip(), "strength": row["strength"].strip(), "company": row["company"].strip(),
                "source_url": row["source_url"].strip(), "checked_on": datetime.date.fromisoformat(row["checked_on"].strip()),
            })
    return rows


def load_medicines(MedicineProduct, path=CURRENT):
    """Create the entries that are missing (keyed by brand, form, strength and company). Returns rows created."""
    from ..ingredients.medicine import medicine_key

    have = set(MedicineProduct.objects.values_list("brand", "form", "strength", "company"))
    new = []
    for row in read_rows(path):
        if (row["brand"], row["form"], row["strength"], row["company"]) in have:
            continue
        have.add((row["brand"], row["form"], row["strength"], row["company"]))
        new.append(MedicineProduct(brand_key=medicine_key(row["brand"])[:120], **row))
    MedicineProduct.objects.bulk_create(new)       # bulk_create skips save(): brand_key is set here
    return len(new)
