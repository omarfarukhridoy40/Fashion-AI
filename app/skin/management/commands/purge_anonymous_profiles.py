"""
S-5 (D-6, decision 3): delete anonymous skin profiles older than N days (default 90).

S8-7 (owner decision 7): deleting one keeps its structured answers and results without
identity (skin.anonymise, through the pre_delete signal in skin.apps) when its consent said so.

DF-1: logged-out camera scans (no account) older than N days go the same way, by their own date;
a scan whose consent named it keeps its numbers without identity.

Anonymous profiles (no linked account) hold questionnaire answers, including
free text and the pregnancy answer. They are kept only as long as the session
might come back to them. "Older than" counts from the last update, so a visitor
who re-analysed recently keeps their row.

Scheduling: render.yaml runs it on every start of the web service (free
instances restart after idling). For a fixed daily run, uncomment the cron job
in render.yaml (a paid Render service), or run this command from any daily
scheduler with the production environment variables.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from skin.anonymise import KEEP_CONSENT_VERSIONS, SCAN_KEEP_CONSENT_VERSIONS
from skin.models import CameraScan, UserSkinProfile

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
        scans = CameraScan.objects.filter(user__isnull=True, created_at__lt=cutoff)
        if options["dry_run"]:
            self.stdout.write(f"Would delete {stale.count()} anonymous profile(s) not updated since {cutoff:%Y-%m-%d} "
                              f"and {scans.count()} anonymous camera scan(s) from before then.")
            return
        kept = stale.filter(consent_version__in=KEEP_CONSENT_VERSIONS, consent_given_at__isnull=False).count()
        deleted, _ = stale.delete()
        self.stdout.write(f"Deleted {deleted} anonymous profile(s) not updated since {cutoff:%Y-%m-%d}; "
                          f"{kept} kept as anonymised answers.")
        kept_scans = scans.filter(consent_version__in=SCAN_KEEP_CONSENT_VERSIONS).count()
        deleted_scans, _ = scans.delete()
        self.stdout.write(f"Deleted {deleted_scans} anonymous camera scan(s); {kept_scans} kept as anonymised numbers.")
