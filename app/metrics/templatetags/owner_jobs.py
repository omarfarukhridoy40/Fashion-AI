"""HD-7 (Sprint 7): the owner's weekly jobs on the admin home page, each with what is waiting and a link straight to it."""

from django import template
from django.urls import reverse

register = template.Library()


@register.simple_tag
def owner_jobs():
    from ai.models import Suggestion
    from doctor import rules
    from doctor.models import Booking, Doctor
    from skin.models import TrendItem

    return [
        {"key": "doctors", "label": "Doctors to verify (BMDC)", "count": Doctor.objects.filter(verified=False).count(),
         "url": reverse("admin:doctor_doctor_changelist") + "?bmdc=waiting"},
        {"key": "payments", "label": "Payments to check", "count": Booking.objects.filter(status=rules.PAID).count(),
         "url": reverse("admin:doctor_booking_changelist") + "?needs=payment"},
        {"key": "suggestions", "label": "Suggestions to review (Bangla and AI)", "count": Suggestion.objects.filter(status="pending").count(),
         "url": reverse("admin:ai_suggestion_changelist") + "?status__exact=pending"},
        {"key": "trends", "label": "Trends shown now", "count": TrendItem.objects.filter(active=True).count(),
         "url": reverse("admin:skin_trenditem_changelist") + "?active__exact=1"},
        {"key": "metrics", "label": "Usage counts (last 30 days)", "count": None, "url": reverse("staff_metrics")},
    ]
