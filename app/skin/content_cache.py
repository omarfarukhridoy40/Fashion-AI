"""
ARC-1: content-version cache invalidation (docs/ARCHITECTURE.md §3).

db_access caches the engine's content (ingredients, keywords, masks, ...). In
production several workers share one cache (Redis or the database cache), so
deleting keys from one worker is not enough on its own, and a per-process cache
would keep stale clinical content in the other workers. Instead every content
save or delete bumps one version number held in the shared cache, and every
db_access key includes it: the next request in any worker misses the old entry
and reads the database.

The version is read once per request (ContentVersionMiddleware), not once per
db_access getter, so an engine run costs one extra cache read, not nine.

This module never imports models, so data migrations can use it.
"""

import logging
import pickle
import threading
import time
from contextvars import ContextVar

from django.core.cache import cache
from django.db import DatabaseError, transaction

logger = logging.getLogger(__name__)

CONTENT_VERSION_KEY = "content_version"

# Per-request memo of the version: a dict while a request is running, else None.
_request_memo = ContextVar("content_version_memo", default=None)


# The highest version this process has seen: a version re-created after an
# eviction must not reuse it, even within the same millisecond.
_last_seen = {"version": 0}


def _fresh_version():
    # Milliseconds: larger than any earlier version, so a version that was
    # evicted can't come back and match old cached entries.
    return max(int(time.time() * 1000), _last_seen["version"] + 1)


def _seen(version):
    if version is not None and int(version) > _last_seen["version"]:
        _last_seen["version"] = int(version)
    return version


def content_version():
    """The current content version (created on first use, kept with no expiry)."""
    memo = _request_memo.get()
    if memo is not None and "version" in memo:
        return memo["version"]
    version = cache.get(CONTENT_VERSION_KEY)
    if version is None:
        cache.add(CONTENT_VERSION_KEY, _fresh_version(), timeout=None)
        version = cache.get(CONTENT_VERSION_KEY)
    if version is None:
        version = _fresh_version()
    _seen(version)
    if memo is not None:
        memo["version"] = version
    return version


def bump_content_version():
    """
    Make every cached content entry stale, in every worker. Returns the new version.

    The new value is max(old + 1, now in ms): always larger than before, and two
    bumps a moment apart (before and after a commit) get different values even on
    a cache whose incr is not atomic (the database cache). Never raises: a cache
    error is logged (a missing cache table must not abort a data migration).
    """
    try:
        # A savepoint: with the database cache, a failed query must not abort
        # the caller's transaction (a data migration).
        with transaction.atomic():
            old = cache.get(CONTENT_VERSION_KEY) or 0
            version = max(int(old) + 1, _fresh_version())
            cache.set(CONTENT_VERSION_KEY, version, timeout=None)
        _seen(version)
    except DatabaseError:
        logger.exception("content version bump failed")
        return None
    memo = _request_memo.get()
    if memo is not None:
        memo["version"] = version
    return version


def versioned_key(name):
    """The cache key for one content table at the current version."""
    return f"content:{name}:v{content_version()}"


# ARC-2: a per-process copy of the content entries for the current version only.
# With the database cache every shared-cache read is a query (about 14 per engine
# run); this keeps it to the one version read per request. It can't go stale: the
# keys carry the version, and a bump in any worker changes the version, so the
# next request here misses and reads the shared cache again. Values are kept
# pickled, so each caller gets its own copy (like the shared cache gives).
_local = {"version": None, "entries": {}}
_local_lock = threading.Lock()


def _key_version(key):
    return key.rsplit(":v", 1)[-1]


def content_get(key):
    """A content entry from this process, else the shared cache. None on a miss."""
    version = _key_version(key)
    with _local_lock:
        if _local["version"] == version and key in _local["entries"]:
            return pickle.loads(_local["entries"][key])
    value = cache.get(key)
    if value is not None:
        _remember(key, version, value)
    return value


def content_set(key, value, timeout=3600):
    cache.set(key, value, timeout=timeout)
    _remember(key, _key_version(key), value)


def _remember(key, version, value):
    with _local_lock:
        if _local["version"] != version:
            _local["version"] = version
            _local["entries"] = {}
        _local["entries"][key] = pickle.dumps(value, pickle.HIGHEST_PROTOCOL)


def clear_local_content():
    """Forget this process's copies (tests; the version check makes it unnecessary otherwise)."""
    with _local_lock:
        _local["version"] = None
        _local["entries"] = {}


class ContentVersionMiddleware:
    """Read the content version at most once per request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = _request_memo.set({})
        try:
            return self.get_response(request)
        finally:
            _request_memo.reset(token)
