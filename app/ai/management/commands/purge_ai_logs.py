"""AI-0 review M5: keep the AI call log for 90 days (the budget needs the month, the limit the day)."""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from ai.models import AICallLog

RETENTION_DAYS = 90


class Command(BaseCommand):
    help = "Delete AI call log rows older than 90 days."

    def handle(self, *args, **options):
        deleted, _ = AICallLog.objects.filter(created_at__lt=timezone.now() - timedelta(days=RETENTION_DAYS)).delete()
        self.stdout.write(f"Deleted {deleted} AI call log row(s) older than {RETENTION_DAYS} days.")
