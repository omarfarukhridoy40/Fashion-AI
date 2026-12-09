"""
AI-0 (ARCHITECTURE.md §5): the one way to call an AI task.

    run_task("face_read", inputs, user=request.user, has_photo=True, validate=validate_reply)

Checks, in order: the global AI_ENABLED switch, the task's own switch, its data
rules (photos, personal data), the per-user daily limit and, for paid
providers, the monthly budget (the task switches itself off when it is used
up). Then the provider runs, the fallback provider if that fails, and the
output must pass `validate` or nothing from it is used. Every attempt is
logged in AICallLog without any personal content. Provider error text never
reaches the caller.
"""

import hashlib
import hmac
import logging
import time
from decimal import Decimal

from django.conf import settings
from django.core.cache import cache
from django.db.models import Sum
from django.utils import timezone

from .models import AICallLog, AITask, task_cache_key
from .providers import ProviderUnavailable, get_provider

logger = logging.getLogger(__name__)

TASK_CACHE_SECONDS = 60
_MISSING = "missing"


class AIUnavailable(Exception):
    """AI is off, the task is off or missing, its budget is used up, or no provider is built."""


class AIRefused(AIUnavailable):
    """The task's data rules don't allow this input (a photo or personal data)."""


class AILimitReached(Exception):
    """The caller used up today's calls for this task."""


class AIProviderError(Exception):
    """Every provider failed. The message is generic; details are only in the log."""


class AIOutputError(ValueError):
    """The output did not pass validation; nothing from it may be used."""


def get_task(key):
    task = cache.get(task_cache_key(key))
    if task is None:
        task = AITask.objects.filter(key=key).first() or _MISSING
        cache.set(task_cache_key(key), task, TASK_CACHE_SECONDS)
    return None if task == _MISSING else task


def task_available(key):
    """True when the task may run (global switch, then the task's own). No query while AI is off."""
    if not getattr(settings, "AI_ENABLED", False):
        return False
    task = get_task(key)
    return bool(task and task.enabled)


def subject_for(user):
    """A keyed hash of the caller for the daily limit: not reversible without the secret key."""
    if user is None or not getattr(user, "is_authenticated", False):
        return ""
    return hmac.new(settings.SECRET_KEY.encode(), f"ai-subject:{user.pk}".encode(), hashlib.sha256).hexdigest()[:32]


def _log(task, provider, model, outcome, subject, result=None, latency_ms=0):
    AICallLog.objects.create(
        task=task, provider=provider, model=model or "", outcome=outcome, subject=subject, latency_ms=latency_ms,
        schema_ok=outcome == "ok",
        input_tokens=getattr(result, "input_tokens", 0), output_tokens=getattr(result, "output_tokens", 0),
        cost_usd=getattr(result, "cost_usd", Decimal("0")),
    )


def _month_spend(task):
    start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return task.calls.filter(created_at__gte=start).aggregate(total=Sum("cost_usd"))["total"] or Decimal("0")


def _switch_off_for_budget(task):
    task.enabled = False
    task.disabled_reason = f"Monthly budget used up on {timezone.now():%Y-%m-%d}."
    task.save(update_fields=["enabled", "disabled_reason", "updated_at"])
    logger.warning("AI task %s switched itself off: monthly budget used up", task.key)


def run_task(key, inputs, *, user=None, has_photo=False, has_personal_data=False, validate=None):
    if not getattr(settings, "AI_ENABLED", False):
        raise AIUnavailable("AI is turned off.")
    task = get_task(key)
    if task is None or not task.enabled:
        raise AIUnavailable(f"The {key} task is turned off.")
    subject = subject_for(user)

    if (has_photo and not task.allows_photos) or (has_personal_data and not task.allows_personal_data):
        _log(task, task.provider, task.model, "refused", subject)
        raise AIRefused(f"The {key} task may not receive this data.")

    if task.daily_limit_per_user and subject:
        day_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        used = task.calls.filter(subject=subject, created_at__gte=day_start, outcome__in=("ok", "invalid_output", "error")).count()
        if used >= task.daily_limit_per_user:
            _log(task, task.provider, task.model, "limit", subject)
            raise AILimitReached(f"Daily limit for {key} reached.")

    attempts = [(task.provider, task.model)]
    if task.fallback_provider:
        attempts.append((task.fallback_provider, task.fallback_model))
    unavailable = True
    for provider_name, model in attempts:
        try:
            provider = get_provider(provider_name)
        except ProviderUnavailable:
            logger.error("AI task %s: no adapter for provider %s", key, provider_name)
            continue
        if provider.paid and _month_spend(task) >= task.monthly_budget_usd:
            _log(task, provider_name, model, "budget", subject)
            _switch_off_for_budget(task)
            break
        unavailable = False
        started = time.monotonic()
        try:
            result = provider.run(task, inputs)
        except Exception as exc:  # noqa: BLE001 - provider text never leaves the log
            _log(task, provider_name, model, "error", subject, latency_ms=int((time.monotonic() - started) * 1000))
            logger.warning("AI task %s: provider %s failed: %s", key, provider_name, type(exc).__name__)
            continue
        latency_ms = int((time.monotonic() - started) * 1000)
        try:
            output = validate(result.output) if validate else result.output
        except ValueError:
            _log(task, provider_name, model, "invalid_output", subject, result, latency_ms)
            raise AIOutputError(f"The {key} output did not match its schema.")
        _log(task, provider_name, model, "ok", subject, result, latency_ms)
        return output
    if unavailable:
        raise AIUnavailable(f"The {key} task has no working provider.")
    raise AIProviderError(f"The {key} task could not be completed.")
