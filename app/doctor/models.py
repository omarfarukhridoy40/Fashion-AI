"""
Sprint 5: doctor booking. DR-1 holds the doctor profile and their slots. A user
is a doctor when they have a Doctor row (created by the owner in the admin).
Only the owner sets `verified`, after checking the BMDC number by hand (RS-13 §3);
unverified doctors are never listed and can't be booked.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.core.files.storage import storages
from django.db import models
from django.db.models import Q
from django.core.signals import setting_changed
from django.dispatch import receiver
from django.utils import timezone
from django.utils.functional import LazyObject, empty
from django.utils.translation import get_language

from . import rules


def _https_video_link(value):
    """DR-4 review M5 / S8-5: the doctor's default call link gets the same check as a pasted one (Google Meet only)."""
    if value and not rules.video_link_ok(value):
        raise ValidationError("Only a Google Meet link is accepted, like https://meet.google.com/abc-defg-hij.")


class Doctor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doctor_profile")
    display_name = models.CharField(max_length=100, help_text="As patients see it, e.g. 'Dr. Ayesha Rahman'.")
    display_name_bn = models.CharField(max_length=100, blank=True)
    default_video_link = models.URLField(max_length=300, blank=True, validators=[_https_video_link],
                                         help_text="S8-5: optional Google Meet link used for every booking. Empty: the doctor pastes one per booking.")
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


class _PrivateStorage(LazyObject):
    """Resolves STORAGES['private'] on use (and again after a settings change), not once at import."""

    def _setup(self):
        self._wrapped = storages["private"]


PRIVATE_STORAGE = _PrivateStorage()


@receiver(setting_changed)
def _reset_private_storage(*, setting, **kwargs):
    if setting == "STORAGES":
        PRIVATE_STORAGE._wrapped = empty


def private_storage():
    """DR-2: booking photos never go to the public media folder (ARCHITECTURE.md §6); see STORAGES['private']."""
    return PRIVATE_STORAGE


def booking_photo_path(instance, filename):
    # Random name: nothing about the patient in the path.
    import uuid
    return f"booking-photos/{instance.booking_id}/{uuid.uuid4().hex}.jpg"


class Booking(models.Model):
    """A patient's consultation booking. CASCADE from the patient: it is health data (delete-my-data covers it)."""

    STATUS_CHOICES = [(rules.PENDING, "Waiting for payment"), (rules.PAID, "Payment sent, waiting for confirmation"),
                      (rules.CONFIRMED, "Confirmed"), (rules.COMPLETED, "Completed"), (rules.CANCELLED, "Cancelled")]

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doctor_bookings")
    # PROTECT: a booked slot or a doctor with bookings can't be deleted; hide the doctor (unverify) instead.
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="bookings")
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name="bookings")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=rules.PENDING, db_index=True)
    fee_bdt = models.PositiveIntegerField(help_text="Copied from the doctor at booking time.")
    reason = models.TextField(blank=True, max_length=rules.REASON_MAX)
    share_result = models.BooleanField(default=False)
    result_snapshot = models.JSONField(default=dict, blank=True)
    consent_at = models.DateTimeField(help_text="When the patient agreed to share this booking's details with the doctor.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    CANCELLED_BY = [("patient", "Patient"), ("doctor", "Doctor"), ("owner", "Owner"), ("system", "System")]
    cancelled_by = models.CharField(max_length=10, blank=True, choices=CANCELLED_BY)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    video_link = models.URLField(max_length=300, blank=True)    # DR-4: set when the booking is confirmed
    # DR-3: bKash Stage A (manual).
    bkash_txid = models.CharField("bKash transaction ID", max_length=20, blank=True, db_index=True)
    payment_submitted_at = models.DateTimeField(null=True, blank=True)
    payment_confirmed_at = models.DateTimeField(null=True, blank=True)
    pay_window_from = models.DateTimeField(null=True, blank=True, help_text="Start of the payment window when it was restarted (reject).")
    payment_attempts = models.PositiveSmallIntegerField(default=0)
    payment_confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["slot"], condition=Q(status__in=rules.ACTIVE + (rules.COMPLETED,)),
                                               name="doctor_one_booking_per_slot"),
                       # DR-3: one transaction can pay for one booking only.
                       models.UniqueConstraint(fields=["bkash_txid"], condition=~Q(bkash_txid=""), name="doctor_txid_used_once")]

    def __str__(self):
        return f"Booking {self.pk}: {self.doctor.display_name}, {self.get_status_display()}"


class BookingPhoto(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="photos")
    image = models.FileField(storage=private_storage, upload_to=booking_photo_path, max_length=200)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]


class ConsultationNote(models.Model):
    """
    DR-4: the doctor's notes and recommendations after a consultation. Health data: shown
    only to the patient and the booking's doctor, never in the admin; deleted with the
    booking (CASCADE from the patient, so delete-my-data removes it).
    """

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="consultation")
    notes = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    follow_up_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes_sent_at = models.DateTimeField(null=True, blank=True)
    follow_up_sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Consultation note for booking {self.booking_id}"


class RoutineChange(models.Model):
    """
    DR-6: one change a doctor made to a patient's skincare routine. Append-only: the log and the
    source of truth at once (the latest row per part and step type wins; 'revert' hands it back to
    the engine). Health data: CASCADE from the patient and removed by delete-my-data.
    """

    ACTIONS = [("add", "Add"), ("change", "Change"), ("remove", "Remove"), ("revert", "Back to the app's step")]

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="routine_changes")
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="routine_changes")
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name="routine_changes")
    part = models.CharField(max_length=10, choices=[("morning", "Morning"), ("night", "Night")])
    step_type = models.CharField(max_length=40)
    action = models.CharField(max_length=10, choices=ACTIONS)
    instruction = models.CharField(max_length=300, blank=True)
    note = models.CharField(max_length=300, blank=True)
    pregnancy_confirmed = models.BooleanField(default=False)
    # S8-6 (owner decision 6): a prescription by a BMDC-verified doctor (their responsibility). This row is its log.
    is_prescription = models.BooleanField(default=False)
    # Clinical review 1/4: the patient's safety flags when the doctor made the change; a new flag later pauses it.
    safety_context = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]
        indexes = [models.Index(fields=["patient", "created_at"], name="doctor_routinechange_patient")]

    def __str__(self):
        return f"{self.action} {self.part} {self.step_type} for patient {self.patient_id}"


class UsedTxid(models.Model):
    """
    Sprint 5 security review H1: a payment ledger that survives delete-my-data. When a booking with a
    bKash TxID is deleted, its hash, fee and payment state stay here (no link to the patient), so the
    same TxID can't pay for another booking and the owner keeps the refund trail.
    """

    txid_hash = models.CharField(max_length=64, unique=True)
    fee_bdt = models.PositiveIntegerField()
    status = models.CharField(max_length=20)
    # S8-7 (owner decision 7): an anonymised payment record keeps the amount, the dates (no times) and the TxID hash.
    submitted_at = models.DateField(null=True, blank=True)
    confirmed_at = models.DateField(null=True, blank=True)
    recorded_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Used TxID ({self.status}, BDT {self.fee_bdt})"
