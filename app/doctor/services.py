"""Sprint 5: doctor-app actions shared by the web views and /api/v1/ (ARCHITECTURE.md §1)."""

import copy
from datetime import timedelta

from django.db import transaction
from django.utils import formats, timezone
from django.utils.translation import gettext as _

from metrics.models import record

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
        # DR-2 review H2: any booking row (cancelled ones too) keeps the slot: Booking.slot is PROTECT.
        if slot is None or slot.bookings.exists():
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
        "own_slot": _("You can't book your own time."),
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

    import warnings

    from django.core.files.base import ContentFile
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload.size > rules.MAX_PHOTO_BYTES:
        return None, "photo_size"
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(upload, formats=["JPEG", "PNG", "WEBP"])
            # DR-2 review H3: refuse huge pixel counts before decoding anything (a small PNG can be 36+ megapixels).
            if image.width * image.height > rules.MAX_PHOTO_PIXELS:
                return None, "photo_size"
            if image.format == "JPEG":
                image.draft("RGB", (rules.PHOTO_MAX_SIDE, rules.PHOTO_MAX_SIDE))     # decode at reduced size
            image = ImageOps.exif_transpose(image)
            if image.mode in ("RGBA", "LA", "P"):      # transparency becomes white, not black
                image = image.convert("RGBA")
                background = Image.new("RGB", image.size, (255, 255, 255))
                background.paste(image, mask=image.getchannel("A"))
                image = background
            image = image.convert("RGB")
            image.thumbnail((rules.PHOTO_MAX_SIDE, rules.PHOTO_MAX_SIDE))
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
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

    if patient.pk == doctor.user_id:
        return None, ["own_slot"]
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
            # DR-2 review M3: lock the patient row too, so parallel bookings can't pass the open-booking cap.
            from django.contrib.auth import get_user_model
            get_user_model().objects.select_for_update().filter(pk=patient.pk).first()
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
    record("booking_made")                      # L-2: a count only
    return booking, []


def add_photos(booking, files):
    from .models import Booking, BookingPhoto

    with transaction.atomic():    # DR-2 review M3: re-read under lock (status and count)
        booking = Booking.objects.select_for_update().get(pk=booking.pk)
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
        if booking.status not in rules.ACTIVE:
            return False
        if not rules.can_cancel(booking.status, booking.slot.starts_at, timezone.now()) and by != "system":
            return False
        was_confirmed = booking.status == rules.CONFIRMED
        booking.status, booking.cancelled_at, booking.cancelled_by = rules.CANCELLED, timezone.now(), by
        booking.save(update_fields=["status", "cancelled_at", "cancelled_by", "updated_at"])
    notify.booking_email("cancelled", booking)
    if booking.bkash_txid:      # DR-3 review M6: money may need refunding
        notify.owner_email("refund", booking)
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


def doctor_sees_details(booking, now=None):
    """
    PROVISIONAL: the doctor sees what the patient attached once the booking is confirmed (paid and checked).
    Security review H2: only while the doctor is verified and their account active, and until 90 days after the consultation.
    """
    now = now or timezone.now()
    ends = booking.slot.starts_at + timedelta(minutes=booking.slot.minutes)
    return (booking.status in (rules.CONFIRMED, rules.COMPLETED) and booking.doctor.verified and booking.doctor.user.is_active
            and now <= ends + rules.DOCTOR_ACCESS_AFTER)


def doctor_in_good_standing(doctor):
    """HD-8 (security pass L2): only a verified doctor with an active account may write to a booking."""
    return doctor.verified and doctor.user.is_active


def _host(url):
    from urllib.parse import urlsplit

    try:
        return urlsplit(url).hostname or ""
    except ValueError:
        return ""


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
        # DR-4: the call link once confirmed; the doctor's notes once written.
        "video_link": booking.video_link if booking.status in (rules.CONFIRMED, rules.COMPLETED) else "",
        "video_host": _host(booking.video_link) if booking.status in (rules.CONFIRMED, rules.COMPLETED) else "",     # review M3
        "consultation": consultation_card(booking) if show else None,
        "can_write_notes": for_doctor and rules.can_write_notes(booking.status, booking.slot.starts_at, now, booking.slot.minutes)
        and doctor_in_good_standing(booking.doctor),
    }
    if for_doctor:
        card["patient"] = {"first_name": booking.patient.first_name if show else ""}     # security review L1
    else:
        card["payment"] = payment_card(booking)
    return card


def delete_patient_data(user):
    """Delete-my-data: the patient's bookings with their notes, photos (files too) and shared results. Returns the count."""
    from .models import Booking

    # DR-2 review M5: tell the doctor first about any active future booking (cancel emails), then delete.
    active = Booking.objects.select_related("slot", "doctor__user", "patient").filter(
        patient=user, status__in=rules.ACTIVE, slot__starts_at__gt=timezone.now())
    for booking in active:
        cancel_booking(booking, by="patient")
    from .models import RoutineChange

    RoutineChange.objects.filter(patient=user).delete()      # DR-6: the doctor's routine changes are health data too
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
        "video_link": booking.video_link,
        "follow_up_on": (lambda n: formats.date_format(n.follow_up_on, "j F Y") if n and n.follow_up_on else "")(_note(booking)),
    }


# ── DR-3 payment (bKash Stage A, manual) ─────────────────────────────────

def payment_error_text(code):
    return {
        "txid": _("Enter the 10-character transaction ID (TrxID) from your bKash message."),
        # Security review L2: a used TxID reads like an unknown one (no oracle for other people's payments).
        "txid_used": _("We can't accept that transaction ID. Please check it in your bKash message."),
        "txid_unknown": _("We can't accept that transaction ID. Please check it in your bKash message."),
        "attempts": _("Too many tries. Please reply to your booking email and our team will help."),
        "not_allowed": _("This booking can't be changed now."),
    }[code]


def submit_payment(booking, txid):
    """The patient enters (or corrects) their bKash TxID. Returns error codes."""
    from django.db import IntegrityError

    from .models import Booking

    txid = rules.normalise_txid(txid)
    if not rules.txid_ok(txid):
        return ["txid"]
    try:
        with transaction.atomic():
            booking = Booking.objects.select_for_update().select_related("slot").get(pk=booking.pk)
            if not rules.can_submit_payment(booking.status, booking.slot.starts_at, timezone.now()):
                return ["not_allowed"]
            if booking.payment_attempts >= rules.MAX_TXID_ATTEMPTS:
                return ["attempts"]
            from .models import UsedTxid
            if UsedTxid.objects.filter(txid_hash=rules.txid_hash(txid)).exists():     # security review H1
                return ["txid_used"]
            booking.bkash_txid, booking.status, booking.payment_submitted_at = txid, rules.PAID, timezone.now()
            booking.payment_attempts += 1
            booking.save(update_fields=["bkash_txid", "status", "payment_submitted_at", "payment_attempts", "updated_at"])
    except IntegrityError:
        return ["txid_used"]
    notify.owner_email("payment_submitted", booking)
    return []


def confirm_payment(booking, by_user, checked_txid):
    """
    The owner found `checked_txid` in the bKash statement: confirm the booking.
    Only from 'payment sent', only if the TxID is still the one the owner checked
    (DR-3 review H1) and the consultation time hasn't passed (M5). True when confirmed.
    """
    from .models import Booking

    with transaction.atomic():
        booking = Booking.objects.select_for_update().select_related("slot").get(pk=booking.pk)
        if booking.status != rules.PAID or booking.bkash_txid != checked_txid or booking.slot.starts_at <= timezone.now():
            return False
        booking.status, booking.payment_confirmed_at, booking.payment_confirmed_by = rules.CONFIRMED, timezone.now(), by_user
        booking.save(update_fields=["status", "payment_confirmed_at", "payment_confirmed_by", "updated_at"])
        on_confirmed(booking)
    notify.booking_email("confirmed", booking)
    notify.booking_email("confirmed", booking, to="doctor")
    return True


def on_confirmed(booking):
    """Run inside the confirmation transaction. S8-5: the doctor's default Meet link, if valid; else the doctor pastes one."""
    if not booking.video_link:
        default = booking.doctor.default_video_link
        if rules.video_link_ok(default):
            booking.video_link = default
            booking.save(update_fields=["video_link", "updated_at"])


def reject_payment(booking):
    """The owner couldn't find the payment: back to 'waiting for payment', TxID cleared, patient emailed."""
    from .models import Booking

    with transaction.atomic():
        booking = Booking.objects.select_for_update().get(pk=booking.pk)
        if booking.status != rules.PAID:
            return False
        # DR-3 review H4: the patient gets a fresh payment window to enter the right ID.
        booking.status, booking.bkash_txid, booking.payment_submitted_at = rules.PENDING, "", None
        booking.pay_window_from = timezone.now()
        booking.save(update_fields=["status", "bkash_txid", "payment_submitted_at", "pay_window_from", "updated_at"])
    notify.booking_email("payment_rejected", booking)
    return True


def release_unpaid(now=None):
    """Cancel unpaid bookings past PAY_WITHIN (or whose time has come), freeing their slots. Returns the count."""
    from .models import Booking

    now = now or timezone.now()
    released = 0
    for booking in Booking.objects.select_related("slot", "patient", "doctor").filter(status=rules.PENDING):
        if rules.unpaid_expired(booking.status, booking.pay_window_from or booking.created_at, booking.slot.starts_at, now):
            with transaction.atomic():
                locked = Booking.objects.select_for_update().get(pk=booking.pk)
                if locked.status != rules.PENDING:
                    continue
                locked.status, locked.cancelled_at, locked.cancelled_by = rules.CANCELLED, now, "system"
                locked.save(update_fields=["status", "cancelled_at", "cancelled_by", "updated_at"])
            notify.booking_email("expired", locked)
            released += 1
    return released


def payment_card(booking):
    from django.conf import settings

    return {
        "bkash_number": settings.BKASH_NUMBER,
        "txid": booking.bkash_txid,
        "submitted_at": booking.payment_submitted_at.isoformat() if booking.payment_submitted_at else None,
        "confirmed_at": booking.payment_confirmed_at.isoformat() if booking.payment_confirmed_at else None,
        "pay_by": local_text((booking.pay_window_from or booking.created_at) + rules.PAY_WITHIN) if booking.status == rules.PENDING else None,
        "can_submit": rules.can_submit_payment(booking.status, booking.slot.starts_at, timezone.now()),
    }


# ── DR-4 consultation ─────────────────────────────────────────────────────

def consultation_error_text(code):
    return {
        "video_link": _("Only a Google Meet link works here. Paste the link from Google Meet, like https://meet.google.com/abc-defg-hij."),
        "notes": _("Write at most 5000 characters in each box."),
        "empty": _("Write the notes or the recommendations."),
        "follow_up": _("Choose a follow-up date in the next 6 months."),
        "not_allowed": _("This can't be done for this booking now."),
    }.get(code, _("Something went wrong. Please try again."))


def _note(booking):
    from .models import ConsultationNote

    try:
        return booking.consultation
    except ConsultationNote.DoesNotExist:
        return None


def consultation_card(booking):
    note = _note(booking)
    if note is None:
        return None
    return {"notes": note.notes, "recommendations": note.recommendations,
            "follow_up_on": note.follow_up_on.isoformat() if note.follow_up_on else None,
            "updated_at": note.updated_at.isoformat()}


def set_video_link(booking, url):
    """The doctor pastes their Google Meet link for one booking (empty: back to their default link, or none)."""
    from .models import Booking

    url = (url or "").strip()
    if url and not rules.video_link_ok(url):
        return ["video_link"]
    with transaction.atomic():
        booking = Booking.objects.select_for_update().select_related("doctor__user", "slot").get(pk=booking.pk)
        if booking.status not in rules.ACTIVE or booking.slot.starts_at + timedelta(minutes=booking.slot.minutes) <= timezone.now():
            return ["not_allowed"]
        if not doctor_in_good_standing(booking.doctor):
            return ["not_allowed"]
        before = booking.video_link
        if url:
            booking.video_link = url
        elif booking.status == rules.CONFIRMED:
            default = booking.doctor.default_video_link
            booking.video_link = default if rules.video_link_ok(default) else ""
        else:
            booking.video_link = ""
        booking.save(update_fields=["video_link", "updated_at"])
    if booking.status == rules.CONFIRMED and booking.video_link != before:     # review L6: no repeat email
        notify.booking_email("video_link", booking)
    return []


def save_consultation(booking, notes, recommendations, follow_up_on=None):
    """
    The doctor writes (or edits) notes and recommendations. The booking becomes 'completed';
    the patient is emailed the first time. Returns error codes.
    """
    from .models import Booking, ConsultationNote

    notes, recommendations = (notes or "").strip(), (recommendations or "").strip()
    if len(notes) > rules.NOTES_MAX or len(recommendations) > rules.NOTES_MAX:
        return ["notes"]
    if not notes and not recommendations:
        return ["empty"]
    with transaction.atomic():
        booking = Booking.objects.select_for_update().select_related("slot", "doctor__user").get(pk=booking.pk)
        now = timezone.now()
        if not rules.can_write_notes(booking.status, booking.slot.starts_at, now, booking.slot.minutes):
            return ["not_allowed"]
        if not doctor_in_good_standing(booking.doctor):
            return ["not_allowed"]
        note, _created = ConsultationNote.objects.get_or_create(booking=booking)
        if note.follow_up_on != follow_up_on:
            # Review M3: only a new date is checked, so an edit can keep one that has passed.
            errors = rules.follow_up_errors(follow_up_on, timezone.localdate(now, rules.DHAKA))
            if errors:
                return errors
            note.follow_up_sent_at = None
        first = note.notes_sent_at is None
        note.notes, note.recommendations, note.follow_up_on = notes, recommendations, follow_up_on
        note.notes_sent_at = now
        note.save()
        # Review M1: completed only once the slot has ended (early notes keep it confirmed: link, reminder).
        if booking.status == rules.CONFIRMED and rules.slot_ended(booking.slot.starts_at, booking.slot.minutes, now):
            booking.status = rules.COMPLETED
            booking.save(update_fields=["status", "updated_at"])
    # Review M2: the patient is told every time (never the note text itself).
    notify.booking_email("notes" if first else "notes_updated", booking)
    return []


def complete_finished(now=None):
    """Confirmed bookings with notes whose slot has ended become completed (run by doctor_reminders)."""
    from .models import Booking

    now = now or timezone.now()
    done = 0
    for booking in Booking.objects.select_related("slot").filter(status=rules.CONFIRMED, consultation__isnull=False, slot__starts_at__lt=now):
        if rules.slot_ended(booking.slot.starts_at, booking.slot.minutes, now):
            done += Booking.objects.filter(pk=booking.pk, status=rules.CONFIRMED).update(status=rules.COMPLETED, updated_at=now)
    return done


def send_follow_ups(now=None):
    """Follow-up reminder emails on the date the doctor chose. Returns how many were sent."""
    from .models import ConsultationNote

    today = timezone.localdate(now or timezone.now(), rules.DHAKA)
    sent = 0
    for note in db_access.follow_ups_due(today):
        if ConsultationNote.objects.filter(pk=note.pk, follow_up_sent_at__isnull=True).update(follow_up_sent_at=timezone.now()):
            notify.booking_email("follow_up", note.booking)
            sent += 1
    return sent


def consultation_list_card(note):
    booking = note.booking
    return {"booking_id": booking.pk, "doctor": {"id": booking.doctor_id, "name": booking.doctor.name},
            "local": local_text(booking.slot.starts_at), **consultation_card(booking)}


# ── DR-6 doctor control of the routine ────────────────────────────────────

def routine_error_text(code):
    return {
        "part": _("Choose morning or night."),
        "action": _("Choose what to do with the step."),
        "step_type": _("Name the step (for example Cleanser or Serum), at most 40 characters."),
        "instruction": _("Write the product or step, at most 300 characters."),
        "note": _("Keep the note to at most 300 characters."),
        "not_found": _("The routine has no step of that type to change or remove. Use 'Add' instead."),
        "exists": _("The routine already has a step of that type. Use 'Change' instead."),
        "note_required": _("Tell the patient why you are changing or removing this step."),
        "nothing_to_revert": _("You haven't changed that step."),
        "pregnancy_confirm": _("This patient is or may be pregnant: confirm that the product is safe in pregnancy."),
        "rx_not_allowed": _("Only a BMDC-verified doctor can prescribe. Ask the owner to verify your registration."),
        "rx_flag_required": _("This names a prescription-only medicine. Tick 'This is a prescription' to prescribe it."),
        "rx_needs_a_step": _("Only an added or changed step can be a prescription."),
        "rx_pregnancy_unsafe": _("This medicine can harm an unborn baby, and this patient is or may be pregnant. Choose a "
                                 "pregnancy-safe option."),
        "rx_isotretinoin": _("Isotretinoin needs pregnancy prevention and blood tests, so it can't be prescribed through the "
                             "app. Please arrange it in person."),
        "no_routine": _("The patient has no saved routine to change."),
        "not_allowed": _("You can change the routine only for a confirmed consultation where the patient shared their skin result, "
                         "until 30 days after it."),
    }.get(code, _("Something went wrong. Please try again."))


def _change_dict(change):
    return {"part": change.part, "step_type": change.step_type, "action": change.action, "instruction": change.instruction,
            "note": change.note, "doctor_name": change.doctor.name, "created_at": change.created_at.isoformat(),
            "pregnancy_confirmed": change.pregnancy_confirmed, "context": change.safety_context or {},
            "prescription": change.is_prescription, "bmdc": change.doctor.bmdc_number, "doctor_id": change.doctor_id}


def apply_doctor_changes(result, user):
    """Called by the skin result pipeline: the doctor's changes go on top of the engine routine."""
    if not getattr(user, "is_authenticated", False) or not result.get("recommendation"):
        return result
    changes = [_change_dict(c) for c in db_access.routine_changes(user)]
    if changes:
        rec = rules.apply_routine_changes(result["recommendation"], changes, rules.safety_context(result), timezone.now())
        dropped = rec.get("doctor_dropped_keys") or []
        if dropped and rec.get("ingredients_used"):
            # Clinical review 8: no "why this ingredient" card for an ingredient the doctor took out.
            labels = {label for label, _safe in db_access.pregnancy_flags(dropped).values()}
            rec["ingredients_used"] = [i for i in rec["ingredients_used"] if (i.get("label") if isinstance(i, dict) else i) not in labels]
        result["recommendation"] = rec
    return result


def can_edit_routine(booking, now=None):
    now = now or timezone.now()
    ends = booking.slot.starts_at + timedelta(minutes=booking.slot.minutes)
    return (booking.status in (rules.CONFIRMED, rules.COMPLETED) and booking.share_result and now <= ends + rules.ROUTINE_EDIT_AFTER
            and doctor_sees_details(booking, now))


def _patient_result(patient):
    from skin.views import _regenerate_result

    return _regenerate_result(db_access.consented_skin_profile(patient))


def routine_card(booking):
    """The doctor's view of the patient's current routine (engine + doctor changes), pregnancy check and change log."""
    result = _patient_result(booking.patient)
    changes = list(db_access.routine_changes(booking.patient))
    card = {"can_edit": can_edit_routine(booking) and result is not None, "routine": None, "pregnant": False,
            "pregnancy_ingredients": [], "history": [_change_dict(c) for c in reversed(changes)]}
    if result is None:
        return card
    rec = result["recommendation"]
    card["routine"] = {"mode": rec.get("mode"), "morning": rec.get("morning"), "night": rec.get("night"), "phases": rec.get("phases"),
                       "doctor_removed": rec.get("doctor_removed", []), "doctor_paused": rec.get("doctor_paused", [])}
    card["pregnant"] = bool(result.get("pregnancy_filter"))
    if card["pregnant"]:
        flags = db_access.pregnancy_flags(rec.get("ingredient_keys") or [])
        card["pregnancy_ingredients"] = [{"key": k, "label": flags.get(k, (k, False))[0], "pregnancy_safe": flags.get(k, (k, False))[1]}
                                         for k in rec.get("ingredient_keys") or []]
        doctor_steps = [s for _p, steps in rules._routine_lists(copy.deepcopy(rec)) for s in steps if s.get("changed_by")]
        seen = set()
        for step in doctor_steps:      # a doctor's own step is always listed for confirmation
            if step["instruction"] not in seen:
                seen.add(step["instruction"])
                card["pregnancy_ingredients"].append({"key": "", "label": step["instruction"], "pregnancy_safe": None})
    return card


def change_routine(booking, part, step_type, action, instruction="", note="", pregnancy_confirmed=False, is_prescription=False):
    """The booking's doctor changes the patient's routine. Logged (append-only); the patient is emailed. Returns error codes."""
    from .models import Booking, RoutineChange

    from django.contrib.auth import get_user_model

    with transaction.atomic():
        # Django review M5: lock the patient first (two doctors, or a re-taken quiz, can't interleave), then the booking.
        get_user_model().objects.select_for_update().filter(pk=booking.patient_id).first()
        booking = Booking.objects.select_for_update(of=("self",)).select_related("slot", "doctor__user", "patient").get(pk=booking.pk)
        if not can_edit_routine(booking):
            return ["not_allowed"]
        result = _patient_result(booking.patient)
        if result is None:
            return ["no_routine"]
        rec = result["recommendation"]
        overridden = {rules.step_key(c["step_type"]) for c in rules.effective_changes(
            [_change_dict(c) for c in db_access.routine_changes(booking.patient)]) if c["part"] == part}
        errors = rules.routine_change_errors(part, step_type, action, instruction or "", note or "", rules.routine_step_types(rec, part) | overridden,
                                             overridden, bool(result.get("pregnancy_filter")), pregnancy_confirmed,
                                             is_prescription=bool(is_prescription), doctor_verified=doctor_in_good_standing(booking.doctor))
        if errors:
            return errors
        RoutineChange.objects.create(patient=booking.patient, doctor=booking.doctor, booking=booking, part=part,
                                     step_type=" ".join(step_type.split()), action=action,
                                     instruction=(instruction or "").strip() if action in ("add", "change") else "",
                                     note=(note or "").strip(), pregnancy_confirmed=bool(pregnancy_confirmed),
                                     is_prescription=bool(is_prescription), safety_context=rules.safety_context(result))
    if is_prescription:
        # S8-6: every prescription is logged (the RoutineChange row itself, plus this line without health details).
        import logging
        logging.getLogger("doctor.prescriptions").info("prescription recorded: booking %s, doctor %s (BMDC %s)",
                                                       booking.pk, booking.doctor_id, booking.doctor.bmdc_number)
    notify.booking_email("routine_changed", booking)
    return []


def patient_routine_history(user):
    return [_change_dict(c) for c in reversed(list(db_access.routine_changes(user)))]
