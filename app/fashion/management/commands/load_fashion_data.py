from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import transaction

from fashion.content import load_capsule_content, load_content
from fashion.migrations import _content_fa2 as latest_content
from fashion.migrations import _content_fa9 as latest_capsule_content


def _live_model(name):
    return apps.get_model("fashion", name)


class Command(BaseCommand):
    help = "Reload the Fashion content tables (FA-2 palettes and shape advice, FA-9 capsule items and shops) from the latest frozen modules."

    def handle(self, *args, **options):
        with transaction.atomic():
            load_content(_live_model, latest_content)
            load_capsule_content(_live_model, latest_capsule_content)
        self.stdout.write(self.style.SUCCESS(f"Fashion content loaded: {len(latest_content.PALETTES)} palettes, "
                                             f"{len(latest_content.SHAPE_ADVICE)} shape tips, "
                                             f"{len(latest_capsule_content.CAPSULE_ITEMS)} capsule items, "
                                             f"{len(latest_capsule_content.SHOPS)} shops."))
