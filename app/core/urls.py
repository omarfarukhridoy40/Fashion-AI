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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from . import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("healthz", views.healthz, name="healthz"),
    # ARC-3: PWA service worker (root scope).
    path("sw.js", views.service_worker, name="service_worker"),
    path("users/", include("user.urls")),
    path("skin/", include("skin.urls")),
    # API-1: the versioned REST API (web and Android use the same endpoints).
    path("api/v1/", include("api.urls")),
]

# Serve user-uploaded media in development only. static() returns [] when
# DEBUG is False, so this adds no route in production — there, media is served
# by the web server / object storage instead.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
