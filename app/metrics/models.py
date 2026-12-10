import logging

from django.db import DatabaseError, IntegrityError, models, transaction
from django.db.models import F
from django.utils import timezone

logger = logging.getLogger("metrics")


class DailyEventCount(models.Model):
    """
    L-2: how many times each event happened each day. A name, a day and a number: no user, session, IP,
    answer, product or text is ever stored, so an event cannot carry personal content.
    """

    EVENTS = (
        "quiz_started", "quiz_finished", "camera_used", "not_sure_answer", "result_saved",
        "booking_made", "share_card_made", "product_click", "trend_check",
    )

    name = models.CharField(max_length=32, choices=[(e, e) for e in EVENTS])
    day = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["name", "day"], name="metrics_event_day_once")]
        ordering = ["-day", "name"]

    def __str__(self):
        return f"{self.day} {self.name}: {self.count}"


def record(name, n=1):
    """Add n to today's count. Never raises: a lost count is never worth failing a user's request."""
    if name not in DailyEventCount.EVENTS or n <= 0:
        return False
    today = timezone.localdate()
    try:
        rows = DailyEventCount.objects.filter(name=name, day=today)
        if not rows.update(count=F("count") + n):
            try:
                with transaction.atomic():
                    DailyEventCount.objects.create(name=name, day=today, count=n)
            except IntegrityError:          # another request created today's row first
                rows.update(count=F("count") + n)
    except DatabaseError:
        logger.exception("metrics: could not record %s", name)
        return False
    return True
