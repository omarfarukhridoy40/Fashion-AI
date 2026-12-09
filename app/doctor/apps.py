from django.apps import AppConfig


class DoctorConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "doctor"
    verbose_name = "Doctor booking"

    def ready(self):
        from django.db.models.signals import post_delete

        from . import checks  # noqa: F401  (registers the deploy check)
        from .models import BookingPhoto

        def remove_file(sender, instance, **kwargs):
            # DR-2: deleting a photo row (directly, by CASCADE or delete-my-data) removes the file too.
            if instance.image:
                instance.image.delete(save=False)

        post_delete.connect(remove_file, sender=BookingPhoto, dispatch_uid="dr2-photo-file")
