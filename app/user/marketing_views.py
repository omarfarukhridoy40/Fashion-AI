"""DF-4 (decision N-7): account settings (the marketing box), the signed opt-out link, and the staff CSV of opted-in emails."""

import csv

from django.contrib import messages
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.contenttypes.models import ContentType
from django.conf import settings
from django.http import StreamingHttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET, require_http_methods

from . import marketing
from .forms import MarketingOptInForm
from .models import User


def _no_store(response):
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_http_methods(["GET", "POST"])
def account_settings(request):
    """Turn marketing on (tick the box and save) or off (one button)."""
    user = request.user
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "off":
            marketing.opt_out(user)
            messages.success(request, _("Skin tips and offers are off. We won't email them to you."))
        elif action == "on":
            form = MarketingOptInForm(request.POST, prefix="marketing")
            if form.is_valid() and form.cleaned_data["opt_in"]:
                marketing.opt_in(user)
                messages.success(request, _("Skin tips and offers are on. You can turn them off here at any time."))
            else:
                messages.info(request, _("Nothing changed. Tick the box to get skin tips and offers."))
        return redirect("account_settings")
    from skin.progress import local_date

    context = {
        "marketing_form": None if user.marketing_opt_in else MarketingOptInForm(prefix="marketing"),
        "opted_in_on": local_date(user.marketing_opt_in_at) if user.marketing_opt_in and user.marketing_opt_in_at else None,
    }
    return _no_store(render(request, "accounts/settings.html", context))


@require_http_methods(["GET", "POST"])
def unsubscribe(request, token):
    """
    The opt-out link in later emails. GET only asks (mail scanners follow links); POST turns marketing off, no login.
    Every token, valid, tampered or for a deleted account, gets the same page: it never tells whether an account exists.
    """
    done = request.method == "POST"
    if done:
        pk = marketing.pk_from_token(token)
        if pk is not None:
            marketing.opt_out_pk(pk)
    response = _no_store(render(request, "accounts/unsubscribe.html", {"done": done}))
    response["Referrer-Policy"] = "no-referrer"          # the token never leaves in a Referer header
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


class _Echo:
    """A file-like object whose write() returns the line, for csv.writer inside a streamed response."""

    def write(self, value):
        return value


def csv_max_rows():
    """Security review S5: at most this many rows per download (settings.MARKETING_CSV_MAX_ROWS)."""
    return int(getattr(settings, "MARKETING_CSV_MAX_ROWS", 50000))


@staff_member_required
@permission_required("user.export_marketing", raise_exception=True)
@require_GET
def staff_marketing_csv(request):
    """
    Staff with the user.export_marketing permission (or a superuser; security review S5) only: the opted-in emails (no
    names), streamed and capped at csv_max_rows(). Every download is logged (admin history and the user.marketing log).
    """
    limit = csv_max_rows()
    count = min(marketing.opted_in_queryset().count(), limit)
    LogEntry.objects.create(user=request.user, content_type=ContentType.objects.get_for_model(User), object_id=None,
                            object_repr="marketing opt-in CSV", action_flag=CHANGE,
                            change_message=f"Downloaded the marketing opt-in CSV ({count} rows).")
    marketing.logger.info("marketing opt-in CSV downloaded by staff user %s (%d rows)", request.user.pk, count)
    writer = csv.writer(_Echo())

    def lines():
        yield writer.writerow(["email", "opted_in_at", "text_version"])
        for email, opted_in_at, version in marketing.opted_in_queryset()[:limit].iterator(chunk_size=2000):
            yield writer.writerow([marketing.csv_cell(email), marketing.csv_cell(opted_in_at.isoformat() if opted_in_at else ""),
                                   marketing.csv_cell(version)])

    stamp = timezone.localdate().isoformat()
    response = StreamingHttpResponse(lines(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="marketing-opt-ins-{stamp}.csv"'
    return _no_store(response)
