from django.conf import settings
from django.core.checks import Warning, register


@register(deploy=True)
def private_storage_is_not_the_app_disk(app_configs, **kwargs):
    """DR-2 / ARCHITECTURE.md §6: booking photos must not live on Render's wiped app disk."""
    if not photos_enabled():
        return [Warning("Booking photo uploads are switched off: no object storage is configured.",
                        hint="Set PRIVATE_STORAGE_BACKEND to an object-storage backend to allow photos.", id="doctor.W001")]
    return []


def photos_enabled():
    """
    PROVISIONAL: photos need object storage outside development, because Render's
    disk is wiped on every deploy. Until a bucket exists, booking works without photos.
    """
    backend = settings.STORAGES.get("private", {}).get("BACKEND", "")
    return getattr(settings, "ENVIRONMENT", "development") == "development" or not backend.endswith("FileSystemStorage")
