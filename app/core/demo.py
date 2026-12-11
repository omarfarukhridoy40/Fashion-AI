"""S8-4 (owner decision 3, 11 December 2026): one switch for every kind of demo data."""

from django.conf import settings

DEMO_EMAIL_DOMAIN = "@demo.example.com"          # seed_demo's users, the demo owner included


def demo_allowed():
    """True only with DJANGO_ALLOW_DEMO=1 on a development or staging site; never in production."""
    return bool(getattr(settings, "ALLOW_DEMO", False)) and getattr(settings, "ENVIRONMENT", "production") in ("development", "staging")


def show_demo_products():
    return bool(getattr(settings, "SHOW_DEMO_PRODUCTS", False)) and demo_allowed()


def is_demo_account(user):
    return (getattr(user, "email", "") or "").lower().endswith(DEMO_EMAIL_DOMAIN)
