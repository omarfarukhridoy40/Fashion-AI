"""
ARC-1: content-version cache invalidation (docs/ARCHITECTURE.md §3).

db_access caches the engine's content (ingredients, keywords, masks, ...). In
production several workers share one cache (Redis or the database cache), so
deleting keys from one worker is not enough on its own, and a per-process cache
would keep stale clinical content in the other workers. Instead every content
save or delete bumps one version number held in the shared cache, and every
db_access key includes it: the next request in any worker misses the old entry
and reads the database.

This module never imports models, so data migrations can use it.
"""

import time

from django.core.cache import cache

CONTENT_VERSION_KEY = "content_version"


def _fresh_version():
    # A number larger than any earlier version, so a version that was evicted
    # can't come back and match old cached entries.
    return int(time.time() * 1000)


def content_version():
    """The current content version (created on first use, kept with no expiry)."""
    version = cache.get(CONTENT_VERSION_KEY)
    if version is None:
        cache.add(CONTENT_VERSION_KEY, _fresh_version(), timeout=None)
        version = cache.get(CONTENT_VERSION_KEY)
    return version if version is not None else _fresh_version()


def bump_content_version():
    """Make every cached content entry stale, in every worker. Returns the new version."""
    try:
        return cache.incr(CONTENT_VERSION_KEY)
    except ValueError:  # not set yet, or evicted
        version = _fresh_version()
        cache.set(CONTENT_VERSION_KEY, version, timeout=None)
        return version


def versioned_key(name):
    """The cache key for one content table at the current version."""
    return f"content:{name}:v{content_version()}"
