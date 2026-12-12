from django.contrib import admin

from .models import User


class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "username", "first_name", "last_name", "is_staff", "is_superuser", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active", "date_joined")
    search_fields = ("email", "username", "first_name", "last_name")
    ordering = ("-date_joined",)
    # DF-4 (N-7): staff can see the marketing choice but never set it; only the person's own tick opts them in.
    readonly_fields = ("date_joined", "last_login", "marketing_opt_in", "marketing_opt_in_at", "marketing_text_version")

    fieldsets = (
        (None, {"fields": ("email", "password", "username")}),
        ("Personal Info", {"fields": ("first_name", "last_name", "phone_number")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser")}),
        ("Important dates", {"fields": ("date_joined", "last_login")}),
        ("Marketing (DF-4)", {"fields": ("marketing_opt_in", "marketing_opt_in_at", "marketing_text_version")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "username",
                    "password1",
                    "password2",
                    "first_name",
                    "last_name",
                    "phone_number",
                ),
            },
        ),
    )


admin.site.register(User, UserAdmin)
