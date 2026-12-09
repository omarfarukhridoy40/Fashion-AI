"""Sprint 5: doctor-app actions shared by the web views and /api/v1/ (ARCHITECTURE.md §1)."""

from datetime import timedelta

from django.db import transaction
from django.utils import formats, timezone
from django.utils.translation import gettext as _

from . import db_access, rules
from .models import Doctor, Slot


def slot_error_text(code):
    return {
        "minutes": _("Choose a length of %(choices)s minutes.") % {"choices": ", ".join(str(m) for m in rules.SLOT_MINUTES)},
        "past": _("That time has already passed."),
        "too_far": _("Open slots at most %(days)s days ahead.") % {"days": rules.MAX_DAYS_AHEAD},
        "overlap": _("That time overlaps one of your other slots."),
        "too_many": _("You already have the most open slots allowed (%(n)s).") % {"n": rules.MAX_OPEN_SLOTS},
    }[code]


def local_text(moment):
    """A slot time as patients and doctors read it: Bangladesh time, in the active language."""
    return formats.date_format(timezone.localtime(moment, rules.DHAKA), "DATETIME_FORMAT")


def languages(doctor):
    spoken = []
    if doctor.speaks_bangla:
        spoken.append(("bn", _("Bangla")))
    if doctor.speaks_english:
        spoken.append(("en", _("English")))
    return spoken


def doctor_card(doctor):
    return {
        "id": doctor.pk,
        "name": doctor.name,
        "fee_bdt": doctor.fee_bdt,
        "languages": [code for code, _label in languages(doctor)],
        "languages_text": ", ".join(str(label) for _code, label in languages(doctor)),
        "about": doctor.about,
    }


def slot_card(slot):
    return {"id": slot.pk, "starts_at": slot.starts_at.isoformat(), "minutes": slot.minutes, "local": local_text(slot.starts_at)}


def add_slot(doctor, starts_at, minutes):
    """Open a slot. Returns (slot, []) or (None, error codes). Locks the doctor row so two adds can't overlap."""
    with transaction.atomic():
        Doctor.objects.select_for_update().filter(pk=doctor.pk).first()
        now = timezone.now()
        # DR-1 review M3: a slot that started but hasn't ended still blocks overlaps.
        nearby = list(db_access.upcoming_slots(doctor, now - timedelta(minutes=max(rules.SLOT_MINUTES))).values_list("starts_at", "minutes"))
        open_count = sum(1 for start, _length in nearby if start > now)
        errors = rules.slot_errors(starts_at, minutes, now, existing=nearby, open_count=open_count)
        if errors:
            return None, errors
        return Slot.objects.create(doctor=doctor, starts_at=starts_at, minutes=minutes), []


def delete_slot(doctor, slot_id):
    """Remove one of the doctor's own future slots. False when it isn't theirs, is past or doesn't exist."""
    deleted, _count = db_access.upcoming_slots(doctor).filter(pk=slot_id).delete()
    return bool(deleted)
