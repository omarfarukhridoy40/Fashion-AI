"""
S-12 (Sprint 3 decision 8): a per-IP limit on anonymous web results that are saved.

The web confirm flow stores a consented anonymous result for 90 days. Without a
limit a script could fill the database. Over the limit the result is still shown,
but not saved. Signed-in users are not limited here. The count lives in the
default (shared) cache and keys on the client address the same way the API's
throttles do (NUM_PROXIES), so it holds across workers once ARC-1's shared cache
is in place.
"""

from rest_framework.request import Request
from rest_framework.throttling import SimpleRateThrottle


class AnonymousSaveThrottle(SimpleRateThrottle):
    scope = "anon_web_save"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


def anonymous_save_allowed(django_request):
    """True when this anonymous client may save one more result now (and counts it)."""
    return AnonymousSaveThrottle().allow_request(Request(django_request), None)


def click_counted(django_request, product_id):
    """P-1 review M3: True the first time this client opens this product link in 10 minutes (and remembers it)."""
    from django.core.cache import cache

    ident = AnonymousSaveThrottle().get_ident(Request(django_request))
    return cache.add(f"p1-click:{product_id}:{ident}", 1, timeout=600)


def client_ident(django_request):
    """The caller's address the way the API throttles see it (NUM_PROXIES)."""
    return AnonymousSaveThrottle().get_ident(Request(django_request))


def rate_used(key):
    """How many times `key` was counted in its current window (counts nothing)."""
    from django.core.cache import cache

    return cache.get(f"rate:{key}", 0)


def rate_count(key, window):
    """Count one use of `key` (a window starts with the first use)."""
    from django.core.cache import cache

    cache_key = f"rate:{key}"
    if not cache.add(cache_key, 1, timeout=window):
        try:
            cache.incr(cache_key)
        except ValueError:
            cache.add(cache_key, 1, timeout=window)


def rate_allowed(key, limit, window):
    """True while `key` has been used fewer than `limit` times in the current `window` seconds (and counts this use)."""
    from django.core.cache import cache

    cache_key = f"rate:{key}"
    if cache.add(cache_key, 1, timeout=window):
        return True
    try:
        return cache.incr(cache_key) <= limit
    except ValueError:          # expired between add and incr
        cache.add(cache_key, 1, timeout=window)
        return True
