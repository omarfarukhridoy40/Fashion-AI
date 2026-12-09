from django.apps import AppConfig


class DoctorConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "doctor"
    verbose_name = "Doctor booking"

    def ready(self):
        from django.db.models.signals import post_delete

        from . import checks  # noqa: F401  (registers the deploy check)
        from .models import BookingPhoto

        import logging

        from django.db import transaction

        logger = logging.getLogger("doctor")

        def remove_file(sender, instance, **kwargs):
            # DR-2: deleting a photo row (directly, by CASCADE or delete-my-data) removes the file too.
            # Review M1: only after the delete commits, and a storage error is logged, never raised.
            if not instance.image:
                return
            storage, name = instance.image.storage, instance.image.name

            def delete_file():
                try:
                    storage.delete(name)
                except Exception:
                    logger.exception("doctor: could not delete a booking photo file")

            transaction.on_commit(delete_file)

        post_delete.connect(remove_file, sender=BookingPhoto, dispatch_uid="dr2-photo-file")
