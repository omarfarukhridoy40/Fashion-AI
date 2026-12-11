"""
HD-4 (Sprint 7): pip-audit found known vulnerabilities in the pinned Pillow and Django REST framework.
- Pillow < 13.0.0: memory corruption and decompression bombs from crafted images (people upload photos here).
- DRF < 3.18.2: unauthenticated memory exhaustion through a charset codec (CVE-2026-114136), a quadratic Accept header
  (CVE-2026-114138), and admin token deletion that silently keeps the token working (CVE-2026-114137).
CI's `audit` job runs pip-audit on every push; this test keeps the floor in the code, where the gate sees it.
"""

import PIL
import rest_framework
from django.test import SimpleTestCase


def version(text):
    return tuple(int(part) for part in text.split(".")[:3] if part.isdigit())


class PatchedDependencyTest(SimpleTestCase):
    def test_pillow_is_patched(self):
        self.assertGreaterEqual(version(PIL.__version__), (13, 0, 0))

    def test_rest_framework_is_patched(self):
        self.assertGreaterEqual(version(rest_framework.VERSION), (3, 18, 2))
