"""
ARC-3 (ARCHITECTURE.md §2): where the browser loads MediaPipe from.

The MediaPipe bundle, wasm and face model are several MB, the biggest cost of
the camera check. `manage.py fetch_mediapipe` (run at build time) puts them
under static/vendor/mediapipe/<version>/, pinned and checked; then they are
served from this site and cached by the service worker. Until they are there
(local development, or a build without network), the public CDN is used.
"""

from functools import lru_cache

from django.conf import settings

MP_VERSION = "0.10.14"
# npm registry "integrity" for @mediapipe/tasks-vision@0.10.14 (the package tarball).
MP_TARBALL_URL = f"https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-{MP_VERSION}.tgz"
MP_TARBALL_SHA512 = "vOifgZhkndgybdvoRITzRkIueWWSiCKuEUXXK6Q4FaJsFvRJuwgg++vqFUMlL0Uox62U5aEXFhHxlhV7Ja5e3Q=="
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
MODEL_FILE = "face_landmarker.task"

CDN = {
    "bundle": f"https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@{MP_VERSION}/vision_bundle.mjs",
    "wasm": f"https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@{MP_VERSION}/wasm",
    "model": MODEL_URL,
}
# Origins the browser needs while the CDN is used (for the Content-Security-Policy).
CDN_ORIGINS = ("https://cdn.jsdelivr.net", "https://storage.googleapis.com")


def vendor_dir():
    return settings.BASE_DIR / "static" / "vendor" / "mediapipe" / MP_VERSION


def self_hosted():
    folder = vendor_dir()
    return (folder / "vision_bundle.mjs").is_file() and (folder / "wasm").is_dir() and (folder / MODEL_FILE).is_file()


@lru_cache(maxsize=1)
def asset_urls():
    """Bundle, wasm folder and model URLs for capture.js (self-hosted when fetched, else the CDN)."""
    if not self_hosted():
        return dict(CDN)
    base = f"{settings.STATIC_URL.rstrip('/')}/vendor/mediapipe/{MP_VERSION}"
    if not base.startswith(("/", "http")):
        base = "/" + base
    return {"bundle": f"{base}/vision_bundle.mjs", "wasm": f"{base}/wasm", "model": f"{base}/{MODEL_FILE}"}


def template_context(request):
    """Context processor: the MediaPipe URLs for the camera step (files don't change while running)."""
    return {"mediapipe": asset_urls()}
