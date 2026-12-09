"""Sprint 5: doctor-app actions shared by the web views and /api/v1/ (ARCHITECTURE.md §1)."""

from datetime import timedelta

from django.db import transaction
from django.utils import formats, timezone
from django.utils.translation import gettext as _

from . import db_access, notify, rules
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
    with transaction.atomic():    # lock so a booking can't land on the slot while it's being removed
        slot = db_access.free_upcoming_slots(doctor).select_for_update().filter(pk=slot_id).first()
        if slot is None or db_access.booked_slot_ids().filter(slot_id=slot.pk).exists():
            return False
        slot.delete()
    return True


# ── DR-2 booking ──────────────────────────────────────────────────────────

def booking_error_text(code):
    return {
        "consent": _("Please agree to share these details with the doctor."),
        "taken": _("Sorry, that time was just booked. Please choose another."),
        "too_soon": _("That time starts too soon to book. Please choose a later time."),
        "too_many": _("You already have %(n)s open bookings. Finish or cancel one first.") % {"n": rules.MAX_ACTIVE_PER_PATIENT},
        "photo_type": _("Photos must be JPEG, PNG or WebP images."),
        "photo_size": _("Each photo must be under %(mb)s MB.") % {"mb": rules.MAX_PHOTO_BYTES // (1024 * 1024)},
        "photo_count": _("You can attach at most %(n)s photos.") % {"n": rules.MAX_PHOTOS},
        "not_allowed": _("This booking can't be changed now."),
        "photos_off": _("Photo uploads are not available yet. Please book without photos."),
        "reason": _("Please keep the note under %(n)s characters.") % {"n": rules.REASON_MAX},
    }[code]


def status_text(status):
    return {
        rules.PENDING: _("Waiting for payment"),
        rules.PAID: _("Payment sent, waiting for confirmation"),
        rules.CONFIRMED: _("Confirmed"),
        rules.COMPLETED: _("Completed"),
        rules.CANCELLED: _("Cancelled"),
    }[status]


def process_photo(upload):
    """
    Check and re-encode one uploaded photo. Returns (ContentFile, None) or
    (None, error code). Re-encoding to JPEG drops EXIF metadata (including GPS)
    and shrinks large photos.
    """
    import io

    from django.core.files.base import ContentFile
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload.size > rules.MAX_PHOTO_BYTES:
        return None, "photo_size"
    try:
        image = Image.open(upload)
        if image.format not in ("JPEG", "PNG", "WEBP"):
            return None, "photo_type"
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((rules.PHOTO_MAX_SIDE, rules.PHOTO_MAX_SIDE))
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return None, "photo_type"
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=85)
    return ContentFile(out.getvalue(), name="photo.jpg"), None


def _processed_photos(files, already=0):
    from .checks import photos_enabled

    if files and not photos_enabled():
        return None, ["photos_off"]
    if len(files) + already > rules.MAX_PHOTOS:
        return None, ["photo_count"]
    processed = []
    for upload in files:
        content, error = process_photo(upload)
        if error:
            return None, [error]
        processed.append(content)
    return processed, []


def create_booking(patient, doctor, slot_id, reason="", share_result=False, consent=False, photos=()):
    """Book one of a listed doctor's open slots. Returns (booking, []) or (None, error codes)."""
    from django.db import IntegrityError

    from .models import Booking, BookingPhoto

    reason = (reason or "").strip()
    if len(reason) > rules.REASON_MAX:
        return None, ["reason"]
    processed, errors = _processed_photos(list(photos))
    if errors:
        return None, errors
    snapshot = {}
    if share_result and consent:
        profile = db_access.consented_skin_profile(patient)
        if profile is not None:
            from skin.views import _regenerate_result
            snapshot = rules.snapshot(_regenerate_result(profile), timezone.now())
    try:
        with transaction.atomic():
            slot = Slot.objects.select_for_update().filter(pk=slot_id, doctor=doctor).first()
            if slot is None:
                return None, ["taken"]
            now = timezone.now()
            taken = not db_access.open_slots(doctor, now - rules.BOOK_LEAD).filter(pk=slot.pk).exists()
            errors = rules.booking_errors(slot.starts_at, now, taken, db_access.active_booking_count(patient), consent)
            if errors:
                return None, errors
            booking = Booking.objects.create(patient=patient, doctor=doctor, slot=slot, fee_bdt=doctor.fee_bdt, reason=reason,
                                             share_result=bool(snapshot), result_snapshot=snapshot, consent_at=now)
            for content in processed:
                BookingPhoto.objects.create(booking=booking, image=content)
    except IntegrityError:      # the one-booking-per-slot constraint lost a race
        return None, ["taken"]
    notify.booking_email("booked", booking)
    return booking, []


def add_photos(booking, files):
    from .models import BookingPhoto

    if booking.status not in rules.ACTIVE:
        return ["not_allowed"]
    processed, errors = _processed_photos(list(files), already=booking.photos.count())
    if errors:
        return errors
    for content in processed:
        BookingPhoto.objects.create(booking=booking, image=content)
    return []


def cancel_booking(booking, by):
    """Cancel an active, future booking. `by` is 'patient', 'doctor', 'owner' or 'system'."""
    from .models import Booking

    with transaction.atomic():
        booking = Booking.objects.select_for_update().get(pk=booking.pk)
        if not rules.can_cancel(booking.status, booking.slot.starts_at, timezone.now()) and by != "system":
            return False
        was_confirmed = booking.status == rules.CONFIRMED
        booking.status, booking.cancelled_at, booking.cancelled_by = rules.CANCELLED, timezone.now(), by
        booking.save(update_fields=["status", "cancelled_at", "cancelled_by", "updated_at"])
    notify.booking_email("cancelled", booking)
    if was_confirmed or by == "doctor":
        notify.booking_email("cancelled", booking, to="doctor")
    return True


def reschedule_booking(booking, slot_id):
    """Move an active, future booking to another open slot of the same doctor. Returns error codes."""
    from django.db import IntegrityError

    from .models import Booking

    try:
        with transaction.atomic():
            booking = Booking.objects.select_for_update().select_related("slot").get(pk=booking.pk)
            now = timezone.now()
            if not rules.can_reschedule(booking.status, booking.slot.starts_at, now):
                return ["not_allowed"]
            slot = Slot.objects.select_for_update().filter(pk=slot_id, doctor_id=booking.doctor_id).first()
            if slot is None or not db_access.open_slots(booking.doctor, now).filter(pk=slot.pk).exists():
                return ["taken"]
            booking.slot, booking.reminder_sent_at = slot, None
            booking.save(update_fields=["slot", "reminder_sent_at", "updated_at"])
    except IntegrityError:
        return ["taken"]
    notify.booking_email("rescheduled", booking)
    if booking.status == rules.CONFIRMED:
        notify.booking_email("rescheduled", booking, to="doctor")
    return []


def doctor_sees_details(booking):
    """PROVISIONAL: the doctor sees what the patient attached once the booking is confirmed (paid and checked)."""
    return booking.status in (rules.CONFIRMED, rules.COMPLETED)


def booking_card(booking, for_doctor=False):
    from django.urls import reverse

    now = timezone.now()
    show = not for_doctor or doctor_sees_details(booking)
    card = {
        "id": booking.pk,
        "status": booking.status,
        "status_text": status_text(booking.status),
        "doctor": {"id": booking.doctor_id, "name": booking.doctor.name},
        "starts_at": booking.slot.starts_at.isoformat(),
        "local": local_text(booking.slot.starts_at),
        "minutes": booking.slot.minutes,
        "fee_bdt": booking.fee_bdt,
        "can_cancel": rules.can_cancel(booking.status, booking.slot.starts_at, now),
        "can_reschedule": not for_doctor and rules.can_reschedule(booking.status, booking.slot.starts_at, now),
        "details_visible": show,
        "reason": booking.reason if show else "",
        "shared_result": booking.result_snapshot if show and booking.share_result else None,
        "photos": [{"id": p.pk, "url": reverse("booking_photo", args=[booking.pk, p.pk])} for p in booking.photos.all()] if show else [],
    }
    if for_doctor:
        card["patient"] = {"first_name": booking.patient.first_name}
    return card


def delete_patient_data(user):
    """Delete-my-data: the patient's bookings with their notes, photos (files too) and shared results. Returns the count."""
    from .models import Booking

    deleted, _detail = Booking.objects.filter(patient=user).delete()
    return deleted


def email_context(booking):
    from django.conf import settings

    return {
        "booking": booking,
        "doctor_name": booking.doctor.display_name,
        "when": local_text(booking.slot.starts_at),
        "minutes": booking.slot.minutes,
        "fee": booking.fee_bdt,
        "status": status_text(booking.status),
        "url": settings.SITE_URL + f"/bookings/{booking.pk}/",
        "doctor_url": settings.SITE_URL + f"/doctor/bookings/{booking.pk}/",
        "bkash_number": settings.BKASH_NUMBER,
    }
