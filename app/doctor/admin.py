from django.contrib import admin, messages

from . import services
from .models import Booking, Doctor, Slot


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("display_name", "bmdc_number", "verified", "verified_at", "fee_bdt", "user")
    list_filter = ("verified", "speaks_bangla", "speaks_english")
    search_fields = ("display_name", "display_name_bn", "bmdc_number", "user__email")
    raw_id_fields = ("user",)
    readonly_fields = ("verified_at", "created_at")
    actions = ["unverify"]

    @admin.action(description="Remove verification (hide from patients)")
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
    list_filter = ("status", "doctor")
    search_fields = ("bkash_txid", "patient__email")
    list_select_related = ("doctor", "slot")
    fields = ("doctor", "slot", "patient", "status", "fee_bdt", "bkash_txid", "payment_submitted_at", "payment_confirmed_at",
              "payment_confirmed_by", "created_at", "cancelled_at", "cancelled_by")
    readonly_fields = fields
    actions = ["confirm_payments", "reject_payments", "cancel_bookings"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Time (Bangladesh)", ordering="slot__starts_at")
    def slot_time(self, booking):
        return services.local_text(booking.slot.starts_at)

    @admin.action(description="Confirm payment (I found this TxID and amount in the bKash statement)")
    def confirm_payments(self, request, queryset):
        done = sum(services.confirm_payment(b, request.user) for b in queryset)
        self.message_user(request, f"{done} booking(s) confirmed; {queryset.count() - done} skipped (not 'Payment sent').",
                          messages.SUCCESS if done else messages.WARNING)

    @admin.action(description="Reject payment (TxID not found): ask the patient again")
    def reject_payments(self, request, queryset):
        done = sum(services.reject_payment(b) for b in queryset)
        self.message_user(request, f"{done} payment(s) rejected.", messages.SUCCESS if done else messages.WARNING)

    @admin.action(description="Cancel booking (refund by hand if paid)")
    def cancel_bookings(self, request, queryset):
        done = sum(services.cancel_booking(b, by="owner") for b in queryset)
        self.message_user(request, f"{done} booking(s) cancelled.", messages.SUCCESS if done else messages.WARNING)
