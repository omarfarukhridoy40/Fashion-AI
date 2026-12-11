from django.apps import AppConfig


class GrowthConfig(AppConfig):
    """Sprint 6 growth features: share cards and referral codes (GR-1), the Glow Challenge (GR-2), occasion pages (GR-3)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "growth"

    def ready(self):
        # GR-2: deleting a photo row (directly, by CASCADE or delete-my-data) removes its file after the commit.
        # A local function: weak=False keeps it connected (Sprint 5 CI fix).
        import logging

        from django.db import transaction
        from django.db.models.signals import post_delete

        from .models import GlowPhoto

        logger = logging.getLogger("growth")

        def remove_file(sender, instance, **kwargs):
            if not instance.image:
                return
            storage, name = instance.image.storage, instance.image.name

            def delete_file():
                try:
                    storage.delete(name)
                except Exception:
                    logger.exception("growth: could not delete a glow photo file")

            transaction.on_commit(delete_file)

        post_delete.connect(remove_file, sender=GlowPhoto, dispatch_uid="gr2-photo-file", weak=False)
