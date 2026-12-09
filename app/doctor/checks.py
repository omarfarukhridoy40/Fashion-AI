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
    from django.core.files.storage import FileSystemStorage, InMemoryStorage
    from django.utils.module_loading import import_string

    if getattr(settings, "ENVIRONMENT", "development") == "development":
        return True
    try:
        backend = import_string(settings.STORAGES.get("private", {}).get("BACKEND", ""))
    except ImportError:
        return False
    # DR-2 review M8: any local-disk or in-memory storage (subclasses too) is not object storage.
    return not (isinstance(backend, type) and issubclass(backend, (FileSystemStorage, InMemoryStorage)))
