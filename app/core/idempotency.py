"""
ARC-2 (ARCHITECTURE.md §4): `Idempotency-Key` on API POSTs that create things.

Phones on flaky networks retry. With the same key, the same caller and the same
body, a retry gets the first answer again instead of running a second time (no
second profile, later no second booking). The same key with a different body is
refused (422); a retry while the first call is still running is refused (409).

Answers are kept for 1 hour in the shared cache (ARC-1): long enough for a
phone's retries, short enough not to hold health results longer than needed. Only the JSON body
and status are stored, keyed by a hash, so the key itself is never logged.
"""

import functools
import hashlib
import json

from django.core.cache import cache
from django.utils import translation
from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import BaseThrottle

HEADER = "HTTP_IDEMPOTENCY_KEY"
TTL_SECONDS = 60 * 60
# Longer than any request can run (gunicorn kills a worker after 30 s).
LOCK_SECONDS = 90
MAX_KEY_LENGTH = 255


def _body_fingerprint(data):
    """A hash of the whole body. Form bodies keep every value of multi-value fields (getlist rule)."""
    if hasattr(data, "lists"):
        data = {key: values for key, values in data.lists()}
    try:
        body = json.dumps(data, sort_keys=True, default=str)
    except (TypeError, ValueError):
        body = repr(data)
    return _digest(body)


def _replay(stored, fingerprint):
    if stored["fingerprint"] != fingerprint:
        return Response({"detail": "This Idempotency-Key was used with a different request."},
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    response = Response(stored["data"], status=stored["status"])
    response["Idempotent-Replayed"] = "true"
    return response


def _caller(request):
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        return f"user:{user.pk}"
    return f"anon:{BaseThrottle().get_ident(request)}"


def _digest(*parts):
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def idempotent(view_method):
    """Decorator for an APIView method (post). No header: runs as usual."""

    @functools.wraps(view_method)
    def wrapper(self, request, *args, **kwargs):
        key = request.META.get(HEADER, "").strip()
        if not key:
            return view_method(self, request, *args, **kwargs)
        if len(key) > MAX_KEY_LENGTH:
            return Response({"detail": "Idempotency-Key is too long."}, status=status.HTTP_400_BAD_REQUEST)
        # Anonymous callers are told apart by address (NUM_PROXIES must match the proxies in front).
        slot = _digest(_caller(request), request.method, request.path, key)
        # I18N-2: the answer is in the request's language, so a retry in another
        # language is a different request (422), never a replay in the wrong language.
        fingerprint = _digest(_body_fingerprint(request.data), translation.get_language() or "")
        stored = cache.get(f"idem:{slot}")
        if stored is not None:
            return _replay(stored, fingerprint)
        if not cache.add(f"idem-lock:{slot}", True, timeout=LOCK_SECONDS):
            return Response({"detail": "A request with this Idempotency-Key is still running."}, status=status.HTTP_409_CONFLICT)
        try:
            # The first request may have finished between the check above and taking the lock.
            stored = cache.get(f"idem:{slot}")
            if stored is not None:
                return _replay(stored, fingerprint)
            response = view_method(self, request, *args, **kwargs)
            # Only answers that did something are replayed; an error may be retried with the same key.
            if 200 <= response.status_code < 300:
                cache.set(f"idem:{slot}", {"fingerprint": fingerprint, "status": response.status_code, "data": response.data},
                          timeout=TTL_SECONDS)
            return response
        finally:
            cache.delete(f"idem-lock:{slot}")

    return wrapper
