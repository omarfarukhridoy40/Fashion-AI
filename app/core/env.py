"""
OPS-0 / S-4: read settings from environment variables.

Small, pure helpers so the parsing rules are tested once (core/tests.py).
"""

import os

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off", ""}


def env_bool(name, default=False, environ=None):
    """True/False from 1/0, true/false, yes/no, on/off (any case). Unset -> default."""
    environ = os.environ if environ is None else environ
    raw = environ.get(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in _TRUE:
        return True
    if value in _FALSE:
        return False
    raise ValueError(f"{name} must be a boolean (1/0, true/false, yes/no, on/off), got {raw!r}")


def env_list(name, default=(), environ=None):
    """A comma-separated list with blanks dropped. Unset -> list(default)."""
    environ = os.environ if environ is None else environ
    raw = environ.get(name)
    if raw is None:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def env_int(name, default=0, environ=None):
    environ = os.environ if environ is None else environ
    raw = environ.get(name)
    return default if raw in (None, "") else int(raw)
