from django.urls import path

from . import views

urlpatterns = [
    path("share/", views.share, name="share"),
    path("share/card.png", views.share_card, name="share_card"),
    path("r/<slug:code>/", views.referral, name="referral"),
]
