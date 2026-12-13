"""
ARC-3: Content-Security-Policy (Django 5.2 has none built in).

No inline script anywhere (the inline JS moved to static files), so script-src
is 'self' only, plus 'wasm-unsafe-eval' for the MediaPipe wasm and the CDN while
MediaPipe isn't self-hosted. Styles still allow 'unsafe-inline': the templates
use many style="" attributes (PROVISIONAL; moving them is follow-up work, and
inline styles can't run code).

DJANGO_CSP: "enforce" (default), "report" (Report-Only, for trying a change on
staging; violations show in the browser console, there's no report endpoint)
or "off". The admin and the API docs (Swagger UI from a CDN with inline
script) are left out.
"""

from django.conf import settings

from skin import camera_assets, scan_assets

EXEMPT_PREFIXES = ("/api/v1/docs/", "/api/v1/schema/")       # plus the admin, wherever S8-3 put it (exempt_prefixes)


def exempt_prefixes():
    return ("/" + settings.ADMIN_URL,) + EXEMPT_PREFIXES


PERMISSIONS_POLICY = "camera=(self), microphone=(), geolocation=(), payment=(), usb=()"


def build_policy():
    cdn = () if camera_assets.self_hosted() else camera_assets.CDN_ORIGINS
    scripts, connects = cdn, cdn
    # SC-2: the label scan's Tesseract.js while it isn't self-hosted (fetch_tesseract), scoped to the pinned package paths.
    if not scan_assets.self_hosted():
        scripts = tuple(dict.fromkeys(cdn + scan_assets.SCRIPT_SOURCES))
        connects = tuple(dict.fromkeys(cdn + scan_assets.CONNECT_SOURCES))
    extra, extra_connect = " ".join(scripts), " ".join(connects)
    directives = {
        "default-src": "'self'",
        "script-src": f"'self' 'wasm-unsafe-eval' {extra}".strip(),
        "style-src": "'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src": "'self' https://fonts.gstatic.com",
        "img-src": "'self' data: blob:",
        "media-src": "'self' blob: mediastream:",
        "connect-src": f"'self' {extra_connect}".strip(),
        "worker-src": "'self' blob:",
        "manifest-src": "'self'",
        "object-src": "'none'",
        "base-uri": "'self'",
        "form-action": "'self'",
        "frame-ancestors": "'none'",
    }
    return "; ".join(f"{name} {value}" for name, value in directives.items())


class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.mode = getattr(settings, "CSP_MODE", "enforce")
        self.policy = build_policy()

    def __call__(self, request):
        response = self.get_response(request)
        if self.mode == "off" or request.path.startswith(exempt_prefixes()):
            return response
        # Pages only: JSON, redirects and files gain nothing from it.
        if not response.get("Content-Type", "").startswith("text/html"):
            return response
        header = "Content-Security-Policy-Report-Only" if self.mode == "report" else "Content-Security-Policy"
        response.headers.setdefault(header, self.policy)
        # Security review L8: the camera for our own pages only; no microphone, location or payment.
        response.headers.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        return response
