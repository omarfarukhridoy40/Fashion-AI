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
        with mock.patch.object(camera_assets, "self_hosted", return_value=True):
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
