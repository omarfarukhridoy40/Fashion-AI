from functools import lru_cache

from django.conf import settings
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@lru_cache(maxsize=1)
def _service_worker_source():
    return (settings.BASE_DIR / "static" / "pwa" / "sw.js").read_text(encoding="utf-8")


@require_GET
def service_worker(request):
    """ARC-3: the service worker, at the site root so its scope is the whole site. Always revalidated."""
    response = HttpResponse(_service_worker_source(), content_type="application/javascript; charset=utf-8")
    response["Cache-Control"] = "no-cache"
    return response


@require_GET
def offline(request):
    """HD-5: the page the service worker shows when a page can't load. The same for everyone: no user data."""
    response = render(request, "offline.html")
    response["Cache-Control"] = "no-cache"
    return response


def home(request):
    return render(request, "home.html")


@never_cache
@require_GET
def healthz(request):
    """OPS-0: health check for Render. 200 when the app can reach the database, else 503."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:  # noqa: BLE001 - any DB failure means "not healthy"
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})
