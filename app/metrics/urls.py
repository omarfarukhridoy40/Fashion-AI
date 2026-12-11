from django.urls import path

from . import views

urlpatterns = [
    path("staff/metrics/", views.staff_metrics, name="staff_metrics"),
]
