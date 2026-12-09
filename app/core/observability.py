"""
ARC-2 (ARCHITECTURE.md §9): error reporting through Sentry, only when
SENTRY_DSN is set (free tier, no account needed until then).

Health data must never leave the server: request bodies (quiz answers), cookies,
headers and user details are stripped from every event before it is sent.
"""

import logging

logger = logging.getLogger(__name__)


def scrub_event(event, hint=None):
    """Drop everything that could hold personal or health data from a Sentry event."""
    request = event.get("request")
    if isinstance(request, dict):
        for field in ("data", "cookies", "headers", "query_string", "env"):
            request.pop(field, None)
    event.pop("user", None)
    return event


def init_sentry(dsn, environment, release="", traces_sample_rate=0.0):
    """Start Sentry when a DSN is given and the SDK is installed. Returns True when started."""
    if not dsn:
        return False
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration
    except ImportError:
        logger.warning("SENTRY_DSN is set but sentry-sdk is not installed; error reporting is off.")
        return False
    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=release or None,
        integrations=[DjangoIntegration()],
        send_default_pii=False,
        traces_sample_rate=traces_sample_rate,
        before_send=scrub_event,
    )
    return True
