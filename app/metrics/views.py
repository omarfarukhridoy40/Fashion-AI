from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .reports import clicks, report


@staff_member_required
def staff_metrics(request):
    """L-2: staff only. Daily counts for 30 days and the main funnel."""
    days = 90 if request.GET.get("days") == "90" else 30
    context = {"report": report(days), "days": days, "clicks": clicks(days)}      # BIZ-1: shop clicks per product and shop
    response = render(request, "metrics/staff_metrics.html", context)
    response["Cache-Control"] = "private, no-store"
    return response
