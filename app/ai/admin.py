from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from .models import AICallLog, AITask, Suggestion


@admin.register(AITask)
class AITaskAdmin(admin.ModelAdmin):
    list_display = ("key", "provider", "model", "enabled", "disabled_reason", "daily_limit_per_user", "monthly_budget_usd", "updated_at")
    list_filter = ("provider", "enabled")
    readonly_fields = ("updated_at",)


@admin.register(AICallLog)
class AICallLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "task", "provider", "model", "outcome", "schema_ok", "input_tokens", "output_tokens", "cost_usd", "latency_ms")
    list_filter = ("task", "provider", "outcome")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        # The log is the spend and limit history (review H2). Old rows go only through purge_ai_logs.
        return False


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    """
    The review queue. Approving records the decision; content changes are then
    applied through the normal content path (content_sync or a data migration
    plus load_initial_data). PROVISIONAL: no automatic appliers until the first
    real content task exists.
    """

    list_display = ("created_at", "kind", "target", "proposed_text", "status", "reviewed_by", "reviewed_at")
    list_filter = ("status", "kind", "task")
    # Decisions only through the actions below (each one logged), never by editing the form.
    readonly_fields = ("task", "kind", "target", "proposed", "status", "created_at", "reviewed_by", "reviewed_at")
    actions = ("approve", "reject")

    def has_add_permission(self, request):
        return False

    @admin.display(description="Proposed")
    def proposed_text(self, suggestion):
        """HD-7: what is proposed, readable in the list (a Bangla text, a tag), so it can be approved without opening each one."""
        value = suggestion.proposed
        if isinstance(value, dict):
            value = value.get("text") or value.get("value") or ", ".join(f"{k}: {v}" for k, v in value.items())
        text = str(value)
        return text if len(text) <= 120 else text[:119] + "…"

    def _review(self, request, queryset, status):
        if not self.has_change_permission(request):
            raise PermissionDenied
        count = 0
        for suggestion in queryset.filter(status="pending"):
            suggestion.status = status
            suggestion.reviewed_by = request.user
            suggestion.reviewed_at = timezone.now()
            suggestion.save(update_fields=["status", "reviewed_by", "reviewed_at"])
            self.log_change(request, suggestion, f"Marked {status}.")
            count += 1
        self.message_user(request, f"{count} suggestion(s) marked {status}.", messages.SUCCESS)

    @admin.action(description="Approve the selected pending suggestions", permissions=["change"])
    def approve(self, request, queryset):
        self._review(request, queryset, "approved")

    @admin.action(description="Reject the selected pending suggestions", permissions=["change"])
    def reject(self, request, queryset):
        self._review(request, queryset, "rejected")
