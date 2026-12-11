from django.contrib import admin, messages
from django.template.response import TemplateResponse

from django.utils.html import format_html

from . import rules, services
from .models import Booking, Doctor, RoutineChange, Slot

BMDC_SITE = "https://bmdc.org.bd"


class BmdcCheckFilter(admin.SimpleListFilter):
    """HD-7: the owner's weekly job, in plain words."""
    title = "BMDC check"
    parameter_name = "bmdc"

    def lookups(self, request, model_admin):
        return [("waiting", "Waiting for you: not checked yet"), ("verified", "Checked and shown to patients")]

    def queryset(self, request, queryset):
        if self.value() == "waiting":
            return queryset.filter(verified=False)
        if self.value() == "verified":
            return queryset.filter(verified=True)
        return queryset


class NeedsYouFilter(admin.SimpleListFilter):
    """HD-7: bookings the owner has to act on."""
    title = "Needs you"
    parameter_name = "needs"

    def lookups(self, request, model_admin):
        return [("payment", "Waiting for you: payment to check")]

    def queryset(self, request, queryset):
        if self.value() == "payment":
            return queryset.filter(status=rules.PAID).order_by("payment_submitted_at")      # oldest first
        return queryset


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("display_name", "bmdc_number", "check_on_bmdc", "verified", "verified_at", "fee_bdt", "user")
    list_filter = (BmdcCheckFilter, "speaks_bangla", "speaks_english")
    search_fields = ("display_name", "display_name_bn", "bmdc_number", "user__email")
    raw_id_fields = ("user",)
    readonly_fields = ("verified_at", "created_at")
    ordering = ("verified", "-created_at")          # HD-7: doctors waiting for a check come first
    actions = ["verify", "unverify"]

    @admin.display(description="Check")
    def check_on_bmdc(self, doctor):
        return format_html('<a href="{}" target="_blank" rel="noopener noreferrer">Open the BMDC site</a>', BMDC_SITE)

    @admin.action(description="Verify (I found this BMDC number and this name on bmdc.org.bd)", permissions=["change"])
    def verify(self, request, queryset):
        count = 0
        for doctor in queryset.filter(verified=False):     # save() sets verified_at
            doctor.verified = True
            doctor.save()
            self.log_change(request, doctor, "Verified (BMDC checked).")
            count += 1
        self.message_user(request, f"{count} doctor(s) verified and shown to patients.", messages.SUCCESS)

    @admin.action(permissions=["change"], description="Remove verification (hide from patients)")
    def unverify(self, request, queryset):
        for doctor in queryset:     # save() keeps verified_at in step
            doctor.verified = False
            doctor.save()
        self.message_user(request, f"{queryset.count()} doctor(s) hidden from patients.", messages.SUCCESS)


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ("doctor", "starts_at", "minutes")
    list_filter = ("doctor",)
    list_select_related = ("doctor",)
    date_hierarchy = "starts_at"


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """
    DR-3: the owner checks bKash payments here. Only booking and payment facts are
    shown; the patient's note, shared skin result and photos (health data) are not.
    """

    list_display = ("id", "doctor", "slot_time", "status", "fee_bdt", "bkash_txid", "payment_submitted_at", "payment_confirmed_at")
    list_filter = (NeedsYouFilter, "status", "doctor")
    search_fields = ("bkash_txid", "patient__email")
    list_select_related = ("doctor", "slot")
    fields = ("doctor", "slot", "patient", "status", "fee_bdt", "bkash_txid", "payment_submitted_at", "payment_confirmed_at",
              "payment_confirmed_by", "created_at", "cancelled_at", "cancelled_by")
    readonly_fields = fields
    actions = ["confirm_payments", "reject_payments", "cancel_bookings"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        # DR-3 review H2: a booking row is the payment record; cancel it, never delete it.
        return False

    @admin.display(description="Time (Bangladesh)", ordering="slot__starts_at")
    def slot_time(self, booking):
        return services.local_text(booking.slot.starts_at)

    @admin.action(description="Confirm payment (I found this TxID and amount in the bKash statement)", permissions=["change"])
    def confirm_payments(self, request, queryset):
        """
        DR-3 review H1: an intermediate page shows each booking's TxID and fee; the owner confirms
        exactly those TxIDs, and a booking whose TxID changed meanwhile is skipped.
        """
        if not request.user.is_superuser:      # security review L3: only the owner confirms money
            self.message_user(request, "Only the owner (a superuser) can confirm payments.", messages.ERROR)
            return None
        bookings = list(queryset.select_related("doctor", "slot"))
        if request.POST.get("post") != "yes":
            return TemplateResponse(request, "admin/doctor/booking/confirm_payments.html", {
                **self.admin_site.each_context(request), "title": "Confirm bKash payments", "opts": self.model._meta,
                "bookings": [b for b in bookings if b.status == "payment_submitted"], "skipped": [b for b in bookings if b.status != "payment_submitted"],
                "action_checkbox_name": admin.helpers.ACTION_CHECKBOX_NAME})
        done = 0
        for booking in bookings:
            checked = request.POST.get(f"txid_{booking.pk}", "")
            if services.confirm_payment(booking, request.user, checked):
                self.log_change(request, booking, f"Payment confirmed (bKash TxID {checked}).")
                done += 1
        self.message_user(request, f"{done} booking(s) confirmed; {len(bookings) - done} skipped (not 'Payment sent', past, or the TxID changed).",
                          messages.SUCCESS if done else messages.WARNING)
        return None

    @admin.action(description="Reject payment (TxID not found): ask the patient again", permissions=["change"])
    def reject_payments(self, request, queryset):
        done = 0
        for booking in queryset:
            txid = booking.bkash_txid
            if services.reject_payment(booking):
                self.log_change(request, booking, f"Payment rejected (bKash TxID {txid} not found).")     # review H2: audit
                done += 1
        self.message_user(request, f"{done} payment(s) rejected; {queryset.count() - done} skipped.", messages.SUCCESS if done else messages.WARNING)

    @admin.action(description="Cancel booking (refund by hand if paid)", permissions=["change"])
    def cancel_bookings(self, request, queryset):
        done = 0
        for booking in queryset:
            if services.cancel_booking(booking, by="owner"):
                self.log_change(request, booking, "Cancelled by the owner.")
                done += 1
        self.message_user(request, f"{done} booking(s) cancelled; {queryset.count() - done} skipped.", messages.SUCCESS if done else messages.WARNING)


@admin.register(RoutineChange)
class RoutineChangeAdmin(admin.ModelAdmin):
    """S8-6 (owner decision 6): the log of every doctor's routine change, prescriptions included. Read-only."""

    list_display = ["created_at", "doctor", "booking", "part", "step_type", "action", "is_prescription", "pregnancy_confirmed"]
    list_filter = ["is_prescription", "action", "part"]
    date_hierarchy = "created_at"
    raw_id_fields = ["patient", "doctor", "booking"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
