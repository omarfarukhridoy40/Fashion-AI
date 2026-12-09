from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "api"
    verbose_name = "API v1"

    def ready(self):
        from . import signals  # noqa: F401  (connects the token revocation receiver)
