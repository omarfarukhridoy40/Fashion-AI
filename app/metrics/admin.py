from django.contrib import admin

from .models import DailyEventCount


@admin.register(DailyEventCount)
class DailyEventCountAdmin(admin.ModelAdmin):
    list_display = ("day", "name", "count")
    list_filter = ("name",)
    date_hierarchy = "day"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False                     # review L4: counts are a record, not editable
