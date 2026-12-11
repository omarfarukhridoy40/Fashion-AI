"""
DR-2: send booking reminders. Run from cron (Render cron job), e.g. every 15 minutes:
    python manage.py doctor_reminders
Confirmed bookings starting within the next 24 hours get one reminder each,
to the patient and the doctor. DR-3: unpaid bookings older than 24 hours (or
whose time has come) are released and the patient is told.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from doctor import notify, rules, services
from doctor.models import Booking

REMIND_AHEAD = timedelta(hours=24)


class Command(BaseCommand):
    help = "Email reminders for confirmed bookings in the next 24 hours."

    def handle(self, *args, **options):
        now = timezone.now()
        due = Booking.objects.select_related("doctor__user", "patient", "slot").filter(
            status=rules.CONFIRMED, reminder_sent_at__isnull=True, slot__starts_at__gt=now, slot__starts_at__lte=now + REMIND_AHEAD)
        sent = 0
        for booking in due:
            # Stamp first: a crash mid-run must not send twice.
            # Review M10: claim only a booking that is still confirmed (it may have been cancelled since the select).
            if Booking.objects.filter(pk=booking.pk, reminder_sent_at__isnull=True, status=rules.CONFIRMED).update(reminder_sent_at=now):
                notify.booking_email("reminder", booking)
                notify.booking_email("reminder", booking, to="doctor")
                sent += 1
        released = services.release_unpaid(now)
        services.complete_finished(now)                 # DR-4 review M1
        follow_ups = services.send_follow_ups(now)      # DR-4
        self.stdout.write(f"reminders sent: {sent}; unpaid released: {released}; follow-ups sent: {follow_ups}")
