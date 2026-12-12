"""
IC-5: import product-ingredient CSV files for the ingredient checker, all or nothing.

Every row is validated (skin.ingredients.importer); rows are deduped on brand + name + variant (within the files and
against the database: an existing product is updated); imported products have is_recommendable=False, so they are
checked but never suggested in a routine. Names the matcher doesn't know are written to a review file, most common
first, and whitening or beauty creams without an ingredient list are listed. Never invents a product.
"""

import csv
from collections import Counter

from django.db import transaction

from .db_access import clear_all_caches, get_product_categories
from .ingredients import service
from .ingredients.importer import category_lookup, dedupe_key, validate_checker_row
from .ingredients.match import match_label
from .models import Product

MAX_ROWS = 20000


def _read(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) > MAX_ROWS:
        raise ValueError(f"{path}: more than {MAX_ROWS} rows; split the file")
    return rows


def import_checker_files(paths, dry_run=False, report_path=None, stdout=None, stderr=None):
    from django.core.management.base import CommandError

    clean_rows, problems, warnings, seen = [], [], [], {}
    categories = category_lookup(list(get_product_categories()["categories"].values()))
    for path in paths:
        try:
            rows = _read(path)
        except (OSError, UnicodeDecodeError, csv.Error, ValueError) as error:
            raise CommandError(f"Cannot read {path} as a UTF-8 CSV file: {error}")
        for number, row in enumerate(rows, start=2):
            clean, errors, notes = validate_checker_row(row, categories)
            where = f"{path} line {number}"
            key = dedupe_key(clean["brand"], clean["name"], clean["variant"])
            if key in seen:
                notes.append(f"same brand + name + variant as {seen[key]}; the later row wins")
            seen[key] = where
            problems += [f"{where}: {e}" for e in errors]
            warnings += [f"{where} ({clean['brand']} {clean['name']}): {n}" for n in notes]
            clean_rows.append((key, clean))
    if problems:
        for problem in problems:
            stderr and stderr.write(problem)
        raise CommandError(f"{len(problems)} problem(s); nothing was imported.")
    rows_by_key = {}
    for key, clean in clean_rows:       # dedupe: the later row wins, keeping every alias of both
        if key in rows_by_key:
            clean["aliases"] = list(dict.fromkeys(rows_by_key[key]["aliases"] + clean["aliases"]))[:20]
        rows_by_key[key] = clean
    kb = service.knowledge()
    unknown = Counter()
    listed = recognised = 0
    for clean in rows_by_key.values():
        if clean["inci_raw"]:
            profile = match_label(clean["inci_raw"], kb)
            listed += len(profile["items"])
            recognised += len(profile["items"]) - len(profile["unknown"])
            for name in profile["unknown"]:
                unknown[name.strip().lower()] += 1
    with_list = sum(1 for clean in rows_by_key.values() if clean["inci_raw"])
    flagged = sum(1 for w in warnings if "whitening/beauty cream" in w)
    counts = (f"{with_list} with a list, {len(rows_by_key) - with_list} without ({flagged} flagged whitening/beauty), "
              f"{recognised} of {listed} listed names recognised, {len(unknown)} unknown name(s)")
    for warning in warnings:
        stdout and stdout.write(f"warning: {warning}")
    if dry_run:
        return f"{len(rows_by_key)} product(s) are valid: {counts}. Dry run: nothing was imported."
    created = updated = 0
    kept = []
    with transaction.atomic():
        existing = {p.dedupe_key: p for p in Product.objects.filter(dedupe_key__in=list(rows_by_key))}
        for key, clean in rows_by_key.items():
            product = existing.get(key) or Product(is_recommendable=False, note="", ingredient_key="")
            if product.pk and (product.is_recommendable or product.is_demo or product.ingredient_key):
                # Sprint 9 review: a curated routine product or a demo row is never overwritten by a CSV row.
                kept.append(str(product))
                continue
            created += product.pk is None
            updated += product.pk is not None
            for field, value in clean.items():
                setattr(product, "category_id" if field == "category" else field, value)
            product.is_recommendable = False if product.pk is None else product.is_recommendable
            product.save()
    clear_all_caches()
    if report_path:
        _write_report(report_path, unknown, [w for w in warnings if "whitening/beauty cream" in w])
    for name in kept:
        stdout and stdout.write(f"kept: {name} is a curated or demo product; the CSV row was not imported")
    kept_text = f", {len(kept)} curated kept as they are" if kept else ""
    return f"Imported {len(rows_by_key) - len(kept)} product(s): {created} new, {updated} updated{kept_text}; {counts}."


def _write_report(path, unknown, no_list):
    lines = ["# Unknown ingredient names (IC-5)", "",
             "Written by `import_products` from the product CSV files. Add the real ones to `app/skin/ingredient_data/` "
             "(as an ingredient or an alias) in a content migration; ignore typos and marketing words.", "",
             "| Name as printed | Products |", "|---|---|"]
    lines += [f"| {name.replace('|', '/')} | {count} |" for name, count in unknown.most_common()]
    lines += ["", "## Whitening or beauty creams with no ingredient list", ""]
    lines += [f"- {line}" for line in no_list] or ["- none"]
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
