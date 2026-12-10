"""L-4: import catalogue rows from a CSV file, all or nothing (validation in skin/catalogue.py)."""

import csv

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
        parser.add_argument("path")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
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

        known = set(Ingredient.objects.values_list("key", flat=True)) | {"spf"}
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
