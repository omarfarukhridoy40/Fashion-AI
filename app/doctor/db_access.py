"""Sprint 5: every doctor-app read goes through here (same rule as skin/db_access.py)."""

from django.utils import timezone

from . import rules
from .models import Booking, Doctor, Slot


def listed_doctors():
    """Doctors patients may see and book: verified by the owner, with an active account."""
    return Doctor.objects.filter(verified=True, user__is_active=True)


def listed_doctor(pk):
    return listed_doctors().filter(pk=pk).first()


def doctor_for(user):
    """The user's Doctor row (verified or not), or None. This is the doctor role."""
    if not getattr(user, "is_authenticated", False):
        return None
    try:     # DR-1 review L10: the cached reverse one-to-one, no ORDER BY
        return user.doctor_profile
    except Doctor.DoesNotExist:
        return None


def upcoming_slots(doctor, now=None):
    return Slot.objects.filter(doctor=doctor, starts_at__gt=now or timezone.now())


def booked_slot_ids():
    return Booking.objects.filter(status__in=rules.ACTIVE + (rules.COMPLETED,)).values("slot_id")


def open_slots(doctor, now=None):
    """Slots a patient may book: at least BOOK_LEAD ahead and not held by a booking."""
    now = now or timezone.now()
    return Slot.objects.filter(doctor=doctor, starts_at__gte=now + rules.BOOK_LEAD).exclude(pk__in=booked_slot_ids())


def free_upcoming_slots(doctor, now=None):
    """The doctor's future slots without a booking (the only ones they may remove)."""
    return upcoming_slots(doctor, now).exclude(pk__in=booked_slot_ids())


def consented_skin_profile(user):
    """The patient's saved skin profile, only if they consented to storing it (S-11)."""
    from skin.models import UserSkinProfile
    profile = UserSkinProfile.objects.filter(linked_user=user).first()
    return profile if profile is not None and profile.has_consent else None


def _bookings():
    return Booking.objects.select_related("doctor__user", "slot", "patient", "consultation").prefetch_related("photos")


def patient_bookings(user):
    return _bookings().filter(patient=user)


def patient_booking(user, pk):
    return patient_bookings(user).filter(pk=pk).first()


def doctor_bookings(doctor):
    return _bookings().filter(doctor=doctor).order_by("slot__starts_at")


def doctor_booking(doctor, pk):
    return doctor_bookings(doctor).filter(pk=pk).first()


def has_completed_consultation(user, since):
    """
    S8-11 C13: the patient had a consultation (a booking marked completed) after `since`, the time of the result
    that raised the red flag (healthcare review H2: an older visit was about something else), and within 6 months.
    """
    from datetime import timedelta

    from django.utils import timezone

    earliest = max(since, timezone.now() - timedelta(days=183))
    return Booking.objects.filter(patient=user, status=rules.COMPLETED, slot__starts_at__gte=earliest).exists()


def active_booking_count(user):
    return Booking.objects.filter(patient=user, status__in=rules.ACTIVE).count()


def patient_consultations(user):
    """DR-4: the patient's consultation notes, newest first (their 'doctor notes' on the profile)."""
    from .models import ConsultationNote

    return ConsultationNote.objects.select_related("booking__doctor", "booking__slot").filter(booking__patient=user).order_by("-booking__slot__starts_at")


def follow_ups_due(today):
    from .models import ConsultationNote

    return ConsultationNote.objects.select_related("booking__doctor__user", "booking__patient", "booking__slot").filter(
        follow_up_on__lte=today, follow_up_sent_at__isnull=True, booking__status__in=(rules.CONFIRMED, rules.COMPLETED))


def routine_changes(user):
    """DR-6: every routine change for the patient, oldest first (the latest per step wins)."""
    from .models import RoutineChange

    return RoutineChange.objects.select_related("doctor").filter(patient=user).order_by("created_at", "pk")


def pregnancy_flags(keys):
    """DR-6: {ingredient key: (label, pregnancy_safe)} for the doctor's pregnancy check (reads skin content)."""
    from skin.models import Ingredient

    return {i.key: (i.label, i.pregnancy_safe) for i in Ingredient.objects.filter(key__in=list(keys))}
