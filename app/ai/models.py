"""
AI-0 (ARCHITECTURE.md §5): configuration, call log and review queue for the AI layer.

- AITask: one row per task (face_read, translate_draft, ...), admin-editable.
  API keys never live here: a task names the environment variable that holds one.
- AICallLog: every call, with no personal content (the caller is a keyed hash).
- Suggestion: content work the AI proposes; a human approves or rejects it.
"""

from decimal import Decimal

from django.conf import settings
from django.core.cache import cache
from django.core.validators import RegexValidator
from django.db import models, transaction

PROVIDERS = [
    ("fake", "Fake (tests and development)"),
    ("anthropic", "Anthropic (not built yet)"),
    ("openai", "OpenAI (not built yet)"),
    ("gemini", "Gemini (not built yet)"),
    ("openai_compatible", "OpenAI-compatible (not built yet)"),
]


# Bump when AITask's cached snapshot changes shape (a deploy then ignores old entries).
TASK_SNAPSHOT_VERSION = 1


def task_cache_key(key):
    return f"ai:task:v{TASK_SNAPSHOT_VERSION}:{key}"


# Review M8: only variables meant for AI keys can be named, never SECRET_KEY or DATABASE_URL.
api_key_env_validator = RegexValidator(r"^AI_KEY_[A-Z0-9_]+$", "Use an environment variable whose name starts with AI_KEY_.")


class AITask(models.Model):
    key = models.SlugField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    provider = models.CharField(max_length=30, choices=PROVIDERS, default="fake")
    model = models.CharField(max_length=100, blank=True, help_text="Provider model name; blank for the fake provider.")
    fallback_provider = models.CharField(max_length=30, choices=PROVIDERS, blank=True)
    fallback_model = models.CharField(max_length=100, blank=True)
    enabled = models.BooleanField(default=False, help_text="Per-task kill switch (AI_ENABLED is the global one).")
    disabled_reason = models.CharField(max_length=200, blank=True, help_text="Set when the task switched itself off (budget).")
    prompt_version = models.CharField(max_length=30, default="1")
    schema_version = models.CharField(max_length=30, default="1")
    allows_photos = models.BooleanField(default=False, help_text="May this task receive a photo?")
    allows_personal_data = models.BooleanField(default=False, help_text="May this task receive personal data?")
    daily_limit_per_user = models.PositiveIntegerField(default=0, help_text="Calls per user per day; 0 = no limit.")
    monthly_budget_usd = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0"),
                                             help_text="Paid providers only. 0 = no paid calls at all.")
    estimated_cost_usd = models.DecimalField(max_digits=8, decimal_places=4, default=Decimal("0"),
                                             help_text="Reserved per paid call before it runs, so concurrent calls can't overshoot the budget.")
    max_tokens = models.PositiveIntegerField(default=1024)
    api_key_env = models.CharField(max_length=100, blank=True, validators=[api_key_env_validator],
                                   help_text="Name of the environment variable with the key (never the key), e.g. AI_KEY_ANTHROPIC.")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]
        verbose_name = "AI task"

    def __str__(self):
        return self.key

    def save(self, *args, **kwargs):
        if self.enabled:
            self.disabled_reason = ""  # a manual re-enable clears the budget note
        if kwargs.get("update_fields") is not None and self.enabled:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"disabled_reason"}
        super().save(*args, **kwargs)
        key = task_cache_key(self.key)
        cache.delete(key)
        transaction.on_commit(lambda: cache.delete(key))  # a reader may have re-cached the old row meanwhile

    def delete(self, *args, **kwargs):
        cache.delete(task_cache_key(self.key))
        return super().delete(*args, **kwargs)

    def snapshot(self):
        """What the cache keeps: plain values, never a pickled model instance."""
        return {field.attname: getattr(self, field.attname) for field in self._meta.concrete_fields}


class AICallLog(models.Model):
    OUTCOMES = [
        ("ok", "OK"),
        ("invalid_output", "Output did not match the schema"),
        ("error", "Provider error"),
        ("refused", "Refused by the data rules"),
        ("limit", "Per-user daily limit"),
        ("budget", "Monthly budget used up"),
        ("pending", "Running (cost reserved)"),
    ]

    # PROTECT: the log is the spend and limit history; deleting a task must not wipe it.
    task = models.ForeignKey(AITask, on_delete=models.PROTECT, related_name="calls")
    provider = models.CharField(max_length=30)
    model = models.CharField(max_length=100, blank=True)
    input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    cost_usd = models.DecimalField(max_digits=10, decimal_places=6, default=Decimal("0"))
    latency_ms = models.PositiveIntegerField(default=0)
    outcome = models.CharField(max_length=20, choices=OUTCOMES)
    schema_ok = models.BooleanField(default=False)
    # A keyed hash of the caller (for the daily limit); never the user id or any content.
    subject = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "AI call"
        indexes = [
            models.Index(fields=["task", "subject", "created_at"], name="ai_call_task_subject_idx"),
            models.Index(fields=["task", "created_at"], name="ai_call_task_created_idx"),
        ]


class Suggestion(models.Model):
    STATUSES = [("pending", "Pending review"), ("approved", "Approved"), ("rejected", "Rejected")]

    task = models.ForeignKey(AITask, on_delete=models.PROTECT, related_name="suggestions")
    kind = models.CharField(max_length=40, help_text="e.g. translation, product_tag, content")
    target = models.CharField(max_length=200, help_text="What it is about, e.g. skin.Ingredient:niacinamide:label_bn")
    proposed = models.JSONField()
    status = models.CharField(max_length=10, choices=STATUSES, default="pending", db_index=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "-created_at"]

    def __str__(self):
        return f"{self.kind}: {self.target} ({self.status})"
