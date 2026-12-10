"""API-1 security review H1: a per-account limit on password guesses."""

import hashlib
import re

from rest_framework.throttling import SimpleRateThrottle

_RATE = re.compile(r"^(\d+)/(\d*)([smhd])$")
_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


class LoginEmailThrottle(SimpleRateThrottle):
    """
    At most `login_email` token requests per email address (default 5 per 15
    minutes), whatever address they come from. The cache key is a hash, so the
    email itself is never stored in the cache.
    """

    scope = "login_email"

    def parse_rate(self, rate):
        # DRF only reads "5/m"; this also reads "5/15m".
        if rate is None:
            return None, None
        match = _RATE.match(rate)
        if not match:
            raise ValueError(f"Bad throttle rate {rate!r}")
        count, multiplier, unit = match.groups()
        return int(count), int(multiplier or 1) * _SECONDS[unit]

    def get_cache_key(self, request, view):
        data = request.data if isinstance(request.data, dict) else {}
        email = data.get("email")
        if not isinstance(email, str) or not email.strip():
            return None
        digest = hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()
        return self.cache_format % {"scope": self.scope, "ident": digest}


class WriteScopedThrottle(SimpleRateThrottle):
    """Sprint 5 security review M1: a per-user limit on one view's POSTs (GETs pass); the view sets `throttle_scope`."""

    def allow_request(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        self.scope = getattr(view, "throttle_scope", None)
        if not self.scope:
            return True
        self.rate = self.get_rate()
        self.num_requests, self.duration = self.parse_rate(self.rate)
        return super().allow_request(request, view)

    def get_cache_key(self, request, view):
        ident = request.user.pk if request.user and request.user.is_authenticated else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}

    def __init__(self):     # the rate is read per request from the view's scope
        pass
