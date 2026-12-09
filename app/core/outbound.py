"""
ARC-2 (ARCHITECTURE.md §4): one helper for every outbound HTTP call (AI
providers, later payments).

- 3 s to connect, 20 s to read.
- 2 retries with backoff, only for calls that are safe to repeat (GET/HEAD, or
  safe=True), and only on connection errors and 5xx answers.
- A circuit breaker per provider: after 5 failures within a minute the provider
  is skipped for 30 s, in every worker (the counts live in the shared cache).
- No provider error text ever reaches users: callers get OutboundError with a
  generic message; the detail goes to the log.
"""

import http.client
import json
import logging
import time
from urllib.parse import urlsplit

from django.core.cache import cache

logger = logging.getLogger(__name__)

CONNECT_TIMEOUT = 3
READ_TIMEOUT = 20
RETRIES = 2
BACKOFF_SECONDS = 0.5
BREAKER_FAILURES = 5
BREAKER_WINDOW = 60
BREAKER_OPEN_SECONDS = 30
SAFE_METHODS = ("GET", "HEAD")
USER_MESSAGE = "That service isn't available right now. Please try again later."


class OutboundError(Exception):
    """A failed outbound call. str() is safe to show users; .detail is for logs only."""

    def __init__(self, detail="", status=None):
        super().__init__(USER_MESSAGE)
        self.detail = detail
        self.status = status


def _failures_key(provider):
    return f"outbound:{provider}:failures"


def _open_key(provider):
    return f"outbound:{provider}:open"


def breaker_open(provider):
    return bool(cache.get(_open_key(provider)))


def _record_failure(provider):
    key = _failures_key(provider)
    if cache.add(key, 1, timeout=BREAKER_WINDOW):
        failures = 1
    else:
        try:
            failures = cache.incr(key)
        except ValueError:
            cache.set(key, 1, timeout=BREAKER_WINDOW)
            failures = 1
    if failures >= BREAKER_FAILURES:
        cache.set(_open_key(provider), True, timeout=BREAKER_OPEN_SECONDS)
        logger.warning("outbound circuit open for %s", provider)


def _record_success(provider):
    cache.delete(_failures_key(provider))


def _send(method, url, body, headers, connect_timeout, read_timeout):
    """One HTTP exchange: (status, bytes). Separate connect and read timeouts."""
    parts = urlsplit(url)
    conn_class = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    conn = conn_class(parts.hostname, parts.port, timeout=connect_timeout)
    try:
        conn.connect()
        conn.sock.settimeout(read_timeout)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        return response.status, response.read()
    finally:
        conn.close()


def request_json(provider, method, url, payload=None, headers=None, safe=None, *,
                 connect_timeout=CONNECT_TIMEOUT, read_timeout=READ_TIMEOUT, retries=RETRIES, sleep=time.sleep):
    """
    Send a JSON request and return the decoded JSON answer.

    Raises OutboundError on any failure (open circuit, network error, non-2xx,
    bad JSON). Retries only when the call is safe to repeat.
    """
    method = method.upper()
    if breaker_open(provider):
        raise OutboundError(f"{provider}: circuit open")
    repeatable = method in SAFE_METHODS if safe is None else safe
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    all_headers = {"Accept": "application/json", **({"Content-Type": "application/json"} if body is not None else {}), **(headers or {})}
    attempts = 1 + (retries if repeatable else 0)
    last_error = None
    for attempt in range(attempts):
        if attempt:
            sleep(BACKOFF_SECONDS * (2 ** (attempt - 1)))
        try:
            status, raw = _send(method, url, body, all_headers, connect_timeout, read_timeout)
        except (OSError, http.client.HTTPException) as exc:
            last_error = OutboundError(f"{provider}: {type(exc).__name__}")
            continue
        if status >= 500:
            last_error = OutboundError(f"{provider}: HTTP {status}", status=status)
            continue
        if status >= 400:
            # The caller's request was refused: not the provider's health, so no breaker count.
            logger.warning("outbound %s %s answered %s", provider, method, status)
            raise OutboundError(f"{provider}: HTTP {status}", status=status)
        try:
            data = json.loads(raw.decode("utf-8")) if raw else None
        except (UnicodeDecodeError, ValueError):
            _record_failure(provider)
            raise OutboundError(f"{provider}: invalid JSON", status=status)
        _record_success(provider)
        return data
    _record_failure(provider)
    logger.warning("outbound %s %s failed: %s", provider, method, last_error.detail)
    raise last_error
