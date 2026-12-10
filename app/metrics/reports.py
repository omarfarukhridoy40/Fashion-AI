"""L-2: daily counts and the main funnel for the staff page and its API."""

from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from .models import DailyEventCount

FUNNEL = ("quiz_started", "quiz_finished", "result_saved", "product_click", "booking_made")


def report(days=30):
    today = timezone.localdate()
    since = today - timedelta(days=days - 1)
    rows = DailyEventCount.objects.filter(day__gte=since).values_list("day", "name", "count")
    table = {}
    for day, name, count in rows:
        table.setdefault(day, dict.fromkeys(DailyEventCount.EVENTS, 0))[name] = count
    daily = [{"day": since + timedelta(i), "counts": table.get(since + timedelta(i), dict.fromkeys(DailyEventCount.EVENTS, 0))}
             for i in reversed(range(days))]
    totals = dict(DailyEventCount.objects.filter(day__gte=since).values("name").annotate(total=Sum("count")).values_list("name", "total"))
    first = totals.get(FUNNEL[0], 0)
    funnel = [{"event": name, "total": totals.get(name, 0),
               "percent_of_start": round(100 * totals.get(name, 0) / first) if first else None} for name in FUNNEL]
    return {"since": since, "until": today, "events": list(DailyEventCount.EVENTS), "daily": daily,
            "totals": {name: totals.get(name, 0) for name in DailyEventCount.EVENTS}, "funnel": funnel}
