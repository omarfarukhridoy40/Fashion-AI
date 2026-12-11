import secrets

from django.conf import settings
from django.db import IntegrityError, models, transaction
from django.utils import timezone

from doctor.models import private_storage

CODE_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"      # no 0/o, 1/l/i


def new_code():
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))


class ReferralCode(models.Model):
    """GR-1: one share code per user. Visits are a count only: who visited is never stored."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="referral_code")
    code = models.CharField(max_length=12, unique=True)
    visits = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Referral code of user {self.user_id}"

    @classmethod
    def for_user(cls, user):
        existing = cls.objects.filter(user=user).first()
        if existing:
            return existing
        for _attempt in range(5):
            try:
                with transaction.atomic():
                    return cls.objects.create(user=user, code=new_code())
            except IntegrityError:          # a code clash, or the same user in two requests
                existing = cls.objects.filter(user=user).first()
                if existing:
                    return existing
        raise RuntimeError("could not make a referral code")


class GlowChallenge(models.Model):
    """GR-2: one 28-day challenge per user. Deleted (with its days, check-ins and photos) by delete-my-data."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="glow_challenge")
    started_on = models.DateField(default=timezone.localdate)
    # Photos have their own consent, separate from the skin answers (withdrawing it deletes them).
    photo_consent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Glow Challenge of user {self.user_id}"


class GlowDay(models.Model):
    challenge = models.ForeignKey(GlowChallenge, on_delete=models.CASCADE, related_name="days")
    day = models.DateField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["challenge", "day"], name="growth_glowday_once")]


class GlowCheckIn(models.Model):
    """Self-reported change at day 7, 14 or 28. No free text."""

    challenge = models.ForeignKey(GlowChallenge, on_delete=models.CASCADE, related_name="checkins")
    checkpoint = models.PositiveSmallIntegerField(choices=[(7, "Day 7"), (14, "Day 14"), (28, "Day 28")])
    change = models.CharField(max_length=10, choices=[("better", "Better"), ("same", "The same"), ("worse", "Worse")])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["challenge", "checkpoint"], name="growth_glowcheckin_once")]


def glow_photo_path(instance, filename):
    import uuid
    return f"glow-photos/{instance.challenge_id}/{uuid.uuid4().hex}.jpg"     # nothing about the user in the path


class GlowPhoto(models.Model):
    """An optional before/after photo (re-encoded, EXIF dropped), in private storage (ARCHITECTURE.md §6)."""

    challenge = models.ForeignKey(GlowChallenge, on_delete=models.CASCADE, related_name="photos")
    kind = models.CharField(max_length=6, choices=[("before", "Before"), ("after", "After")])
    image = models.FileField(storage=private_storage, upload_to=glow_photo_path, max_length=200)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]
