from django.apps import AppConfig

# ARC-1: content models db_access caches; a save or delete bumps the shared content version.
CONTENT_MODELS = ("Palette", "PaletteColour", "ShapeAdvice", "CapsuleItem", "Shop", "SuitOption", "SuitColour", "SuitFabric", "SuitRule", "TailorMeasurement",
                  "ShoeType", "ShoePairing", "ShoeRule", "ShoeFirstBuy", "ItemPrice")


class FashionConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "fashion"
    verbose_name = "Fashion"

    def ready(self):
        from django.db.models.signals import post_delete, post_save

        from skin.apps import _content_changed

        for name in CONTENT_MODELS:
            model = self.get_model(name)
            post_save.connect(_content_changed, sender=model, dispatch_uid=f"fa2-save-{name}")
            post_delete.connect(_content_changed, sender=model, dispatch_uid=f"fa2-delete-{name}")
