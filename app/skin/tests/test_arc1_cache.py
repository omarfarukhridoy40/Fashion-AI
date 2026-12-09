"""
ARC-1: a shared cache from the environment, and content-version invalidation.

Every content save or delete (admin, content_sync, load_initial_data, the
shell) bumps a content version held in the shared cache. db_access includes
that version in its keys, so every worker reads new content on its next
request and none can serve stale clinical content.
"""

from django.contrib.admin.sites import AdminSite
from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase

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
