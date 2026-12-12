"""
IC-9 medicine seed, frozen on 12 Dec 2026 for the migrations (0042, 0044). Later edits to skin/ingredient_data/medicines.py
or skin/ingredients/medicine.py never change what an applied migration does.

- load_by_fields: the 0042 loader as written (missing rows keyed by brand, form, strength and company; no seed key).
- seed_key / fallback_key: the IC-9 fix key (0044): each product's own MedEx brand page (the CSV's brand_url), or, for a
  row without one, "source_url#brand|form|strength".
"""

import csv
import datetime
import re
import unicodedata

_DASHES = str.maketrans({"–": "-", "—": "-", "‐": "-", "‑": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
                         "০": "0", "১": "1", "২": "2", "৩": "3", "৪": "4", "৫": "5", "৬": "6", "৭": "7", "৮": "8", "৯": "9"})
_SPACES = re.compile(r"\s+")
_FOLD = re.compile(r"[\s\-.]+")
SEED_KEY_LENGTH = 500
FIELDS = ("brand", "form", "strength", "company")


def _norm(name):
    text = unicodedata.normalize("NFKC", str(name or "")).casefold().translate(_DASHES)
    if any(unicodedata.category(ch) == "Cf" for ch in text):
        text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    return _SPACES.sub(" ", text).strip(" .*†‡")


def medicine_key(name):
    return _FOLD.sub(" ", _norm(name)).strip()


def read_rows(path):
    """The CSV rows as dicts with the 0042 columns only (generics a list, checked_on a date) plus brand_url ("" if none)."""
    with open(path, encoding="utf-8", newline="") as handle:
        return [{
            "brand": row["brand"].strip(), "generics": [g.strip() for g in row["generics"].split(";") if g.strip()],
            "form": row["form"].strip(), "strength": row["strength"].strip(), "company": row["company"].strip(),
            "source_url": row["source_url"].strip(), "checked_on": datetime.date.fromisoformat(row["checked_on"].strip()),
            "brand_url": (row.get("brand_url") or "").strip(),
        } for row in csv.DictReader(handle)]


def load_by_fields(MedicineProduct, path):
    """0042 as written: create the missing entries keyed by brand, form, strength and company. Returns rows created."""
    have = set(MedicineProduct.objects.values_list(*FIELDS))
    new = []
    for row in read_rows(path):
        row.pop("brand_url")
        key = tuple(row[f] for f in FIELDS)
        if key in have:
            continue
        have.add(key)
        new.append(MedicineProduct(brand_key=medicine_key(row["brand"])[:120], **row))
    MedicineProduct.objects.bulk_create(new)
    return len(new)


def fallback_key(source_url, brand, form, strength):
    return f"{source_url}#{brand}|{form}|{strength}"[:SEED_KEY_LENGTH]


def seed_key(row):
    """A CSV row's seed key: its brand page, else the fallback key."""
    return (row.get("brand_url") or fallback_key(row["source_url"], row["brand"], row["form"], row["strength"]))[:SEED_KEY_LENGTH]
