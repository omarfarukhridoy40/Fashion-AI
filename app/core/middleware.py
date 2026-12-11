"""
ARC-2 (ARCHITECTURE.md §9): request timing.

Logs one line per request: method, route pattern, status, duration and query
count. Never the path's values, the query string, headers or the body, so no
personal data reaches the log. A request slower than SLOW_REQUEST_MS also goes
to the "core.slow" logger.
"""

import logging
import time
from contextlib import ExitStack

from django.conf import settings
from django.db import connections

timing_log = logging.getLogger("core.timing")
slow_log = logging.getLogger("core.slow")


class _QueryCounter:
    def __init__(self):
        self.count = 0

    def __call__(self, execute, sql, params, many, context):
        self.count += 1
        return execute(sql, params, many, context)


class RequestTimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        counter = _QueryCounter()
        start = time.perf_counter()
        with ExitStack() as stack:
            for alias in connections:
                stack.enter_context(connections[alias].execute_wrapper(counter))
            response = self.get_response(request)
        duration_ms = (time.perf_counter() - start) * 1000
        match = getattr(request, "resolver_match", None)
        # The route pattern (e.g. "api/v1/me/profile/"), never the actual path.
        route = match.route if match is not None and match.route else "unmatched"
        fields = (request.method, route, response.status_code, duration_ms, counter.count)
        timing_log.info("%s %s %s %.1fms queries=%d", *fields)
        if duration_ms > getattr(settings, "SLOW_REQUEST_MS", 500):
            slow_log.warning("slow request %s %s %s %.1fms queries=%d", *fields)
        return response


class SignedInNoStoreMiddleware:
    """
    HD-4 (Sprint 7, L7): pages shown to a signed-in person hold their health data. Browsers must not keep them, so
    after logging out on a shared phone the back button can't show them. Public pages keep their own caching.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, "user", None)
        if (user is not None and user.is_authenticated and response.get("Content-Type", "").startswith("text/html")
                and "no-store" not in response.get("Cache-Control", "")):      # a view's own no-store stays as it is
            from django.utils.cache import add_never_cache_headers, patch_cache_control

            add_never_cache_headers(response)
            patch_cache_control(response, private=True)
        return response
