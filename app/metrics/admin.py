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


# HD-7 (Sprint 7): admin opens on the owner's weekly jobs (templates/admin/owner_index.html; steps in docs/OWNER_GUIDE.md).
admin.site.site_header = "Fashion AI: owner admin"
admin.site.site_title = "Fashion AI admin"
admin.site.index_title = "Start with your weekly jobs"
admin.site.index_template = "admin/owner_index.html"
