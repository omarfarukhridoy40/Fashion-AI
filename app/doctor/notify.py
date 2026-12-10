"""
DR-2: booking messages. Email goes through Django's mail backend (console in
development, SMTP from env elsewhere). SMS is a hook only: no provider is paid
for, so send_sms logs and returns False (reported in the Sprint 5 report).

PROVISIONAL: the app doesn't store a preferred language, so every email carries
the English text and then the Bangla text.
"""

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import translation

logger = logging.getLogger(__name__)


def send_sms(phone_number, text):
    """SMS hook. Not built: a paid provider and an account are an owner decision. Never sends."""
    logger.info("doctor.notify: SMS hook called; no provider configured, nothing sent")
    return False


def _render(kind, context):
    parts = []
    for language in ("en", "bn"):
        with translation.override(language):
            subject = render_to_string(f"doctor/email/{kind}_subject.txt", context).strip()
            body = render_to_string(f"doctor/email/{kind}.txt", context).strip()
        parts.append((subject, body))
    subject = f"{parts[0][0]} / {parts[1][0]}"
    return subject, f"{parts[0][1]}\n\n— — —\n\n{parts[1][1]}\n"


def _send(kind, recipient, context):
    try:
        subject, body = _render(kind, context)
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient])
        return True
    except Exception:    # an email failure must never undo or break a booking
        logger.exception("doctor.notify: %s email failed", kind)
        return False


OWNER_MESSAGES = {
    "payment_submitted": ("payment to check", "has a bKash transaction ID to check in the admin (Doctor booking > Bookings, status 'Payment sent')."),
    "refund": ("cancelled, check for a refund", "was cancelled after a bKash transaction ID was entered. Check whether a refund is due."),
}


def owner_email(kind, booking):
    """Tell the owner (settings.ADMINS) there is something to do in the admin. No patient details in the email."""
    from django.core.mail import mail_admins

    subject, text = OWNER_MESSAGES[kind]

    def go():
        try:
            mail_admins(f"Booking {booking.pk}: {subject}", f"Booking {booking.pk} {text}")
        except Exception:
            logger.exception("doctor.notify: owner email failed")

    transaction.on_commit(go)


RATE_LIMITED_KINDS = ("routine_changed", "notes_updated", "video_link")    # security review M1: at most one an hour per booking


def booking_email_allowed(kind, booking):
    from django.core.cache import cache

    if kind not in RATE_LIMITED_KINDS:
        return True
    return cache.add(f"doctor-email:{kind}:{booking.pk}", 1, 3600)


def booking_email(kind, booking, to="patient"):
    """Queue a booking email for after the current transaction commits."""
    from . import services   # avoid an import cycle

    if to == "patient" and not booking_email_allowed(kind, booking):
        return

    def go():
        recipient = booking.patient.email if to == "patient" else booking.doctor.user.email
        context = services.email_context(booking)
        if to == "doctor":
            context["url"] = context["doctor_url"]
        _send(kind, recipient, context)
        if to == "patient" and booking.patient.phone_number:      # GR-4: Google accounts have no phone number
            send_sms(booking.patient.phone_number, kind)

    transaction.on_commit(go)
