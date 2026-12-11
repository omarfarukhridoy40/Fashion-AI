"""
L-4: import catalogue rows from a CSV file, all or nothing (validation in skin/catalogue.py).
IC-5: a file with brand and ingredients columns is a product-ingredient file for the checker (skin/ingredients/
importer.py): rows are deduped on brand + name + variant, imported products are never routine suggestions, and the
names we don't know are written to docs/review/unknown-ingredients.md.
"""

import csv
import glob
import os

from django.conf import settings

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from skin.catalogue import validate_row
from skin.models import Ingredient, Product

COLUMNS = ("name", "shop", "url", "price_bdt", "ingredient_keys", "pregnancy_safe", "skin_types",
           "sensitivity_safe", "budget_tier", "note", "active", "demo")
MAX_ROWS = 5000


class Command(BaseCommand):
    help = ("Import products from a CSV file with the columns " + ", ".join(COLUMNS) + ". Rows are matched on their url "
            "(updated if it exists). One bad row stops the whole import; --dry-run only checks.")

    def add_arguments(self, parser):
        parser.add_argument("path", nargs="+", help="One or more CSV files (a glob like docs/data/*.csv works too).")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--report", default=None, help="Where to write the unknown-ingredient list (checker files).")

    def handle(self, *args, **options):
        paths = []
        for pattern in options["path"]:
            paths += sorted(glob.glob(pattern)) or [pattern]
        if any(_is_checker(path) for path in paths):
            from skin.product_import import import_checker_files
            report = options["report"] or os.path.join(os.path.dirname(settings.BASE_DIR), "docs", "review", "unknown-ingredients.md")
            summary = import_checker_files(paths, dry_run=options["dry_run"], report_path=report, stdout=self.stdout, stderr=self.stderr)
            self.stdout.write(self.style.SUCCESS(summary))
            return
        if len(paths) != 1:
            raise CommandError("Catalogue (L-4) files are imported one at a time.")
        options["path"] = paths[0]
        try:
            with open(options["path"], encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                missing = [c for c in ("name", "shop", "url", "price_bdt", "ingredient_keys") if c not in (reader.fieldnames or [])]
                if missing:
                    raise CommandError(f"Missing columns: {', '.join(missing)}")
                rows = []
                for row in reader:
                    rows.append(row)
                    if len(rows) > MAX_ROWS:
                        raise CommandError(f"More than {MAX_ROWS} rows; split the file.")
        except (OSError, UnicodeDecodeError, csv.Error) as error:     # review M5: Excel ANSI files, huge fields
            raise CommandError(f"Cannot read {options['path']} as a UTF-8 CSV file: {error}")

        known = set(Ingredient.objects.filter(is_routine=True).values_list("key", flat=True)) | {"spf"}
        clean_rows, problems, seen = [], [], set()
        for number, row in enumerate(rows, start=2):        # line 1 is the header
            clean, errors = validate_row(row, known)
            link = clean["buy_link"].rstrip("/")
            if link in seen:
                errors.append("url: repeated in this file")
            elif clean["buy_link"] and Product.objects.filter(buy_link=clean["buy_link"]).count() > 1:
                errors.append("url: more than one existing product has this link; fix them in admin first")
            seen.add(link)
            problems.extend(f"line {number}: {error}" for error in errors)
            clean_rows.append(clean)
        if problems:
            for problem in problems:
                self.stderr.write(problem)
            raise CommandError(f"{len(problems)} problem(s); nothing was imported.")
        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(f"{len(clean_rows)} row(s) are valid. Dry run: nothing was imported."))
            return

        created = updated = 0
        with transaction.atomic():
            for clean in clean_rows:
                link = clean.pop("buy_link")
                _, was_created = Product.objects.update_or_create(buy_link=link, defaults=clean)
                created += was_created
                updated += not was_created
        self.stdout.write(self.style.SUCCESS(f"Imported {len(clean_rows)} row(s): {created} new, {updated} updated."))


def _is_checker(path):
    from skin.ingredients.importer import is_checker_file
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            return is_checker_file(next(csv.reader(handle), []))
    except (OSError, UnicodeDecodeError, csv.Error):
        return False
