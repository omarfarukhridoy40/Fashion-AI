"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import hashlib

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.decorators.cache import cache_page
from django.views.i18n import JavaScriptCatalog

from . import views
from skin import views as skin_views


def _catalogue_version():
    """I18N-1: the JS catalogue is cached per language (the cache key includes it); a new .mo gives a new key."""
    path = settings.BASE_DIR / "locale" / "bn" / "LC_MESSAGES" / "djangojs.mo"
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except OSError:
        return "none"


urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),          # S8-3: a secret path from DJANGO_ADMIN_URL
    # I18N-1: the language switch (POST, sets the cookie) and the JS catalogue for quiz.js/capture.js.
    path("i18n/", include("django.conf.urls.i18n")),
    path("jsi18n/", cache_page(3600, key_prefix=f"jsi18n-{_catalogue_version()}")(JavaScriptCatalog.as_view()), name="javascript-catalog"),
    path("", views.home, name="home"),
    path("healthz", views.healthz, name="healthz"),
    # ARC-3: PWA service worker (root scope).
    path("sw.js", views.service_worker, name="service_worker"),
    path("offline/", views.offline, name="offline"),          # HD-5: kept by the service worker
    path("users/", include("user.urls")),
    path("", include("user.marketing_urls")),          # DF-4: account settings, the opt-out link, the staff CSV
    # GR-4: allauth serves only the Google flow (review H2: no allauth email, password or connection pages).
    path("accounts/", include("user.allauth_urls")),
    path("skin/", include("skin.urls")),
    path("shelf/", include("shelf.urls")),          # F1 + F2: My Shelf
    path("go/<int:pk>/", skin_views.product_go, name="product_go"),
    path("", include("growth.urls")),
    path("", include("metrics.urls")),
    path("fashion/", include("fashion.urls")),
    path("", include("doctor.urls")),
    # API-1: the versioned REST API (web and Android use the same endpoints).
    path("api/v1/", include("api.urls")),
]

# Serve user-uploaded media in development only. static() returns [] when
# DEBUG is False, so this adds no route in production — there, media is served
# by the web server / object storage instead.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# HD-5: friendly pages in English and Bangla; JSON under /api/.
handler400 = "core.errors.bad_request"
handler403 = "core.errors.permission_denied"
handler404 = "core.errors.page_not_found"
handler500 = "core.errors.server_error"
