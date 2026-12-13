"""ARC-3: static CSS/JS (no inline script), PWA manifest + service worker, self-hosted MediaPipe, CSP."""

import base64
import hashlib
import io
import re
import tarfile
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings

from core import csp
from skin import camera_assets
from skin.management.commands import fetch_mediapipe

TEMPLATES = Path(settings.BASE_DIR) / "templates"


class NoInlineScriptTest(SimpleTestCase):
    def test_templates_have_no_inline_script_or_handlers(self):
        for path in TEMPLATES.rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"<script(?![^>]*\ssrc=)[^>]*>", f"inline <script> in {path.name}")
            self.assertNotRegex(text, r"\son[a-z]+\s*=\s*[\"']", f"inline event handler in {path.name}")
            self.assertNotIn("<style>", text, f"inline <style> in {path.name}")

    def test_linked_static_files_exist(self):
        for path in TEMPLATES.rglob("*.html"):
            for name in re.findall(r"{% static '([^']+)' %}", path.read_text(encoding="utf-8")):
                self.assertTrue((Path(settings.BASE_DIR) / "static" / name).is_file(), f"{path.name}: missing static/{name}")


class ContentSecurityPolicyTest(TestCase):
    def test_pages_get_an_enforced_policy_without_inline_script(self):
        policy = self.client.get("/skin/").headers["Content-Security-Policy"]
        script_src = re.search(r"script-src ([^;]+)", policy).group(1)
        self.assertNotIn("'unsafe-inline'", script_src)
        self.assertNotIn("'unsafe-eval'", script_src.replace("'wasm-unsafe-eval'", ""))
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertIn("object-src 'none'", policy)

    def test_admin_is_left_out(self):
        self.assertNotIn("Content-Security-Policy", self.client.get("/admin/login/").headers)

    @override_settings(CSP_MODE="report")
    def test_report_only_mode(self):
        headers = self.client.get("/").headers
        self.assertIn("Content-Security-Policy-Report-Only", headers)
        self.assertNotIn("Content-Security-Policy", headers)

    def test_cdn_only_allowed_while_mediapipe_is_not_self_hosted(self):
        with mock.patch.object(camera_assets, "self_hosted", return_value=False):
            self.assertIn("https://cdn.jsdelivr.net", csp.build_policy())
        # SC-2: the label scan's Tesseract.js uses the same CDN until fetched; held self-hosted here so this tests MediaPipe alone.
        with mock.patch.object(camera_assets, "self_hosted", return_value=True), mock.patch("skin.scan_assets.self_hosted", return_value=True):
            self.assertNotIn("https://cdn.jsdelivr.net", csp.build_policy())


class PwaTest(TestCase):
    def test_service_worker_at_the_root(self):
        response = self.client.get("/sw.js")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("application/javascript"))
        self.assertEqual(response["Cache-Control"], "no-cache")
        # Pages and API answers hold health data: only /static/ is ever cached.
        self.assertIn('url.pathname.indexOf("/static/") !== 0) return;', response.content.decode())

    def test_pages_link_the_manifest(self):
        for url in ("/", "/skin/"):
            self.assertContains(self.client.get(url), 'rel="manifest"')

    def test_manifest_is_valid(self):
        import json
        manifest = json.loads((Path(settings.BASE_DIR) / "static" / "pwa" / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["start_url"], "/")
        self.assertIn("192x192", [icon["sizes"] for icon in manifest["icons"]])
        self.assertIn("512x512", [icon["sizes"] for icon in manifest["icons"]])


class MediaPipeAssetsTest(SimpleTestCase):
    def tearDown(self):
        camera_assets.asset_urls.cache_clear()

    def test_cdn_until_fetched(self):
        camera_assets.asset_urls.cache_clear()
        with mock.patch.object(camera_assets, "self_hosted", return_value=False):
            self.assertEqual(camera_assets.asset_urls(), camera_assets.CDN)

    def test_self_hosted_urls(self):
        camera_assets.asset_urls.cache_clear()
        with mock.patch.object(camera_assets, "self_hosted", return_value=True):
            urls = camera_assets.asset_urls()
        self.assertEqual(urls["bundle"], f"/static/vendor/mediapipe/{camera_assets.MP_VERSION}/vision_bundle.mjs")
        self.assertTrue(urls["wasm"].endswith("/wasm"))


def _tarball(files):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


class FetchMediaPipeTest(SimpleTestCase):
    def setUp(self):
        import tempfile
        self.tmp = Path(tempfile.mkdtemp())
        patcher = mock.patch.object(camera_assets, "vendor_dir", return_value=self.tmp / "mp")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tar = _tarball({"package/vision_bundle.mjs": b"export {}", "package/wasm/vision_wasm_internal.wasm": b"\0asm",
                             "package/wasm/vision_wasm_internal.js": b"//", "package/../../evil.js": b"x", "package/README.md": b"r"})
        self.sha = base64.b64encode(hashlib.sha512(self.tar).digest()).decode()

    def _run(self, downloads, *args, sha=None):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(camera_assets, "MP_TARBALL_SHA512", sha or self.sha), \
                mock.patch.object(fetch_mediapipe, "_download", side_effect=downloads):
            call_command("fetch_mediapipe", *args, stdout=out, stderr=err)
        return out.getvalue(), err.getvalue()

    def test_writes_only_the_needed_files(self):
        out, _ = self._run([self.tar, b"model"])
        written = sorted(str(p.relative_to(self.tmp / "mp")).replace("\\", "/") for p in (self.tmp / "mp").rglob("*") if p.is_file())
        self.assertEqual(written, ["face_landmarker.task", "vision_bundle.mjs", "wasm/vision_wasm_internal.js", "wasm/vision_wasm_internal.wasm"])
        self.assertIn(hashlib.sha256(b"model").hexdigest(), out)
        self.assertFalse((self.tmp / "evil.js").exists())

    def test_checksum_mismatch_writes_nothing(self):
        _, err = self._run([self.tar, b"model"], sha="wrong")
        self.assertIn("checksum mismatch", err)
        self.assertFalse((self.tmp / "mp").exists())

    def test_pinned_model_hash_is_checked(self):
        with mock.patch.dict("os.environ", {"MEDIAPIPE_MODEL_SHA256": "0" * 64}):
            _, err = self._run([self.tar, b"model"])
        self.assertIn("face model checksum mismatch", err)

    def test_network_failure_is_a_warning_unless_strict(self):
        _, err = self._run(OSError("offline"))
        self.assertIn("loads from the CDN", err)
        with self.assertRaises(CommandError):
            self._run(OSError("offline"), "--strict")


class ArcThreeReviewFollowUpTest(TestCase):
    def test_policy_only_on_pages_and_never_on_api_docs(self):
        self.assertNotIn("Content-Security-Policy", self.client.get("/healthz").headers)
        self.assertNotIn("Content-Security-Policy", self.client.get("/sw.js").headers)
        with override_settings(API_DOCS_ENABLED=True):
            for url in ("/api/v1/schema/", "/api/v1/docs/"):
                self.assertNotIn("Content-Security-Policy", self.client.get(url).headers)

    def test_module_and_manifest_types(self):
        import mimetypes
        self.assertEqual(mimetypes.guess_type("vision_bundle.mjs")[0], "text/javascript")
        self.assertEqual(mimetypes.guess_type("manifest.webmanifest")[0], "application/manifest+json")

    def test_service_worker_never_caches_pages(self):
        source = self.client.get("/sw.js").content.decode()
        self.assertIn('indexOf("/static/") !== 0) return;', source)
        self.assertIn('request.method !== "GET"', source)


class FetchMediaPipeFollowUpTest(FetchMediaPipeTest):
    def test_source_maps_are_stripped_and_nothing_partial_is_left(self):
        self.tar = _tarball({"package/vision_bundle.mjs": b"export {}\n//# sourceMappingURL=vision_bundle.mjs.map\n",
                             "package/wasm/vision_wasm_internal.js": b"var a;\n//# sourceMappingURL=x.map", "package/wasm/a.wasm": b"\0asm"})
        self.sha = base64.b64encode(hashlib.sha512(self.tar).digest()).decode()
        self._run([self.tar, b"model"])
        self.assertNotIn(b"sourceMappingURL", (self.tmp / "mp" / "vision_bundle.mjs").read_bytes())
        self.assertNotIn(b"sourceMappingURL", (self.tmp / "mp" / "wasm" / "vision_wasm_internal.js").read_bytes())
        self.assertFalse((self.tmp / "mp.partial").exists())

    def test_tarball_without_the_bundle_is_refused(self):
        self.tar = _tarball({"package/README.md": b"r"})
        self.sha = base64.b64encode(hashlib.sha512(self.tar).digest()).decode()
        _, err = self._run([self.tar, b"model"])
        self.assertIn("missing the bundle", err)
        self.assertFalse((self.tmp / "mp").exists())

    def test_truncated_download_is_a_warning(self):
        import http.client
        _, err = self._run(http.client.IncompleteRead(b""))
        self.assertIn("loads from the CDN", err)


class SprintThreeSecurityFollowUpTest(TestCase):
    """Security review of Sprint 3: M1, M2, L1, L8."""

    def test_permissions_policy_on_pages(self):
        response = self.client.get("/")
        self.assertIn("camera=(self)", response["Permissions-Policy"])
        self.assertIn("microphone=()", response["Permissions-Policy"])

    def test_download_refuses_plain_http(self):
        with self.assertRaises(ValueError):
            fetch_mediapipe._download("http://example.com/x.tgz")

    def test_redirect_to_http_is_refused(self):
        handler = fetch_mediapipe._HttpsOnlyRedirects()
        with self.assertRaises(ValueError):
            handler.redirect_request(mock.Mock(), None, 302, "Found", {}, "http://example.com/x")

    def test_sentry_drops_exception_messages(self):
        from core.observability import scrub_event
        event = {"exception": {"values": [{"type": "ValueError", "value": "bad answer: pregnant, acne",
                                           "stacktrace": {"frames": [{"vars": {"answers": "x"}}]}}]}}
        cleaned = scrub_event(event)["exception"]["values"][0]
        self.assertEqual(cleaned["type"], "ValueError")
        self.assertEqual(cleaned["value"], "[scrubbed]")
        self.assertNotIn("vars", cleaned["stacktrace"]["frames"][0])

    @override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "test_purge_cache"}})
    def test_purge_cache_removes_only_expired_rows(self):
        from django.core.cache import caches
        from django.db import connection
        call_command("createcachetable", verbosity=0)
        self.addCleanup(lambda: connection.cursor().execute("DROP TABLE IF EXISTS test_purge_cache"))
        db_cache = caches.create_connection("default")
        db_cache.set("fresh", 1, timeout=600)
        db_cache.set("stale", 1, timeout=600)
        with connection.cursor() as cursor:
            cursor.execute("UPDATE test_purge_cache SET expires = %s WHERE cache_key LIKE %s",
                           ["2000-01-01T00:00:00+00:00", "%stale"])
        out = io.StringIO()
        call_command("purge_cache", stdout=out)
        self.assertIn("Removed 1 expired cache rows.", out.getvalue())
        self.assertEqual(db_cache.get("fresh"), 1)

    def test_purge_cache_ignores_other_caches(self):
        out = io.StringIO()
        call_command("purge_cache", stdout=out)
        self.assertIn("nothing to purge", out.getvalue())
