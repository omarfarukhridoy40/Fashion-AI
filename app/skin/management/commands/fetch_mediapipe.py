"""
ARC-3: download the pinned MediaPipe files into static/vendor/mediapipe/<version>/
(build time, before collectstatic).

- The npm tarball is checked against its published sha512 before anything is
  unpacked, and only the files the camera needs are written, to fixed names.
- The face model has no published checksum: set MEDIAPIPE_MODEL_SHA256 to pin it
  (the command prints the hash it downloaded).
- A network failure is a warning, not a failed build: the site then uses the CDN.
  --strict makes it an error.
"""

import base64
import hashlib
import http.client
import io
import os
import re
import shutil
import tarfile
import urllib.request

from django.core.management.base import BaseCommand, CommandError

from skin import camera_assets

TIMEOUT = 60
MAX_BYTES = 80 * 1024 * 1024
# The source maps aren't shipped: Django's manifest storage would fail on a
# sourceMappingURL that points at a missing file.
SOURCE_MAP = re.compile(rb"^[ \t]*//# sourceMappingURL=.*$", re.M)


class _HttpsOnlyRedirects(urllib.request.HTTPRedirectHandler):
    # Security review M2: a redirect may not drop to plain http (or any other scheme).
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.lower().startswith("https://"):
            raise ValueError(f"refusing a redirect to a non-https URL: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_HttpsOnlyRedirects)


def _download(url):
    if not url.lower().startswith("https://"):
        raise ValueError(f"{url}: only https downloads are allowed")
    with _OPENER.open(url, timeout=TIMEOUT) as response:  # noqa: S310 - https only, redirects checked
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"{url}: larger than {MAX_BYTES} bytes")
    return data


class Command(BaseCommand):
    help = "Download the pinned MediaPipe bundle, wasm and face model for self-hosting (ARC-3)."

    def add_arguments(self, parser):
        parser.add_argument("--strict", action="store_true", help="Fail when a download or check fails.")
        parser.add_argument("--force", action="store_true", help="Download again even when the files are there.")

    def handle(self, *args, **options):
        if camera_assets.self_hosted() and not options["force"]:
            self.stdout.write("MediaPipe files already present.")
            return
        try:
            self._fetch()
        except (OSError, ValueError, tarfile.TarError, http.client.HTTPException) as exc:
            message = f"MediaPipe self-hosting skipped ({exc}); the camera loads from the CDN."
            if options["strict"]:
                raise CommandError(message)
            self.stderr.write(self.style.WARNING(message))

    def _fetch(self):
        folder = camera_assets.vendor_dir()
        tarball = _download(camera_assets.MP_TARBALL_URL)
        digest = base64.b64encode(hashlib.sha512(tarball).digest()).decode()
        if digest != camera_assets.MP_TARBALL_SHA512:
            raise ValueError("tasks-vision tarball checksum mismatch")
        model = _download(camera_assets.MODEL_URL)
        model_sha = hashlib.sha256(model).hexdigest()
        pinned = os.environ.get("MEDIAPIPE_MODEL_SHA256", "").strip().lower()
        if pinned and pinned != model_sha:
            raise ValueError("face model checksum mismatch")

        files = {}
        with tarfile.open(fileobj=io.BytesIO(tarball), mode="r:gz") as archive:
            for member in archive.getmembers():
                if not member.isfile():
                    continue
                name = member.name
                if name == "package/vision_bundle.mjs":
                    files["vision_bundle.mjs"] = archive.extractfile(member).read()
                elif name.startswith("package/wasm/") and "/" not in name[len("package/wasm/"):]:
                    files["wasm/" + os.path.basename(name)] = archive.extractfile(member).read()
        if "vision_bundle.mjs" not in files or not any(key.startswith("wasm/") for key in files):
            raise ValueError("tasks-vision tarball is missing the bundle or wasm files")
        files[camera_assets.MODEL_FILE] = model

        # Written to a temporary folder and moved into place at once: a crash
        # half-way never leaves a folder that looks complete.
        staging = folder.with_name(folder.name + ".partial")
        shutil.rmtree(staging, ignore_errors=True)
        (staging / "wasm").mkdir(parents=True)
        for relative, data in files.items():
            if relative.endswith((".js", ".mjs")):
                data = SOURCE_MAP.sub(b"", data)
            (staging / relative).write_bytes(data)
        shutil.rmtree(folder, ignore_errors=True)
        os.replace(staging, folder)
        self.stdout.write(f"MediaPipe {camera_assets.MP_VERSION}: {len(files)} files in {folder}")
        self.stdout.write(f"face model sha256 {model_sha}" + ("" if pinned else " (set MEDIAPIPE_MODEL_SHA256 to pin it)"))
