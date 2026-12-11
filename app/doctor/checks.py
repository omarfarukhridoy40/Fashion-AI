from django.conf import settings
from django.core.checks import Warning, register


@register(deploy=True)
def private_storage_is_not_the_app_disk(app_configs, **kwargs):
    """DR-2 / ARCHITECTURE.md §6: booking photos must not live on Render's wiped app disk."""
    if not photos_enabled():
        return [Warning("Booking photo uploads are switched off: no object storage is configured.",
                        hint="Set PRIVATE_STORAGE_BACKEND to an object-storage backend to allow photos.", id="doctor.W001")]
    return []


@register(deploy=True)
def payment_setup(app_configs, **kwargs):
    """DR-3 review M8: without ADMINS the owner never hears of a payment; without BKASH_NUMBER patients can't pay."""
    problems = []
    if not settings.ADMINS:
        problems.append(Warning("ADMINS is empty: nobody is emailed when a patient enters a bKash transaction ID.", id="doctor.W002"))
    if not getattr(settings, "BKASH_NUMBER", ""):
        problems.append(Warning("BKASH_NUMBER is empty: patients are not told where to pay.", id="doctor.W003"))
    return problems


@register(deploy=True)
def site_url_is_https(app_configs, **kwargs):
    """Security review M5: email links must point at the live https site."""
    if not settings.DEBUG and not getattr(settings, "SITE_URL", "").startswith("https://"):
        return [Warning("SITE_URL is not an https address: booking emails would carry broken or insecure links.", id="doctor.W004")]
    return []


@register(deploy=True)
def admin_url_is_secret(app_configs, **kwargs):
    """S8-3 (owner decision 2): the admin is on a secret path, not the well-known /admin/."""
    if settings.ADMIN_URL == "admin/":
        return [Warning("The admin is on the default /admin/ path.", hint="Set DJANGO_ADMIN_URL to a hard-to-guess path.", id="doctor.W005")]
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
