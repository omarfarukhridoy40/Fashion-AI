"""
Sprint 5: doctor booking. DR-1 holds the doctor profile and their slots. A user
is a doctor when they have a Doctor row (created by the owner in the admin).
Only the owner sets `verified`, after checking the BMDC number by hand (RS-13 §3);
unverified doctors are never listed and can't be booked.
"""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import get_language

from . import rules


class Doctor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doctor_profile")
    display_name = models.CharField(max_length=100, help_text="As patients see it, e.g. 'Dr. Ayesha Rahman'.")
    display_name_bn = models.CharField(max_length=100, blank=True)
    bmdc_number = models.CharField("BMDC registration number", max_length=12, unique=True,
                                   validators=[RegexValidator(rules.BMDC_PATTERN, "Digits only, optionally starting with 'A-'.")])
    verified = models.BooleanField(default=False, help_text="Tick only after checking the BMDC number on bmdc.org.bd by hand. "
                                                            "Unverified doctors are never shown to patients.")
    verified_at = models.DateTimeField(null=True, blank=True, editable=False)
    fee_bdt = models.PositiveIntegerField("Fee (BDT)", validators=[MinValueValidator(rules.FEE_MIN), MaxValueValidator(rules.FEE_MAX)])
    speaks_bangla = models.BooleanField(default=True)
    speaks_english = models.BooleanField(default=False)
    bio = models.TextField(blank=True, max_length=1000)
    bio_bn = models.TextField(blank=True, max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_name"]
        constraints = [
            # DR-1 review M5/M4: the audit time and the fee bounds hold even for QuerySet.update() and data migrations.
            models.CheckConstraint(condition=Q(verified=False) | Q(verified_at__isnull=False), name="doctor_verified_has_time"),
            models.CheckConstraint(condition=Q(fee_bdt__gte=rules.FEE_MIN, fee_bdt__lte=rules.FEE_MAX), name="doctor_fee_range"),
        ]

    def __str__(self):
        return f"{self.display_name} (BMDC {self.bmdc_number})"

    def save(self, *args, **kwargs):
        self.bmdc_number = rules.normalise_bmdc(self.bmdc_number)     # DR-1 review L11: "0123" and "123" are one number
        if self.verified and self.verified_at is None:
            self.verified_at = timezone.now()
        elif not self.verified:
            self.verified_at = None
        super().save(*args, **kwargs)

    @property
    def name(self):
        return self.display_name_bn if get_language() == "bn" and self.display_name_bn else self.display_name

    @property
    def about(self):
        return self.bio_bn if get_language() == "bn" and self.bio_bn else self.bio


class Slot(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="slots")
    starts_at = models.DateTimeField()
    minutes = models.PositiveSmallIntegerField(default=20, choices=[(m, f"{m} min") for m in rules.SLOT_MINUTES])

    class Meta:
        ordering = ["starts_at"]
        constraints = [models.UniqueConstraint(fields=["doctor", "starts_at"], name="doctor_slot_unique_start"),
                       models.CheckConstraint(condition=Q(minutes__in=rules.SLOT_MINUTES), name="doctor_slot_minutes")]

    def __str__(self):
        return f"{self.doctor.display_name} {timezone.localtime(self.starts_at, rules.DHAKA):%Y-%m-%d %H:%M}"
