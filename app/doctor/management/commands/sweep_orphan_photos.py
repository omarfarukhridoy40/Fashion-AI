"""
HD-8 (Sprint 7), carried over from Sprint 6 (GR-2 review M8): remove booking and glow photo files that no row points to.

A photo's file is deleted after its row (doctor/apps.py, growth/apps.py), but a storage error there is only logged, and an upload
whose transaction rolls back leaves its file. These are skin photos (health data), so nothing may stay behind. Run it daily with
doctor_reminders. Files younger than --min-age-hours are left alone: an upload in progress writes its file before its row.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

PHOTO_FOLDERS = ("booking-photos", "glow-photos")


def _walk(storage, folder):
    try:
        dirs, files = storage.listdir(folder)
    except FileNotFoundError:
        return
    for name in files:
        yield f"{folder}/{name}"
    for sub in dirs:
        yield from _walk(storage, f"{folder}/{sub}")


class Command(BaseCommand):
    help = "Delete booking and glow photo files that no database row points to (older than an hour)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Count them, delete nothing.")
        parser.add_argument("--min-age-hours", type=float, default=1.0)

    def handle(self, *args, **options):
        from doctor.models import BookingPhoto, private_storage
        from growth.models import GlowPhoto

        storage = private_storage()
        known = set(BookingPhoto.objects.values_list("image", flat=True)) | set(GlowPhoto.objects.values_list("image", flat=True))
        cutoff = timezone.now() - timedelta(hours=options["min_age_hours"])
        orphans = []
        for folder in PHOTO_FOLDERS:
            for name in _walk(storage, folder):
                if name in known:
                    continue
                try:
                    if storage.get_modified_time(name) > cutoff:
                        continue
                except (NotImplementedError, OSError):
                    continue          # can't tell its age: leave it
                orphans.append(name)
        if options["dry_run"]:
            # Counts only: the paths carry booking and challenge ids.
            self.stdout.write(f"{len(orphans)} orphan photo file(s) found; nothing deleted (dry run).")
            return
        removed = 0
        for name in orphans:
            try:
                storage.delete(name)
                removed += 1
            except Exception:              # one bad file must not stop the rest; it is retried next run
                self.stderr.write("Could not delete one orphan photo file; it will be retried next run.")
        self.stdout.write(f"{removed} of {len(orphans)} orphan photo file(s) deleted.")
