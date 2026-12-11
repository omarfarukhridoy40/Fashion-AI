"""
ARC-1: a shared cache from the environment, and content-version invalidation.

Every content save or delete (admin, content_sync, load_initial_data, the
shell) bumps a content version held in the shared cache. db_access includes
that version in its keys, so every worker reads new content on its next
request and none can serve stale clinical content.
"""

from unittest import mock

from django.contrib.admin.sites import AdminSite
from django.core.cache import cache
from django.db import connection
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings

from core.tests import _settings_probe
from skin import content_cache
from skin.admin import PlainTextKeywordAdmin
from skin.db_access import get_ingredient_db, get_plain_text_keywords
from skin.models import Ingredient, PlainTextKeyword

from .helpers import SeededTestCase


class AdminEditsAreSeenTest(SeededTestCase):
    def test_admin_keyword_edit_is_seen_at_once(self):
        # Bug: the admin cleared "plain_text_keywords", but the cache key is "plain_text_keywords_v2".
        keyword = PlainTextKeyword.objects.filter(is_active=True).order_by("id").first()
        self.assertIn(keyword.keyword, get_plain_text_keywords()[keyword.concern_key])
        keyword.keyword = "zz-arc1-new-word"
        request = RequestFactory().post("/admin/")
        PlainTextKeywordAdmin(PlainTextKeyword, AdminSite()).save_model(request, keyword, None, True)
        self.assertIn("zz-arc1-new-word", get_plain_text_keywords()[keyword.concern_key])

    def test_a_deleted_row_is_gone_at_once(self):
        # Bug: deletes never cleared the cache.
        keyword = PlainTextKeyword.objects.filter(is_active=True).order_by("id").first()
        get_plain_text_keywords()
        keyword.delete()
        self.assertNotIn(keyword.keyword, get_plain_text_keywords().get(keyword.concern_key, []))


class SecondWorkerSeesNewContentTest(SeededTestCase):
    def test_a_bump_from_another_worker_invalidates_this_workers_entry(self):
        key = Ingredient.objects.order_by("id").values_list("key", flat=True).first()
        before = get_ingredient_db()[key]["label"]
        # Another worker changes the row (no signal in this process) and bumps the shared version.
        Ingredient.objects.filter(key=key).update(label="ARC-1 new label")
        self.assertEqual(get_ingredient_db()[key]["label"], before)  # this worker's entry is still cached
        content_cache.bump_content_version()
        self.assertEqual(get_ingredient_db()[key]["label"], "ARC-1 new label")

    def test_version_survives_eviction_without_reusing_old_keys(self):
        first = content_cache.content_version()
        cache.delete(content_cache.CONTENT_VERSION_KEY)  # evicted
        self.assertNotEqual(content_cache.content_version(), first)

    def test_bump_increases_the_version(self):
        first = content_cache.content_version()
        content_cache.bump_content_version()
        self.assertGreater(content_cache.content_version(), first)


class CacheSettingsTest(SimpleTestCase):
    KEY = {"DJANGO_SECRET_KEY": "x" * 50}

    def _backend(self, env):
        result = _settings_probe(dict(self.KEY, **env), "s.CACHES['default']['BACKEND']")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_backend_from_env(self):
        self.assertEqual(self._backend({}), "django.core.cache.backends.db.DatabaseCache")
        self.assertEqual(self._backend({"DJANGO_DEBUG": "1"}), "django.core.cache.backends.locmem.LocMemCache")
        self.assertEqual(self._backend({"REDIS_URL": "redis://example:6379/0"}), "django.core.cache.backends.redis.RedisCache")
        self.assertEqual(self._backend({"DJANGO_CACHE": "locmem"}), "django.core.cache.backends.locmem.LocMemCache")
        self.assertNotEqual(_settings_probe(dict(self.KEY, DJANGO_CACHE="memcached"), "1").returncode, 0)

    def test_redis_location_comes_from_env(self):
        result = _settings_probe(dict(self.KEY, REDIS_URL="redis://example:6379/0"), "s.CACHES['default']['LOCATION']")
        self.assertEqual(result.stdout.strip(), "redis://example:6379/0")


class ReviewFollowUpTest(SeededTestCase):
    """ARC-1 django review: once-per-transaction bumps, the after-commit bump, one version read per request."""

    def test_after_commit_bump_runs_once_per_transaction(self):
        from skin.apps import _bump_after_commit
        for row in PlainTextKeyword.objects.order_by("id")[:3]:
            row.save()
        queued = [func for _, func, _ in connection.run_on_commit if func is _bump_after_commit]
        self.assertEqual(len(queued), 1)
        before = content_cache.content_version()
        queued[0]()
        self.assertGreater(content_cache.content_version(), before)

    def test_content_models_cover_what_db_access_reads(self):
        from django.apps import apps as django_apps
        from django.db import models as dj_models

        from skin import db_access
        from skin.apps import CONTENT_MODELS, NOT_CONTENT
        read = {name for name, obj in vars(db_access).items() if isinstance(obj, type) and issubclass(obj, dj_models.Model)}
        # Sprint 6 P-1: event rows that point at content (ProductClick) are listed in NOT_CONTENT on purpose.
        children = {model.__name__ for model in django_apps.get_app_config("skin").get_models()
                    if any(isinstance(f, dj_models.ForeignKey) and f.related_model.__name__ in read for f in model._meta.fields)
                    and model.__name__ not in NOT_CONTENT}
        self.assertLessEqual(read | children, set(CONTENT_MODELS))

    def test_version_is_read_once_per_request(self):
        from skin.content_cache import ContentVersionMiddleware
        calls = []

        def view(request):
            with mock.patch.object(content_cache.cache, "get", wraps=content_cache.cache.get) as spy:
                get_ingredient_db()
                get_plain_text_keywords()
                calls.extend(c.args[0] for c in spy.call_args_list)
            return None

        ContentVersionMiddleware(view)(RequestFactory().get("/"))
        self.assertEqual(calls.count(content_cache.CONTENT_VERSION_KEY), 1)

    def test_throttles_use_the_shared_cache(self):
        from skin.throttles import AnonymousSaveThrottle
        self.assertIs(AnonymousSaveThrottle.cache, cache)  # Django's default cache: shared when ARC-1's backend is


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "arc1_test_cache"}})
class DatabaseCacheTest(TestCase):
    """The production fallback backend: bumps work on a missing key, and a missing table never raises."""

    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command
        call_command("createcachetable", verbosity=0)  # before seeding: the seed bumps the version
        call_command("load_initial_data", verbosity=0)

    def test_bump_and_read(self):
        content_cache.cache.delete(content_cache.CONTENT_VERSION_KEY)
        first = content_cache.bump_content_version()
        self.assertEqual(content_cache.content_version(), first)
        self.assertGreater(content_cache.bump_content_version(), first)
        key = Ingredient.objects.order_by("id").values_list("key", flat=True).first()
        self.assertIn(key, get_ingredient_db())

    @override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "no_such_table"}})
    def test_missing_table_does_not_break_the_transaction(self):
        with self.assertLogs("skin.content_cache", level="ERROR"):
            self.assertIsNone(content_cache.bump_content_version())
        self.assertTrue(Ingredient.objects.exists())  # the surrounding transaction still works
