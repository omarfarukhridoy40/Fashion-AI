from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from doctor.models import Doctor, Slot


def make_user(n, **flags):
    user = get_user_model().objects.create_user(first_name="T", last_name=f"U{n}", email=f"dr-test-{n}@example.test", username=f"drtest{n}",
                                                phone_number=f"0181{n:07d}", password="pw-test-12345")
    if flags:      # e.g. is_staff / is_superuser for an owner account
        for name, value in flags.items():
            setattr(user, name, value)
        user.save()
    return user


def make_doctor(n, verified=True, fee=500, name=None):
    user = make_user(n)
    return Doctor.objects.create(user=user, display_name=name or f"Dr. Test {n}", bmdc_number=str(10000 + n), verified=verified, fee_bdt=fee)


def make_slot(doctor, hours=24, minutes=20):
    start = (timezone.now() + timedelta(hours=hours)).replace(second=0, microsecond=0)
    return Slot.objects.create(doctor=doctor, starts_at=start, minutes=minutes)
