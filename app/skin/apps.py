import logging

from django.apps import AppConfig

# ARC-1: the models db_access caches. Any save or delete of one of them makes
# every cached content entry stale, in every worker. queryset.update() and
# bulk_create() send no signals: code that uses them on these models must call
# db_access.clear_all_caches() (content_sync and load_initial_data do).
CONTENT_MODELS = (
    "Ingredient", "ConcernTimeline", "ConflictPair", "AvoidIngredient", "PlainTextKeyword", "NextGoal",
    "FaceMask", "FaceMaskIngredient", "FaceMaskStep", "SkinGoal", "SkinGoalIngredient", "Product",
    "IngredientAlias", "IngredientFlag", "SafetySubstance", "BannedProduct",     # IC-1, IC-2
    "ProductCategory", "ChildSafetyRule",                                       # IC-8
    "MedicineProduct",                                                          # IC-9
    "ClashRule",                                                                # F1 (My Shelf)
)
# Rows that point at content but are not content: saving one must not bump the content version (a click per
# visit would empty the cache). P-1 ProductClick is an event log; TR-1 TrendItem is read directly, never through
# the cached db_access content.
NOT_CONTENT = ("ProductClick", "TrendItem", "ProductSuggestion")


def _clear_stale_bangla(sender, instance, raw=False, update_fields=None, **kwargs):
    """
    I18N-2: when an English content text changes and its Bangla does not, blank
    the Bangla, so readers never see the old meaning next to new English (a
    changed caution). Blank Bangla shows the English until someone translates it.
    """
    from .content_sync import BANGLA_FIELDS

    if raw or instance.pk is None:
        return
    fields = dict(BANGLA_FIELDS)[sender.__name__]
    if update_fields is not None:
        fields = [field for field in fields if field in update_fields]
    if not fields:
        return
    old = sender.objects.filter(pk=instance.pk).values(*fields, *(f"{field}_bn" for field in fields)).first()
    if old is None:
        return
    stale = [f"{field}_bn" for field in fields
             if old[field] != getattr(instance, field) and old[f"{field}_bn"] and getattr(instance, f"{field}_bn") == old[f"{field}_bn"]]
    for name in stale:
        setattr(instance, name, "")
    left_out = [name for name in stale if update_fields is not None and name not in update_fields]
    if left_out:
        sender.objects.filter(pk=instance.pk).update(**{name: "" for name in left_out})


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


def _keep_anonymised(sender, instance, **kwargs):
    """
    S8-7 (owner decision 7): however a skin profile is deleted (delete-my-data, the API, account deletion,
    the 90-day purge), its structured answers and results stay without identity, if its consent said so.
    """
    from .anonymise import allowed_choices, anonymised_fields, keeps
    from .models import AnonymisedSkinResult

    if not keeps(instance.consent_version, instance.consent_given_at):
        return
    from django.db import transaction

    from api.serializers import CONCERN_CHOICES, QUIZ_CHOICES      # the questionnaire's choice lists, listed once there

    from .camera import SKIN_DEPTH_BANDS
    from .db_access import get_goals_db
    from .logic import CAMERA_BANDS

    # Django review M2: erasure must never fail because of the copy. A failed copy is logged and the delete goes on
    # (the savepoint keeps a database error from aborting the delete's transaction).
    try:
        with transaction.atomic():
            allowed = allowed_choices(QUIZ_CHOICES, CONCERN_CHOICES, get_goals_db().keys(), CAMERA_BANDS, SKIN_DEPTH_BANDS)
            AnonymisedSkinResult.objects.create(**anonymised_fields(instance, allowed))
    except Exception as error:
        # Security review L3: the error type only; a database message can quote the row's answers.
        logging.getLogger("skin.anonymise").error("anonymised copy failed (%s); the profile is deleted without one",
                                                  type(error).__name__)


def _keep_anonymised_scan(sender, instance, **kwargs):
    """DF-1: however a camera scan is deleted, its numbers stay without identity if its consent said so (as S8-7)."""
    from django.db import transaction

    from .anonymise import anonymised_scan_fields, keeps_scan
    from .models import AnonymisedCameraScan

    if not keeps_scan(instance.consent_version):
        return
    try:
        with transaction.atomic():     # erasure never fails because of the copy (S8-7 Django review M2)
            AnonymisedCameraScan.objects.create(**anonymised_scan_fields(instance))
    except Exception as error:
        logging.getLogger("skin.anonymise").error("anonymised scan copy failed (%s); the scan is deleted without one",
                                                  type(error).__name__)


class SkinConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'skin'

    def ready(self):
        from django.db.models.signals import post_delete, post_save, pre_save

        from .content_sync import BANGLA_FIELDS

        for name, _fields in BANGLA_FIELDS:
            pre_save.connect(_clear_stale_bangla, sender=self.get_model(name), dispatch_uid=f"i18n2-bangla-{name}")
        for name in CONTENT_MODELS:
            model = self.get_model(name)
            post_save.connect(_content_changed, sender=model, dispatch_uid=f"arc1-save-{name}")
            post_delete.connect(_content_changed, sender=model, dispatch_uid=f"arc1-delete-{name}")
        from django.db.models.signals import pre_delete

        pre_delete.connect(_keep_anonymised, sender=self.get_model("UserSkinProfile"), dispatch_uid="s8-7-anonymise")
        pre_delete.connect(_keep_anonymised_scan, sender=self.get_model("CameraScan"), dispatch_uid="df-1-anonymise-scan")
