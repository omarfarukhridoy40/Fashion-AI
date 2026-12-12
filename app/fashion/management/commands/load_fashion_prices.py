from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from fashion.price_data import CURRENT_PRICES, CURRENT_SHOPS, load_all


class Command(BaseCommand):
    help = ("FA-13: import the fashion price rows (item + gender + tier, updated in place; rows the CSV drops go inactive) "
            "and merge the research shops by name (sources kept). Idempotent. Defaults: the dated copies in app/fashion/data/ "
            "of docs/data/fashion/ (the source of truth).")

    def add_arguments(self, parser):
        parser.add_argument("--prices", default=CURRENT_PRICES, help="Path to the item prices CSV")
        parser.add_argument("--shops", default=CURRENT_SHOPS, help="Path to the shops CSV")

    def handle(self, *args, **options):
        try:
            with transaction.atomic():
                shops, prices = load_all(lambda name: apps.get_model("fashion", name), options["prices"], options["shops"])
        except (OSError, ValueError) as error:
            raise CommandError(str(error)) from error
        for kind, counts in (("price", prices), ("shop", shops)):
            for line, row_key, reason in counts["errors"]:
                self.stderr.write(f"Rejected {kind} row on line {line} ({row_key}): {reason}")
        self.stdout.write(self.style.SUCCESS(
            f"Fashion prices: {prices['created']} created, {prices['updated']} updated, {prices['unchanged']} unchanged, "
            f"{prices['deactivated']} made inactive, {prices['rejected']} rejected. "
            f"Shops: {shops['merged']} merged, {shops['added']} added, {shops['sources_added']} sources added, {shops['rejected']} rejected."))
