"""
IC-9: the medicine entries' seed (owner rules a-b, 12 Dec 2026). One row per topical steroid or steroid combination sold
in Bangladesh and applied to the skin, as listed on MedEx (medex.com.bd), every row checked against the raw page
(docs/data/steroid-medicines-check-2026-12-12.md). Columns: brand, generics (";"-separated), form, strength, company,
source_url (the generic's MedEx brand-names page, shared by many rows: the cited list), checked_on, brand_url (the
product's own MedEx brand page, one per row). Facts only.

load_medicines() is the writer load_initial_data uses (the data migrations use their frozen copy,
skin/migrations/_medicines_2026_12_12.py). It matches rows on MedicineProduct.seed_key (the brand_url, or
"source_url#brand|form|strength" for a row without one) and creates the missing keys only, so an admin's edits are kept
and an edited row never comes back as a duplicate (IC-9 fix, architect 12 Dec 2026).
"""

import csv
import datetime
import os

HERE = os.path.dirname(__file__)
CURRENT = os.path.join(HERE, "steroid_medicines_2026_12_12.csv")
SEED_KEY_LENGTH = 500


def fallback_key(source_url, brand, form, strength):
    """The seed key of a row without its own brand page."""
    return f"{source_url}#{brand}|{form}|{strength}"[:SEED_KEY_LENGTH]


def read_rows(path=CURRENT):
    """The CSV rows as dicts (generics a list, checked_on a date, seed_key the brand page or the fallback key)."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = []
        for row in csv.DictReader(handle):
            item = {
                "brand": row["brand"].strip(), "generics": [g.strip() for g in row["generics"].split(";") if g.strip()],
                "form": row["form"].strip(), "strength": row["strength"].strip(), "company": row["company"].strip(),
                "source_url": row["source_url"].strip(), "checked_on": datetime.date.fromisoformat(row["checked_on"].strip()),
            }
            brand_url = (row.get("brand_url") or "").strip()
            item["seed_key"] = (brand_url or fallback_key(item["source_url"], item["brand"], item["form"], item["strength"]))[:SEED_KEY_LENGTH]
            rows.append(item)
    return rows


def load_medicines(MedicineProduct, path=CURRENT):
    """Create the entries whose seed key is missing. Returns rows created.

    A row whose brand, form, strength and company already exist (an entry added in the admin, no seed key) is not
    created again either: the table allows each of those once.
    """
    from ..ingredients.medicine import medicine_key

    keys = set(MedicineProduct.objects.exclude(seed_key=None).values_list("seed_key", flat=True))
    fields = set(MedicineProduct.objects.values_list("brand", "form", "strength", "company"))
    new = []
    for row in read_rows(path):
        same = (row["brand"], row["form"], row["strength"], row["company"])
        if row["seed_key"] in keys or same in fields:
            continue
        keys.add(row["seed_key"])
        fields.add(same)
        new.append(MedicineProduct(brand_key=medicine_key(row["brand"])[:120], **row))
    MedicineProduct.objects.bulk_create(new)       # bulk_create skips save(): brand_key is set here
    return len(new)
