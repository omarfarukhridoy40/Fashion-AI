"""Sprint 5: every doctor-app read goes through here (same rule as skin/db_access.py)."""

from django.utils import timezone

from .models import Doctor, Slot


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


def open_slots(doctor, now=None):
    """Future slots a patient may book."""
    return upcoming_slots(doctor, now)
