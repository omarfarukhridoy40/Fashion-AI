import secrets

from django.conf import settings
from django.db import IntegrityError, models, transaction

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
