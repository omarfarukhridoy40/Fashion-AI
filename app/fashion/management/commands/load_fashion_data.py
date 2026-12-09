from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import transaction

from fashion.content import load_content
from fashion.migrations import _content_fa2 as latest_content


class Command(BaseCommand):
    help = "FA-2: reload the Fashion content tables (palettes, shape advice) from the latest frozen content module."

    def handle(self, *args, **options):
        with transaction.atomic():
            load_content(lambda name: apps.get_model("fashion", name), latest_content)
        self.stdout.write(self.style.SUCCESS(f"Fashion content loaded: {len(latest_content.PALETTES)} palettes, "
                                             f"{len(latest_content.SHAPE_ADVICE)} shape tips."))
