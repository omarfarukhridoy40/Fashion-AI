"""
SC-2: where the browser loads Tesseract.js from for the label scan (same pattern as camera_assets, ARC-3).

`manage.py fetch_tesseract` (build time) puts the pinned files under static/vendor/tesseract/<version>/, each npm tarball
checked against its published sha512: the main script and worker (tesseract.js), the two LSTM cores (tesseract.js-core;
the browser picks the SIMD one when it can) and the English data (@tesseract.js-data/eng, best_int). Until they are there
the public CDN is used. Either way only code and language data come in; the photo never goes out.
"""

from functools import lru_cache

from django.conf import settings

TESS_VERSION = "5.1.1"
CORE_VERSION = "5.1.1"
LANG_VERSION = "1.0.0"
LANG_FOLDER = "4.0.0_best_int"
CORE_FILES = ("tesseract-core-lstm.wasm.js", "tesseract-core-simd-lstm.wasm.js")
LANG_FILE = "eng.traineddata.gz"

# npm registry "integrity" values (sha512, base64), checked with `npm view <package>@<version> dist.integrity`.
PACKAGES = {
    "main": {"url": f"https://registry.npmjs.org/tesseract.js/-/tesseract.js-{TESS_VERSION}.tgz",
             "sha512": "lzVl/Ar3P3zhpUT31NjqeCo1f+D5+YfpZ5J62eo2S14QNVOmHBTtbchHm/YAbOOOzCegFnKf4B3Qih9LuldcYQ=="},
    "core": {"url": f"https://registry.npmjs.org/tesseract.js-core/-/tesseract.js-core-{CORE_VERSION}.tgz",
             "sha512": "KX3bYSU5iGcO1XJa+QGPbi+Zjo2qq6eBhNjSGR5E5q0JtzkoipJKOUQD7ph8kFyteCEfEQ0maWLu8MCXtvX5uQ=="},
    "lang": {"url": f"https://registry.npmjs.org/@tesseract.js-data/eng/-/eng-{LANG_VERSION}.tgz",
             "sha512": "mbTumm6KQPUHyzTPQaF3ObXYnx0SqqfV2nabqFVQBwD6Kl7PhGSLSzOlfFTWy0P3BjghaSKA2W9GB19Jk+ZcTg=="},
}

_JSD = "https://cdn.jsdelivr.net/npm"
CDN = {
    "script": f"{_JSD}/tesseract.js@{TESS_VERSION}/dist/tesseract.min.js",
    "worker": f"{_JSD}/tesseract.js@{TESS_VERSION}/dist/worker.min.js",
    "core": f"{_JSD}/tesseract.js-core@{CORE_VERSION}",
    "lang": f"{_JSD}/@tesseract.js-data/eng@{LANG_VERSION}/{LANG_FOLDER}",
}
# What the browser needs while the CDN is used, scoped to the pinned packages (security review M1: never the whole jsDelivr
# origin, which serves any package). Scripts: the main script, the worker and the cores; the language data is fetched.
SCRIPT_SOURCES = (f"{_JSD}/tesseract.js@{TESS_VERSION}/", f"{_JSD}/tesseract.js-core@{CORE_VERSION}/")
CONNECT_SOURCES = SCRIPT_SOURCES + (f"{_JSD}/@tesseract.js-data/eng@{LANG_VERSION}/",)


def vendor_dir():
    return settings.BASE_DIR / "static" / "vendor" / "tesseract" / TESS_VERSION


def self_hosted():
    folder = vendor_dir()
    return ((folder / "tesseract.min.js").is_file() and (folder / "worker.min.js").is_file()
            and all((folder / "core" / name).is_file() for name in CORE_FILES) and (folder / "lang" / LANG_FILE).is_file())


@lru_cache(maxsize=1)
def asset_urls():
    """Script, worker, core folder and language folder for scan.js (self-hosted when fetched, else the CDN)."""
    if not self_hosted():
        return dict(CDN)
    base = f"{settings.STATIC_URL.rstrip('/')}/vendor/tesseract/{TESS_VERSION}"
    if not base.startswith(("/", "http")):
        base = "/" + base
    return {"script": f"{base}/tesseract.min.js", "worker": f"{base}/worker.min.js", "core": f"{base}/core", "lang": f"{base}/lang"}
