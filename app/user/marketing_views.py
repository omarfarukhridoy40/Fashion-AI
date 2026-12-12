"""DF-4 (decision N-7): account settings (the marketing box), the signed opt-out link, and the staff CSV of opted-in emails."""

import csv

from django.contrib import messages
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.contenttypes.models import ContentType
from django.http import HttpResponse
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


@staff_member_required
@require_GET
def staff_marketing_csv(request):
    """Staff only: the opted-in emails (no names). Every download is logged (admin history and the user.marketing log)."""
    rows = marketing.opted_in_rows()
    LogEntry.objects.create(user=request.user, content_type=ContentType.objects.get_for_model(User), object_id=None,
                            object_repr="marketing opt-in CSV", action_flag=CHANGE,
                            change_message=f"Downloaded the marketing opt-in CSV ({len(rows)} rows).")
    marketing.logger.info("marketing opt-in CSV downloaded by staff user %s (%d rows)", request.user.pk, len(rows))
    stamp = timezone.localdate().isoformat()
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="marketing-opt-ins-{stamp}.csv"'
    writer = csv.writer(response)
    writer.writerow(["email", "opted_in_at", "text_version"])
    for email, opted_in_at, version in rows:
        writer.writerow([marketing.csv_cell(email), marketing.csv_cell(opted_in_at.isoformat() if opted_in_at else ""),
                         marketing.csv_cell(version)])
    return _no_store(response)
