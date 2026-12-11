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


# HD-8 (security pass M6): the admin login (where payments are confirmed) gets the web login's limit on wrong passwords:
# 5 per email in 15 minutes, 30 per address in an hour; a locked attempt never reaches the password check.
_admin_login = admin.site.login


def _limited_admin_login(request, extra_context=None):
    from core.errors import too_many_requests
    from skin.throttles import client_ident, rate_count, rate_used
    from user.views import LOGIN_FAILURES_PER_ADDRESS, LOGIN_FAILURES_PER_EMAIL, login_rate_keys

    if request.method != "POST":
        return _admin_login(request, extra_context)
    email_key, ip_key = login_rate_keys(request.POST.get("username"), client_ident(request))
    for key, (limit, window) in ((email_key, LOGIN_FAILURES_PER_EMAIL), (ip_key, LOGIN_FAILURES_PER_ADDRESS)):
        if rate_used(key) >= limit:
            return too_many_requests(request, retry_after=window)
    response = _admin_login(request, extra_context)
    # Review M1: judge this attempt by its answer (a successful admin login redirects), never by who was already signed in,
    # so a signed-in staff member guessing another account's password is counted too.
    if response.status_code != 302:
        rate_count(email_key, LOGIN_FAILURES_PER_EMAIL[1])
        rate_count(ip_key, LOGIN_FAILURES_PER_ADDRESS[1])
    return response


admin.site.login = _limited_admin_login
