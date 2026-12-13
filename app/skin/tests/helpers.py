"""
Shared helpers for engine tests.

SeededTestCase seeds the engine's content into the transactional test database
once per class (load_initial_data), then clears the db_access cache so the first
engine call reads the seeded rows. Use qd() to build the QueryDict the engine
receives in production (multi-value fields stay lists).
"""

from django.core.management import call_command
from django.http import QueryDict
from django.test import TestCase
from hypothesis.extra.django import TestCase as HypothesisTestCase

from core import hypothesis_profiles  # noqa: F401  (loads the dev or ci profile, HYPOTHESIS_PROFILE)
from skin.db_access import clear_all_caches


def qd(**fields):
    """Build a mutable QueryDict; list values become multi-value fields."""
    data = QueryDict("", mutable=True)
    for key, value in fields.items():
        if isinstance(value, (list, tuple)):
            data.setlist(key, [str(v) for v in value])
        elif value is not None:
            data[key] = str(value)
    return data


def with_consent(data):
    """
    S-10: the questionnaire requires the consent box; add it to a POST payload (dict or QueryDict), with the version of the
    text the form shows (SEC-1 LOW-1: the server refuses a missing or old version).
    """
    from skin.views import CONSENT_VERSION
    if hasattr(data, "setlist"):
        data = data.copy()
        data["consent"] = "yes"
        data["consent_version"] = CONSENT_VERSION
        return data
    return dict(data, consent="yes", consent_version=CONSENT_VERSION)


def all_night_key_lists(recommendation):
    """Every single-night key list in a recommendation (standard night or each phase night)."""
    if recommendation.get("mode") == "phased":
        return [phase["night_keys"] for phase in recommendation["phases"]]
    return [recommendation["night_keys"]]


def all_routine_keys(recommendation):
    """Union of ingredient keys across every routine and phase."""
    keys = list(recommendation.get("ingredient_keys", []))
    for phase in recommendation.get("phases", []):
        for key in phase.get("ingredient_keys", []):
            if key not in keys:
                keys.append(key)
    return keys


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)
        # The LocMem cache outlives the class transaction's rollback, so clear it
        # when the class finishes too; later classes must not read stale content.
        cls.addClassCleanup(clear_all_caches)

    def setUp(self):
        # A test may change content rows; start every test from the DB.
        clear_all_caches()


class SeededPropertyTestCase(HypothesisTestCase):
    """
    QA-3: SeededTestCase for property tests. The seed is loaded once per class; Hypothesis runs each example in its own
    transaction (rolled back), so an example's edits never reach the next one. Use few examples (core.hypothesis_profiles
    db_examples) when an example writes to the database.
    """

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)
        cls.addClassCleanup(clear_all_caches)

    def setUp(self):
        clear_all_caches()


def skin_form_source(client=None):
    """ARC-3: the questionnaire page plus its static JS and CSS (moved out of the template)."""
    from pathlib import Path

    from django.conf import settings
    from django.test import Client
    from django.urls import reverse

    html = (client or Client()).get(reverse("skin_form")).content.decode()
    static = Path(settings.BASE_DIR) / "static"
    return chr(10).join([html, (static / "skin" / "quiz.js").read_text(encoding="utf-8"),
                         (static / "css" / "skin-form.css").read_text(encoding="utf-8")])


def seed_categories():
    """IC-8: category_lookup() of the seeded ProductCategory rows, for tests of the pure CSV row checks."""
    from skin.ingredient_data.categories import CATEGORIES
    from skin.ingredients.importer import category_lookup
    return category_lookup([{"key": row[0], "whitening": row[6], "research_groups": row[7]} for row in CATEGORIES])
