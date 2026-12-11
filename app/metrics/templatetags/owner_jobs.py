"""HD-7 (Sprint 7): the owner's weekly jobs on the admin home page, each with what is waiting and a link straight to it."""

from django import template
from django.urls import reverse

register = template.Library()


@register.simple_tag(takes_context=True)
def owner_jobs(context):
    """Review M3: only the jobs this staff member may open, and only their counts are queried."""
    from ai.models import Suggestion
    from doctor import rules
    from doctor.models import Booking, Doctor
    from skin.models import TrendItem

    user = context["request"].user
    jobs = [
        {"key": "doctors", "perm": "doctor.view_doctor", "label": "Doctors to verify (BMDC)", "count": Doctor.objects.filter(verified=False),
         "url": reverse("admin:doctor_doctor_changelist") + "?bmdc=waiting"},
        {"key": "payments", "perm": "doctor.view_booking", "label": "Payments to check", "count": Booking.objects.filter(status=rules.PAID),
         "url": reverse("admin:doctor_booking_changelist") + "?needs=payment"},
        {"key": "suggestions", "perm": "ai.view_suggestion", "label": "Suggestions to review (Bangla and AI)", "count": Suggestion.objects.filter(status="pending"),
         "url": reverse("admin:ai_suggestion_changelist") + "?status__exact=pending"},
        {"key": "trends", "perm": "skin.view_trenditem", "label": "Trends shown now", "count": TrendItem.objects.filter(active=True),
         "url": reverse("admin:skin_trenditem_changelist") + "?active__exact=1"},
        {"key": "metrics", "perm": None, "label": "Usage counts (last 30 days)", "count": None, "url": reverse("staff_metrics")},
    ]
    visible = [job for job in jobs if job["perm"] is None or user.has_perm(job["perm"])]
    for job in visible:
        if job["count"] is not None:
            job["count"] = job["count"].count()
    return visible
