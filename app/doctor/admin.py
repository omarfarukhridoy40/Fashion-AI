from django.contrib import admin, messages

from .models import Doctor, Slot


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
