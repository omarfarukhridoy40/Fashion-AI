from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import transaction

from fashion.content import _bump, load_capsule_content, load_content, load_shoe_content, load_suit_content
from fashion.migrations import _content_fa2 as latest_content
from fashion.migrations import _content_fa9 as latest_capsule_content
from fashion.migrations import _content_fa10 as latest_suit_content
from fashion.migrations import _content_fa11 as latest_shoe_content
from fashion.migrations import _content_s8_10 as latest_shop_checks
from fashion.price_data import load_all as load_prices_and_shops


def _live_model(name):
    return apps.get_model("fashion", name)


class Command(BaseCommand):
    help = "Reload the Fashion content tables (FA-2 palettes and shape advice, FA-9 capsule items, the missing FA-9 shops) from the latest frozen modules, then the FA-13 shops and prices."

    def handle(self, *args, **options):
        with transaction.atomic():
            load_content(_live_model, latest_content)
            load_capsule_content(_live_model, latest_capsule_content)
            load_suit_content(_live_model, latest_suit_content)
            load_shoe_content(_live_model, latest_shoe_content)   # after the shops: it corrects them
            for key, changes in latest_shop_checks.SHOP_UPDATES.items():   # S8-10: later shop re-checks win
                _live_model("Shop").objects.filter(key=key).update(**changes)
            # FA-13: merge the research shops and prices (the shops are kept since the Sprint 10 django review D1).
            shop_counts, price_counts = load_prices_and_shops(_live_model)
            _bump()
        self.stdout.write(self.style.SUCCESS(f"Fashion content loaded: {len(latest_content.PALETTES)} palettes, "
                                             f"{len(latest_content.SHAPE_ADVICE)} shape tips, "
                                             f"{len(latest_capsule_content.CAPSULE_ITEMS)} capsule items, "
                                             f"{len(latest_capsule_content.SHOPS)} shops, "
                                             f"{len(latest_suit_content.SUIT_OPTIONS)} suit options, "
                                             f"{len(latest_shoe_content.SHOE_TYPES)} shoe types, "
                                             f"{shop_counts['added']} research shops added, "
                                             f"{price_counts['created'] + price_counts['updated'] + price_counts['unchanged']} prices."))
