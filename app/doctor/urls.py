from django.urls import path

from . import views

urlpatterns = [
    path("doctors/", views.doctor_list, name="doctor_list"),
    path("doctors/<int:pk>/", views.doctor_detail, name="doctor_detail"),
    path("doctor/", views.doctor_dashboard, name="doctor_dashboard"),
    path("doctor/slots/<int:slot_id>/delete/", views.doctor_slot_delete, name="doctor_slot_delete"),
]
