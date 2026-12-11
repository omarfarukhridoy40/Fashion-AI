"""
HD-8 (Sprint 7) bug bash, carried over from Sprint 6 (GR-2 review M8, whole-sprint security review): a photo file whose row is gone
(its delete failed and was only logged, or its upload rolled back) stayed in private storage for ever. These are skin photos: health
data that delete-my-data promised to remove. `sweep_orphan_photos` removes every booking or glow photo file no row points to, once it
is an hour old (an upload still in progress has its file before its row).
"""

import io
import os
import time

from django.core.files.base import ContentFile
from django.core.files.storage import storages
from django.core.management import call_command
from django.test import TestCase, override_settings

from doctor.models import BookingPhoto
from doctor.tests.helpers import make_doctor, make_slot, make_user
from doctor.tests.test_dr2 import STORAGES
from doctor import services


@override_settings(STORAGES=STORAGES, BKASH_NUMBER="01700000000")
class SweepOrphanPhotosTest(TestCase):
    def setUp(self):
        self.storage = storages["private"]
        doctor = make_doctor(760)
        with self.captureOnCommitCallbacks(execute=True):
            booking, _ = services.create_booking(make_user(761), doctor, make_slot(doctor, hours=48).pk, consent=True)
        self.kept = BookingPhoto.objects.create(booking=booking, image=ContentFile(b"jpeg", name="a.jpg"))
        self.orphans = [self.storage.save("booking-photos/999/orphan.jpg", ContentFile(b"x")),
                        self.storage.save("glow-photos/999/orphan.jpg", ContentFile(b"x"))]
        self.fresh = self.storage.save("booking-photos/998/uploading.jpg", ContentFile(b"x"))
        self.other = self.storage.save("elsewhere/keep.jpg", ContentFile(b"x"))
        hour_ago = time.time() - 2 * 3600
        for name in [self.kept.image.name, *self.orphans, self.other]:
            os.utime(self.storage.path(name), (hour_ago, hour_ago))

    def tearDown(self):
        for name in [self.kept.image.name, *self.orphans, self.fresh, self.other]:
            if self.storage.exists(name):
                self.storage.delete(name)

    def sweep(self, *args):
        out = io.StringIO()
        call_command("sweep_orphan_photos", *args, stdout=out)
        return out.getvalue()

    def test_dry_run_lists_and_keeps(self):
        output = self.sweep("--dry-run")
        self.assertIn("2 orphan photo file(s)", output)
        self.assertNotIn("999", output)            # no paths printed (they are keyed by booking/challenge ids)
        for name in self.orphans:
            self.assertTrue(self.storage.exists(name))

    def test_removes_only_old_orphans(self):
        self.sweep()
        for name in self.orphans:
            self.assertFalse(self.storage.exists(name))
        self.assertTrue(self.storage.exists(self.kept.image.name))     # its row exists
        self.assertTrue(self.storage.exists(self.fresh))               # younger than an hour: an upload in progress
        self.assertTrue(self.storage.exists(self.other))               # not a photo folder
