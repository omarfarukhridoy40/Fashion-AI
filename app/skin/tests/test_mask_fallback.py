"""
E-11: the mask fallback is a data flag (FaceMask.is_fallback), not a hard-coded
mask name. If no flagged mask is usable, the first safe_level="all" mask the user
may use is returned instead.
"""

from io import StringIO

from django.core.management import call_command

from skin.content_sync import clear_content_cache
from skin.masks import get_mask_recommendations
from skin.models import FaceMask

from .helpers import SeededTestCase

ALOE = "Aloe Vera and Cucumber Calm Mask"
SENSITIZED = [{"state": "Sensitized"}]


class MaskFallbackTest(SeededTestCase):
    def _fallback(self, skin_type="Oily", concerns=("dark_circles",), states=SENSITIZED):
        clear_content_cache()
        # A concern no mask treats forces the fallback path.
        return [m["name"] for m in get_mask_recommendations(skin_type, list(concerns), states)]

    def test_seed_flags_exactly_one_fallback(self):
        self.assertEqual(list(FaceMask.objects.filter(is_fallback=True).values_list("name", flat=True)), [ALOE])

    def test_fallback_follows_the_flag_not_the_name(self):
        FaceMask.objects.filter(name=ALOE).update(name="Renamed Calm Mask")
        self.assertEqual(self._fallback(), ["Renamed Calm Mask"])

    def test_flag_can_move_to_another_safe_mask(self):
        other = FaceMask.objects.filter(safe_level="all", is_active=True).exclude(name=ALOE).first()
        self.assertIsNotNone(other)
        FaceMask.objects.update(is_fallback=False)
        other.for_types = "Oily,Combination,Normal,Dry"
        other.avoid_if = ""
        other.is_fallback = True
        other.save()
        self.assertEqual(self._fallback(), [other.name])

    def test_no_flag_uses_first_usable_safe_mask(self):
        FaceMask.objects.update(is_fallback=False)
        names = self._fallback()
        self.assertEqual(len(names), 1)
        mask = FaceMask.objects.get(name=names[0])
        self.assertEqual(mask.safe_level, "all")

    def test_flagged_mask_the_user_must_avoid_is_skipped(self):
        FaceMask.objects.filter(name=ALOE).update(avoid_if="Sensitized")
        names = self._fallback()
        self.assertNotIn(ALOE, names)
        self.assertEqual(FaceMask.objects.get(name=names[0]).safe_level, "all")

    def test_flagged_normal_only_mask_is_not_shown_to_sensitized_user(self):
        FaceMask.objects.update(is_fallback=False)
        normal_only = FaceMask.objects.filter(safe_level="normal_only").first()
        FaceMask.objects.filter(pk=normal_only.pk).update(is_fallback=True, for_types="Oily,Combination,Normal,Dry", avoid_if="")
        self.assertNotIn(normal_only.name, self._fallback())

    def test_no_usable_mask_returns_nothing(self):
        FaceMask.objects.filter(safe_level="all").update(for_types="Dry")
        self.assertEqual(self._fallback(skin_type="Oily"), [])


class MaskFallbackUpdateTest(SeededTestCase):
    """--update must not overwrite an admin's choice of fallback mask."""

    def test_update_keeps_admin_moved_flag(self):
        other = FaceMask.objects.exclude(name=ALOE).first()
        FaceMask.objects.update(is_fallback=False)
        FaceMask.objects.filter(pk=other.pk).update(is_fallback=True)
        call_command("load_initial_data", "--update", stdout=StringIO())
        self.assertEqual(list(FaceMask.objects.filter(is_fallback=True).values_list("name", flat=True)), [other.name])
