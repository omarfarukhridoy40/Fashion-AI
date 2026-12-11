"""
ARC-2 (ARCHITECTURE.md §9): error reporting through Sentry, only when
SENTRY_DSN is set (free tier, no account needed until then).

Health data must never leave the server: request bodies (quiz answers), cookies,
headers and user details are stripped from every event before it is sent.
"""

import logging

logger = logging.getLogger(__name__)


def scrub_event(event, hint=None):
    """
    Drop everything that could hold personal or health data from a Sentry event
    (also used for transactions): the request body, cookies, headers and query
    string, user details, breadcrumbs, extra data and every stack frame's local
    variables (a crash inside the engine would otherwise ship the quiz answers).
    """
    request = event.get("request")
    if isinstance(request, dict):
        for field in ("data", "cookies", "headers", "query_string", "env"):
            request.pop(field, None)
    for field in ("user", "breadcrumbs", "extra"):
        event.pop(field, None)
    for exception in (event.get("exception") or {}).get("values") or []:
        # Security review L1: an exception's message can quote the input (a quiz
        # answer, free text). The type and the stack are enough to find the bug.
        if exception.get("value"):
            exception["value"] = "[scrubbed]"
        for frame in (exception.get("stacktrace") or {}).get("frames") or []:
            frame.pop("vars", None)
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
        include_local_variables=False,
        include_source_context=False,
        max_request_body_size="never",
        traces_sample_rate=traces_sample_rate,
        before_send=scrub_event,
        before_send_transaction=scrub_event,
    )
    return True
