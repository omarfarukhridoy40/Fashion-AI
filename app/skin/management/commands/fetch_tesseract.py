"""
SC-2: download the pinned Tesseract.js files into static/vendor/tesseract/<version>/ (build time, before collectstatic).

Each npm tarball is checked against its published sha512 before anything is unpacked, and only the files the label scan
needs are written, to fixed names. Written to a staging folder and moved into place at once. A network failure is a warning
(the scan then loads from the CDN); --strict makes it an error. Same rules as fetch_mediapipe (https only, size cap).
"""

import base64
import hashlib
import http.client
import io
import os
import shutil
import tarfile

from django.core.management.base import BaseCommand, CommandError

from skin import scan_assets
from skin.management.commands.fetch_mediapipe import SOURCE_MAP, _download      # https only, redirects checked, size capped


MAX_FILE_BYTES = 16 * 1024 * 1024      # the largest file shipped (a core) is about 4 MB


def _wanted():
    """tarball member -> file written, per package."""
    return {
        "main": {"package/dist/tesseract.min.js": "tesseract.min.js", "package/dist/worker.min.js": "worker.min.js"},
        "core": {f"package/{name}": f"core/{name}" for name in scan_assets.CORE_FILES},
        "lang": {f"package/{scan_assets.LANG_FOLDER}/{scan_assets.LANG_FILE}": f"lang/{scan_assets.LANG_FILE}"},
    }


class Command(BaseCommand):
    help = "Download the pinned Tesseract.js script, worker, cores and English data for self-hosting (SC-2)."

    def add_arguments(self, parser):
        parser.add_argument("--strict", action="store_true", help="Fail when a download or check fails.")
        parser.add_argument("--force", action="store_true", help="Download again even when the files are there.")

    def handle(self, *args, **options):
        if scan_assets.self_hosted() and not options["force"]:
            self.stdout.write("Tesseract files already present.")
            return
        try:
            self._fetch()
        except (OSError, ValueError, tarfile.TarError, http.client.HTTPException) as exc:
            message = f"Tesseract self-hosting skipped ({exc}); the label scan loads from the CDN."
            if options["strict"]:
                raise CommandError(message)
            self.stderr.write(self.style.WARNING(message))

    def _fetch(self):
        files = {}
        for name, members in _wanted().items():
            spec = scan_assets.PACKAGES[name]
            tarball = _download(spec["url"])
            if base64.b64encode(hashlib.sha512(tarball).digest()).decode() != spec["sha512"]:
                raise ValueError(f"{name} tarball checksum mismatch")
            with tarfile.open(fileobj=io.BytesIO(tarball), mode="r:gz") as archive:
                for member in archive.getmembers():
                    if member.isfile() and member.name in members:
                        if member.size > MAX_FILE_BYTES:
                            raise ValueError(f"{member.name} is larger than {MAX_FILE_BYTES} bytes")
                        files[members[member.name]] = archive.extractfile(member).read()
            missing = set(members.values()) - set(files)
            if missing:
                raise ValueError(f"{name} tarball is missing {sorted(missing)}")

        folder = scan_assets.vendor_dir()
        staging = folder.with_name(folder.name + ".partial")
        shutil.rmtree(staging, ignore_errors=True)
        for relative, data in files.items():
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(SOURCE_MAP.sub(b"", data) if relative.endswith(".js") else data)
        # Security review L: the old folder is moved aside first, so a crash never leaves the site without either.
        old = folder.with_name(folder.name + ".old")
        shutil.rmtree(old, ignore_errors=True)
        if folder.exists():
            os.replace(folder, old)
        os.replace(staging, folder)
        shutil.rmtree(old, ignore_errors=True)
        scan_assets.asset_urls.cache_clear()
        self.stdout.write(f"Tesseract.js {scan_assets.TESS_VERSION}: {len(files)} files in {folder}")
