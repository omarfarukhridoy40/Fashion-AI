import contextlib
import logging
from zoneinfo import ZoneInfo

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
        "booking_made", "share_card_made", "product_click", "trend_check", "ic_check", "ic_search",
        "ic_red_flag",      # IC-9: the steroid red-flag check was answered (a count only, never the answers)
    )

    name = models.CharField(max_length=32, choices=[(e, e) for e in EVENTS])
    day = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["name", "day"], name="metrics_event_day_once")]
        ordering = ["-day", "name"]

    def __str__(self):
        return f"{self.day} {self.name}: {self.count}"


DAY_ZONE = ZoneInfo("Asia/Dhaka")     # review L1: a day is a Bangladesh day, whatever TIME_ZONE says


def today():
    return timezone.localtime(timezone.now(), DAY_ZONE).date()


def record(name, n=1):
    """
    Add n to today's count. Never raises: a lost count is never worth failing a user's request.
    Review H1: everything runs in its own savepoint, so a failure cannot break a caller's transaction.
    """
    if name not in DailyEventCount.EVENTS or n <= 0:
        return False
    day = today()
    # The savepoint is needed only inside a caller's transaction (outside one, a failed statement breaks nothing,
    # and the savepoint would cost two queries on every request: the ARC-2 budget).
    guard = transaction.atomic() if transaction.get_connection().in_atomic_block else contextlib.nullcontext()
    try:
        with guard:
            rows = DailyEventCount.objects.filter(name=name, day=day)
            if not rows.update(count=F("count") + n):
                try:
                    with transaction.atomic():
                        DailyEventCount.objects.create(name=name, day=day, count=n)
                except IntegrityError:          # another request created today's row first
                    rows.update(count=F("count") + n)
    except DatabaseError:
        logger.exception("metrics: could not record %s", name)
        return False
    return True
