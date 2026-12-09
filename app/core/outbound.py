"""
ARC-2 (ARCHITECTURE.md §4): one helper for every outbound HTTP call (AI
providers, later payments).

- 3 s to connect, 20 s to read, and 25 s in total for the whole call with its
  retries (below gunicorn's 30 s timeout, so a slow provider can't hold a
  thread past it).
- 2 retries with backoff, only for calls that are safe to repeat (GET/HEAD, or
  safe=True), and only on connection errors, 5xx, 408 and 429 answers.
- A circuit breaker per provider: after 5 failures within a minute the provider
  is skipped for 30 s, in every worker (the counts live in the shared cache).
  The failure count outlives the open period, so a provider that is still down
  re-opens the circuit on its next failure.
- https only (certificates verified), except plain http to this machine (tests,
  a local model server). Answers over 5 MB are refused.
- No provider error text ever reaches users: callers get OutboundError with a
  generic message; the detail goes to the log.
"""

import http.client
import json
import logging
import ssl
import time
from urllib.parse import urlsplit

from django.core.cache import cache

logger = logging.getLogger(__name__)

CONNECT_TIMEOUT = 3
READ_TIMEOUT = 20
TOTAL_DEADLINE = 25
MAX_RESPONSE_BYTES = 5 * 1024 * 1024
RETRY_STATUSES = (408, 429)
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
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
    if parts.scheme == "https":
        conn = http.client.HTTPSConnection(parts.hostname, parts.port, timeout=connect_timeout, context=ssl.create_default_context())
    elif parts.scheme == "http" and parts.hostname in LOCAL_HOSTS:
        conn = http.client.HTTPConnection(parts.hostname, parts.port, timeout=connect_timeout)
    else:
        raise ValueError("outbound calls must use https")
    try:
        conn.connect()
        conn.sock.settimeout(read_timeout)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError("answer too large")
        return response.status, raw
    finally:
        conn.close()


def request_json(provider, method, url, payload=None, headers=None, safe=None, *,
                 connect_timeout=CONNECT_TIMEOUT, read_timeout=READ_TIMEOUT, retries=RETRIES, deadline=TOTAL_DEADLINE,
                 sleep=time.sleep, clock=time.monotonic):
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
    end = clock() + deadline
    for attempt in range(attempts):
        if attempt:
            pause = BACKOFF_SECONDS * (2 ** (attempt - 1))
            if clock() + pause >= end:
                break
            sleep(pause)
        remaining = end - clock()
        if remaining <= 0:
            break
        try:
            status, raw = _send(method, url, body, all_headers, min(connect_timeout, remaining), min(read_timeout, remaining))
        except (OSError, http.client.HTTPException, ValueError, UnicodeError) as exc:
            last_error = OutboundError(f"{provider}: {type(exc).__name__}")
            continue
        if status >= 500 or status in RETRY_STATUSES:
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
    if last_error is None:
        last_error = OutboundError(f"{provider}: deadline")
    _record_failure(provider)
    logger.warning("outbound %s %s failed: %s", provider, method, last_error.detail)
    raise last_error
