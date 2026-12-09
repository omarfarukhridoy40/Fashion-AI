"""
S-5 (D-6, decision 3): delete anonymous skin profiles older than N days (default 90).

Anonymous profiles (no linked account) hold questionnaire answers, including
free text and the pregnancy answer. They are kept only as long as the session
might come back to them. "Older than" counts from the last update, so a visitor
who re-analysed recently keeps their row.

Run it once a day. On Render, a cron job service with the command
`cd app && python manage.py purge_anonymous_profiles` and the schedule
`0 3 * * *` does this (see render.yaml and docs/reports/sprint-2.md).
"""

from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from skin.models import UserSkinProfile

DEFAULT_DAYS = 90


class Command(BaseCommand):
    help = "Delete anonymous skin profiles (no linked account) not updated for --days days (default 90)."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=DEFAULT_DAYS, help="Age in days after which an anonymous profile is deleted.")
        parser.add_argument("--dry-run", action="store_true", help="Count the profiles that would be deleted, without deleting.")

    def handle(self, *args, **options):
        days = options["days"]
        if days < 1:
            raise CommandError("--days must be at least 1.")
        cutoff = timezone.now() - timedelta(days=days)
        stale = UserSkinProfile.objects.filter(linked_user__isnull=True, updated_at__lt=cutoff)
        if options["dry_run"]:
            self.stdout.write(f"Would delete {stale.count()} anonymous profile(s) not updated since {cutoff:%Y-%m-%d}.")
            return
        deleted, _ = stale.delete()
        self.stdout.write(f"Deleted {deleted} anonymous profile(s) not updated since {cutoff:%Y-%m-%d}.")
