"""DF-4 (decision N-7): account settings, the signed opt-out link, and the staff CSV."""

from django.urls import path

from . import marketing_views

urlpatterns = [
    path("account/settings/", marketing_views.account_settings, name="account_settings"),
    path("account/unsubscribe/<str:token>/", marketing_views.unsubscribe, name="marketing_unsubscribe"),
    path("staff/marketing-opt-ins.csv", marketing_views.staff_marketing_csv, name="staff_marketing_csv"),
]
