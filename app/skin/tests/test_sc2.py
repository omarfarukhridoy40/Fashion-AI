"""
SC-2: label scan. The photo is read in the browser (Tesseract.js, English first) and never leaves the device: the page has no
file field that is submitted, the server refuses any file, and only the (editable) text is posted. Fewer than MIN_KNOWN known
ingredients: no answer, a calm "steadier photo" note and the text kept for editing. Otherwise the SC-1 card. Written first.
"""

import base64
import hashlib
import io
import shutil
import tarfile
import tempfile
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.test import SimpleTestCase
from django.urls import reverse

from core import csp
from skin import scan_assets
from skin.management.commands import fetch_tesseract
from skin.scan import MIN_KNOWN
from skin.tests.helpers import SeededTestCase

FIVE_KNOWN = "Aqua, Glycerin, Niacinamide, Zinc PCA, Panthenol"
THREE_KNOWN = "Aqua, Glycerin, Blorb, Xyzzy, Niacinamide"


class ScanPageTest(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def post(self, **data):
        """As the page's form posts: urlencoded (the test client's default is multipart, which the view refuses)."""
        return self.client.post(reverse("label_scan"), urlencode(data), content_type="application/x-www-form-urlencoded")

    def test_the_page_never_submits_a_photo(self):
        page = self.client.get(reverse("label_scan"))
        self.assertEqual(page.status_code, 200)
        html = page.content.decode()
        self.assertIn('capture="environment"', html)
        self.assertNotIn("multipart/form-data", html)
        start = html.index('data-testid="scan-photo"')
        tag = html[html.rindex("<input", 0, start):html.index(">", start)]
        self.assertNotIn("name=", tag)                      # an unnamed input is never part of a form submission
        self.assertIn('data-testid="scan-text"', html)
        self.assertIn("never leaves", html)

    def test_the_tesseract_paths_are_on_the_page_for_the_script(self):
        html = self.client.get(reverse("label_scan")).content.decode()
        for url in scan_assets.asset_urls().values():
            self.assertIn(url, html)
        self.assertIn("skin/scan.js", html)

    def test_a_posted_file_is_refused_and_not_read(self):
        photo = SimpleUploadedFile("label.jpg", b"\xff\xd8\xff fake", content_type="image/jpeg")
        response = self.client.post(reverse("label_scan"), {"inci": FIVE_KNOWN, "photo": photo})
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("answer", response.context or {})

    def test_too_few_known_ingredients_asks_for_a_steadier_photo_and_keeps_the_text(self):
        response = self.post(inci=THREE_KNOWN)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("answer", response.context)
        self.assertContains(response, 'data-testid="scan-retake"')
        self.assertContains(response, "Blorb")
        self.assertEqual(response.context["known"], 3)

    def test_enough_known_ingredients_gives_the_answer_card(self):
        response = self.post(inci=FIVE_KNOWN)
        self.assertGreaterEqual(MIN_KNOWN, 5)
        self.assertEqual(response.context["known"], 5)
        self.assertIn("answer", response.context)
        self.assertContains(response, 'data-testid="answer-card"')
        self.assertNotContains(response, 'data-testid="scan-retake"')
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_empty_text_is_an_error_not_a_check(self):
        response = self.post(inci="  ")
        self.assertNotIn("answer", response.context)
        self.assertContains(response, 'role="alert"')

    def test_the_paste_and_search_pages_link_to_the_scan(self):
        for name in ("ingredient_paste", "ingredient_search"):
            self.assertContains(self.client.get(reverse(name)), reverse("label_scan"))


class ScanCspTest(SimpleTestCase):
    def test_workers_and_wasm_are_allowed(self):
        policy = csp.build_policy()
        self.assertIn("worker-src 'self' blob:", policy)
        self.assertIn("'wasm-unsafe-eval'", policy)

    def test_the_cdn_only_while_tesseract_is_not_self_hosted(self):
        with mock.patch.object(scan_assets, "self_hosted", return_value=False), \
                mock.patch("skin.camera_assets.self_hosted", return_value=True):
            policy = csp.build_policy()
        script_src = policy.split("script-src")[1].split(";")[0]
        connect_src = policy.split("connect-src")[1].split(";")[0]
        for source in scan_assets.SCRIPT_SOURCES:
            self.assertIn(source, script_src)
        for source in scan_assets.CONNECT_SOURCES:
            self.assertIn(source, connect_src)
        self.assertNotIn("https://cdn.jsdelivr.net ", script_src + " ")     # never the whole origin
        self.assertNotIn("eng@", script_src)
        with mock.patch.object(scan_assets, "self_hosted", return_value=True), \
                mock.patch("skin.camera_assets.self_hosted", return_value=True):
            policy = csp.build_policy()
        self.assertNotIn("jsdelivr", policy)

    def test_asset_urls_cdn_or_self_hosted(self):
        scan_assets.asset_urls.cache_clear()
        self.addCleanup(scan_assets.asset_urls.cache_clear)
        with mock.patch.object(scan_assets, "self_hosted", return_value=False):
            self.assertEqual(scan_assets.asset_urls(), scan_assets.CDN)
        scan_assets.asset_urls.cache_clear()
        with mock.patch.object(scan_assets, "self_hosted", return_value=True):
            urls = scan_assets.asset_urls()
        self.assertTrue(all(url.startswith("/") for url in urls.values()), urls)
        self.assertIn(scan_assets.TESS_VERSION, urls["worker"])


def _tgz(files):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def _sri(data):
    return base64.b64encode(hashlib.sha512(data).digest()).decode()


class FetchTesseractTest(SimpleTestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.main = _tgz({"package/dist/tesseract.min.js": b"main\n//# sourceMappingURL=tesseract.min.js.map",
                          "package/dist/worker.min.js": b"worker", "package/src/index.js": b"no"})
        self.core = _tgz({"package/tesseract-core-lstm.wasm.js": b"lstm", "package/tesseract-core-simd-lstm.wasm.js": b"simd",
                          "package/tesseract-core.wasm.js": b"not shipped"})
        self.lang = _tgz({"package/4.0.0_best_int/eng.traineddata.gz": b"eng", "package/4.0.0/eng.traineddata.gz": b"big"})
        self.urls = {scan_assets.PACKAGES["main"]["url"]: self.main, scan_assets.PACKAGES["core"]["url"]: self.core,
                     scan_assets.PACKAGES["lang"]["url"]: self.lang}
        self.folder = self.tmp / "tesseract" / scan_assets.TESS_VERSION

    def _run(self, shas=None, **options):
        shas = shas or {"main": _sri(self.main), "core": _sri(self.core), "lang": _sri(self.lang)}
        packages = {name: dict(spec, sha512=shas[name]) for name, spec in scan_assets.PACKAGES.items()}
        with mock.patch.object(scan_assets, "vendor_dir", return_value=self.folder), \
                mock.patch.object(scan_assets, "PACKAGES", packages), \
                mock.patch.object(fetch_tesseract, "_download", side_effect=lambda url: self.urls[url]):
            call_command("fetch_tesseract", stdout=io.StringIO(), stderr=io.StringIO(), **options)

    def test_only_the_needed_files_are_written_without_source_maps(self):
        self._run(strict=True)
        written = sorted(p.relative_to(self.folder).as_posix() for p in self.folder.rglob("*") if p.is_file())
        self.assertEqual(written, ["core/tesseract-core-lstm.wasm.js", "core/tesseract-core-simd-lstm.wasm.js",
                                   "lang/eng.traineddata.gz", "tesseract.min.js", "worker.min.js"])
        self.assertNotIn(b"sourceMappingURL", (self.folder / "tesseract.min.js").read_bytes())

    def test_a_checksum_mismatch_writes_nothing(self):
        with self.assertRaises(CommandError):
            self._run(shas={"main": _sri(self.main), "core": _sri(b"other"), "lang": _sri(self.lang)}, strict=True)
        self.assertFalse(self.folder.exists())

    def test_without_strict_a_failure_is_a_warning(self):
        self._run(shas={"main": _sri(b"x"), "core": _sri(self.core), "lang": _sri(self.lang)})
        self.assertFalse(self.folder.exists())

    def test_an_oversized_member_is_refused(self):
        with mock.patch.object(fetch_tesseract, "MAX_FILE_BYTES", 3):
            with self.assertRaises(CommandError):
                self._run(strict=True)
        self.assertFalse(self.folder.exists())

    def test_a_second_fetch_replaces_the_folder(self):
        self._run(strict=True)
        self._run(strict=True, force=True)
        self.assertTrue((self.folder / "worker.min.js").is_file())
        self.assertFalse(self.folder.with_name(self.folder.name + ".old").exists())

    def test_only_https(self):
        with self.assertRaises(ValueError):
            fetch_tesseract._download("http://registry.npmjs.org/x.tgz")

    def test_the_pinned_integrity_matches_the_npm_registry(self):
        # Checked with `npm view <package>@<version> dist.integrity` on 2026-12-13.
        expected = {"main": "lzVl/Ar3P3zhpUT31NjqeCo1f+D5+YfpZ5J62eo2S14QNVOmHBTtbchHm/YAbOOOzCegFnKf4B3Qih9LuldcYQ==",
                    "core": "KX3bYSU5iGcO1XJa+QGPbi+Zjo2qq6eBhNjSGR5E5q0JtzkoipJKOUQD7ph8kFyteCEfEQ0maWLu8MCXtvX5uQ==",
                    "lang": "mbTumm6KQPUHyzTPQaF3ObXYnx0SqqfV2nabqFVQBwD6Kl7PhGSLSzOlfFTWy0P3BjghaSKA2W9GB19Jk+ZcTg=="}
        self.assertEqual({name: spec["sha512"] for name, spec in scan_assets.PACKAGES.items()}, expected)
