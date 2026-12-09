from django.contrib import admin, messages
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


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    """
    The review queue. Approving records the decision; content changes are then
    applied through the normal content path (content_sync or a data migration
    plus load_initial_data). PROVISIONAL: no automatic appliers until the first
    real content task exists.
    """

    list_display = ("created_at", "task", "kind", "target", "status", "reviewed_by", "reviewed_at")
    list_filter = ("status", "kind", "task")
    readonly_fields = ("task", "kind", "target", "proposed", "created_at", "reviewed_by", "reviewed_at")
    actions = ("approve", "reject")

    def has_add_permission(self, request):
        return False

    def _review(self, request, queryset, status):
        count = queryset.filter(status="pending").update(status=status, reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f"{count} suggestion(s) marked {status}.", messages.SUCCESS)

    @admin.action(description="Approve the selected pending suggestions")
    def approve(self, request, queryset):
        self._review(request, queryset, "approved")

    @admin.action(description="Reject the selected pending suggestions")
    def reject(self, request, queryset):
        self._review(request, queryset, "rejected")
