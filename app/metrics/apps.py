from django.apps import AppConfig


class MetricsConfig(AppConfig):
    """L-2: privacy-safe event counts (no third-party analytics) and the staff page."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "metrics"
