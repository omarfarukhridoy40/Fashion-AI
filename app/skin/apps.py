from django.apps import AppConfig

# ARC-1: the models db_access caches. Any save or delete of one of them makes
# every cached content entry stale, in every worker. queryset.update() and
# bulk_create() send no signals: code that uses them on these models must call
# db_access.clear_all_caches() (content_sync and load_initial_data do).
CONTENT_MODELS = (
    "Ingredient", "ConcernTimeline", "ConflictPair", "AvoidIngredient", "PlainTextKeyword", "NextGoal",
    "FaceMask", "FaceMaskIngredient", "FaceMaskStep", "SkinGoal", "SkinGoalIngredient", "Product",
)


def _bump_after_commit():
    from .content_cache import bump_content_version
    bump_content_version()


def _content_changed(sender, using=None, **kwargs):
    """
    Bump the content version now (so this transaction's own later reads see the
    change) and once more after the commit, so no worker re-caches the rows as
    they were before the change. The after-commit bump is queued once per
    transaction, not once per row (a mask saved with ten inline steps).
    """
    from django.db import connections, transaction

    from .content_cache import bump_content_version
    bump_content_version()
    connection = connections[using or "default"]
    if connection.in_atomic_block and not any(func is _bump_after_commit for _, func, _ in connection.run_on_commit):
        transaction.on_commit(_bump_after_commit, using=connection.alias)


class SkinConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'skin'

    def ready(self):
        from django.db.models.signals import post_delete, post_save

        for name in CONTENT_MODELS:
            model = self.get_model(name)
            post_save.connect(_content_changed, sender=model, dispatch_uid=f"arc1-save-{name}")
            post_delete.connect(_content_changed, sender=model, dispatch_uid=f"arc1-delete-{name}")
