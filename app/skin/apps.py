from django.apps import AppConfig

# ARC-1: the models db_access caches. Any save or delete of one of them makes
# every cached content entry stale, in every worker.
CONTENT_MODELS = (
    "Ingredient", "ConcernTimeline", "ConflictPair", "AvoidIngredient", "PlainTextKeyword", "NextGoal",
    "FaceMask", "FaceMaskIngredient", "FaceMaskStep", "SkinGoal", "SkinGoalIngredient", "Product",
)


def _content_changed(sender, **kwargs):
    from django.db import transaction

    from .content_cache import bump_content_version
    # Now, and again once the transaction commits, so no worker re-caches the
    # rows as they were before the change.
    bump_content_version()
    transaction.on_commit(bump_content_version)


class SkinConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'skin'

    def ready(self):
        from django.db.models.signals import post_delete, post_save

        for name in CONTENT_MODELS:
            model = self.get_model(name)
            post_save.connect(_content_changed, sender=model, dispatch_uid=f"arc1-save-{name}")
            post_delete.connect(_content_changed, sender=model, dispatch_uid=f"arc1-delete-{name}")
