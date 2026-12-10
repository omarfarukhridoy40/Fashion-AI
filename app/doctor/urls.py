from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("doctors/", views.doctor_list, name="doctor_list"),
    # DR-5: the skin result's "Book / Talk to a dermatologist" target (skin.views._optional_url looks it up by name).
    path("book-a-dermatologist/", RedirectView.as_view(pattern_name="doctor_list"), name="book_dermatologist"),
    path("doctors/<int:pk>/", views.doctor_detail, name="doctor_detail"),
    path("doctor/", views.doctor_dashboard, name="doctor_dashboard"),
    path("doctor/slots/<int:slot_id>/delete/", views.doctor_slot_delete, name="doctor_slot_delete"),
    path("doctors/<int:pk>/book/<int:slot_id>/", views.book, name="doctor_book"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/", views.booking_detail, name="booking_detail"),
    path("bookings/<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("bookings/<int:pk>/reschedule/", views.booking_reschedule, name="booking_reschedule"),
    path("bookings/<int:pk>/photos/<int:photo_id>/", views.booking_photo, name="booking_photo"),
    path("doctor/bookings/<int:pk>/", views.doctor_booking, name="doctor_booking"),
    path("doctor/bookings/<int:pk>/cancel/", views.doctor_booking_cancel, name="doctor_booking_cancel"),
    path("doctor/bookings/<int:pk>/video/", views.doctor_booking_video, name="doctor_booking_video"),
    path("doctor/bookings/<int:pk>/notes/", views.doctor_booking_notes, name="doctor_booking_notes"),
    path("doctor/bookings/<int:pk>/routine/", views.doctor_booking_routine, name="doctor_booking_routine"),
]
