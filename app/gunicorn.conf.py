"""
ARC-2 (ARCHITECTURE.md §3): gunicorn for a 512 MB instance.

2 workers × 4 threads (gthread: the work is mostly waiting on the database),
workers recycled after about 1,000 requests so slow leaks can't build up, and a
30 s timeout. Each value can be overridden from the environment.
"""

import os


def _int(name, default):
    raw = os.environ.get(name, "")
    return int(raw) if raw.strip() else default


bind = f"0.0.0.0:{_int('PORT', 8000)}"
worker_class = "gthread"
workers = _int("GUNICORN_WORKERS", 2)
threads = _int("GUNICORN_THREADS", 4)
max_requests = _int("GUNICORN_MAX_REQUESTS", 1000)
max_requests_jitter = _int("GUNICORN_MAX_REQUESTS_JITTER", 100)
timeout = _int("GUNICORN_TIMEOUT", 30)
graceful_timeout = 30
accesslog = None  # request lines come from core.middleware.RequestTimingMiddleware (no paths with values)
errorlog = "-"
