"""
AI-0 (ARCHITECTURE.md §5): the one way to call an AI task.

    run_task("face_read", inputs, user=request.user, has_photo=True, validate=validate_reply)

Checks, in order: the global AI_ENABLED switch, the task's own switch, its data
rules (photos, personal data), the per-user daily limit and, for paid
providers, the monthly budget. A paid call first reserves its estimated cost
in a pending log row while holding a lock on the task row, so concurrent calls
can't overshoot the budget; the task switches itself off when the budget is
used up. Then the provider runs (the fallback provider if that fails or is
over budget), and the output must pass `validate` or nothing from it is used.
Every attempt is logged in AICallLog without any personal content. Provider
error text never reaches the caller.

Days and months are counted in Dhaka time.
"""

import logging
import time
from decimal import Decimal
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import AICallLog, AITask, task_cache_key
from .providers import ProviderUnavailable, get_provider

logger = logging.getLogger(__name__)

TASK_CACHE_SECONDS = 60
LOCAL_TZ = ZoneInfo("Asia/Dhaka")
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
    """A read-only snapshot of the task (cached as plain values, never a pickled model)."""
    data = cache.get(task_cache_key(key))
    if data is None:
        row = AITask.objects.filter(key=key).first()
        data = row.snapshot() if row else _MISSING
        cache.set(task_cache_key(key), data, TASK_CACHE_SECONDS)
    return None if data == _MISSING else SimpleNamespace(**data)


def task_available(key):
    """True when the task may run (global switch, then the task's own). No query while AI is off."""
    if not getattr(settings, "AI_ENABLED", False):
        return False
    task = get_task(key)
    return bool(task and task.enabled)


def subject_for(user):
    """A keyed hash of the caller for the daily limit (own key purpose; not reversible without the secret key)."""
    if user is None or not getattr(user, "is_authenticated", False):
        return ""
    return salted_hmac("fashion-ai.ai.subject", str(user.pk)).hexdigest()[:32]


def _local_start(month=False):
    now = timezone.now().astimezone(LOCAL_TZ)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start.replace(day=1) if month else start


def _log(task_id, provider, model, outcome, subject, result=None, latency_ms=0):
    return AICallLog.objects.create(
        task_id=task_id, provider=provider, model=model or "", outcome=outcome, subject=subject, latency_ms=latency_ms,
        schema_ok=outcome == "ok",
        input_tokens=getattr(result, "input_tokens", 0), output_tokens=getattr(result, "output_tokens", 0),
        cost_usd=getattr(result, "cost_usd", Decimal("0")),
    )


def _finish(row, outcome, result=None, latency_ms=0):
    row.outcome = outcome
    row.schema_ok = outcome == "ok"
    row.latency_ms = latency_ms
    row.input_tokens = getattr(result, "input_tokens", 0)
    row.output_tokens = getattr(result, "output_tokens", 0)
    # A failed call is charged what the provider reported (nothing, if it never answered).
    row.cost_usd = getattr(result, "cost_usd", Decimal("0"))
    row.save(update_fields=["outcome", "schema_ok", "latency_ms", "input_tokens", "output_tokens", "cost_usd"])


def _over_limit(task, subject):
    if not (task.daily_limit_per_user and subject):
        return False
    used = AICallLog.objects.filter(task_id=task.id, subject=subject, created_at__gte=_local_start(),
                                    outcome__in=("ok", "pending")).count()
    return used >= task.daily_limit_per_user


def _log_limit_once(task, subject):
    # One "limit" row per user per day: retries can't fill the table.
    if not AICallLog.objects.filter(task_id=task.id, subject=subject, created_at__gte=_local_start(), outcome="limit").exists():
        _log(task.id, task.provider, task.model, "limit", subject)


def _reserve_paid_call(task, provider_name, model, subject):
    """Lock the task row, check switch, limit and budget, and reserve the estimated cost. Returns the pending row or a reason."""
    with transaction.atomic():
        row = AITask.objects.select_for_update().get(pk=task.id)
        if not row.enabled:
            return "off"
        if _over_limit(row, subject):
            return "limit"
        spent = AICallLog.objects.filter(task_id=row.id, created_at__gte=_local_start(month=True)).aggregate(
            total=Sum("cost_usd"))["total"] or Decimal("0")
        if spent + row.estimated_cost_usd > row.monthly_budget_usd or row.monthly_budget_usd <= 0:
            _log(row.id, provider_name, model, "budget", subject)
            row.enabled = False
            row.save(update_fields=["enabled"])
            AITask.objects.filter(pk=row.id).update(disabled_reason=f"Monthly budget used up on {timezone.localdate():%Y-%m-%d}.")
            cache.delete(task_cache_key(row.key))
            logger.warning("AI task %s switched itself off: monthly budget used up", row.key)
            return "budget"
        pending = _log(row.id, provider_name, model, "pending", subject)
        pending.cost_usd = row.estimated_cost_usd
        pending.save(update_fields=["cost_usd"])
        return pending


def run_task(key, inputs, *, user=None, has_photo=False, has_personal_data=False, validate=None):
    if not getattr(settings, "AI_ENABLED", False):
        raise AIUnavailable("AI is turned off.")
    task = get_task(key)
    if task is None or not task.enabled:
        raise AIUnavailable(f"The {key} task is turned off.")
    subject = subject_for(user)

    if (has_photo and not task.allows_photos) or (has_personal_data and not task.allows_personal_data):
        _log(task.id, task.provider, task.model, "refused", subject)
        raise AIRefused(f"The {key} task may not receive this data.")

    if task.daily_limit_per_user and not subject:
        # Security review L2: the daily limit is per signed-in user; an anonymous
        # caller would never be counted, so a limited task refuses them.
        _log(task.id, task.provider, task.model, "refused", subject)
        raise AIRefused(f"The {key} task needs a signed-in user.")

    if _over_limit(task, subject):
        _log_limit_once(task, subject)
        raise AILimitReached(f"Daily limit for {key} reached.")

    attempts = [(task.provider, task.model)]
    if task.fallback_provider:
        attempts.append((task.fallback_provider, task.fallback_model))
    ran = False
    for provider_name, model in attempts:
        try:
            provider = get_provider(provider_name)
        except ProviderUnavailable:
            logger.error("AI task %s: no adapter for provider %s", key, provider_name)
            continue
        pending = None
        if provider.paid:
            pending = _reserve_paid_call(task, provider_name, model, subject)
            if pending == "limit":
                _log_limit_once(task, subject)
                raise AILimitReached(f"Daily limit for {key} reached.")
            if isinstance(pending, str):
                continue  # off or over budget: a free fallback may still run
        ran = True
        started = time.monotonic()
        try:
            result = provider.run(task, inputs)
        except Exception as exc:  # noqa: BLE001 - provider text never leaves the log
            latency_ms = int((time.monotonic() - started) * 1000)
            if pending:
                _finish(pending, "error", latency_ms=latency_ms)
            else:
                _log(task.id, provider_name, model, "error", subject, latency_ms=latency_ms)
            logger.warning("AI task %s: provider %s failed: %s", key, provider_name, type(exc).__name__)
            continue
        latency_ms = int((time.monotonic() - started) * 1000)
        try:
            output = validate(result.output) if validate else result.output
        except ValueError:
            outcome = "invalid_output"
        else:
            outcome = "ok"
        if pending:
            _finish(pending, outcome, result, latency_ms)
        else:
            _log(task.id, provider_name, model, outcome, subject, result, latency_ms)
        if outcome != "ok":
            raise AIOutputError(f"The {key} output did not match its schema.")
        return output
    if not ran:
        raise AIUnavailable(f"The {key} task has no working provider.")
    raise AIProviderError(f"The {key} task could not be completed.")
