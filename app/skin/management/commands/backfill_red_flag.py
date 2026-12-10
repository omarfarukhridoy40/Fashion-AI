"""
DR-5 review M1: set UserSkinProfile.red_flag for profiles saved before DR-5 (or after a
red-flag keyword content change) by regenerating each consented profile's result.
Run once after deploying DR-5, and after any red-flag keyword data migration:
    python manage.py backfill_red_flag
"""

from django.core.management.base import BaseCommand

from skin.models import UserSkinProfile
from skin.views import _regenerate_result


class Command(BaseCommand):
    help = "Recompute the stored red-flag badge flag from each consented profile's saved answers."

    def handle(self, *args, **options):
        checked = updated = 0
        for profile in UserSkinProfile.objects.exclude(raw_input={}).iterator():
            result = _regenerate_result(profile)      # None without consent or valid answers: left as is
            if result is None:
                continue
            checked += 1
            flag = bool(result.get("red_flag"))
            if flag != profile.red_flag:
                UserSkinProfile.objects.filter(pk=profile.pk).update(red_flag=flag)
                updated += 1
        self.stdout.write(f"checked: {checked}; updated: {updated}")
