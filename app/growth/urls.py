from django.urls import path

from . import views

urlpatterns = [
    path("share/", views.share, name="share"),
    path("share/card.png", views.share_card, name="share_card"),
    path("r/<slug:code>/", views.referral, name="referral"),
    path("challenge/", views.challenge_page, name="challenge"),
    path("challenge/photos/<int:pk>/", views.challenge_photo, name="challenge_photo"),
    path("challenge/photos/<int:pk>/delete/", views.challenge_photo_delete, name="challenge_photo_delete"),
    path("challenge/<slug:action>/", views.challenge_action, name="challenge_action"),
]
