from django.urls import path

from . import seo, views

urlpatterns = [
    path("share/", views.share, name="share"),
    path("share/card.png", views.share_card, name="share_card"),
    path("r/<slug:code>/", views.referral, name="referral"),
    path("challenge/", views.challenge_page, name="challenge"),
    path("occasions/<slug:slug>/", seo.occasion, name="occasion"),
    path("bn/occasions/<slug:slug>/", seo.occasion, {"lang": "bn"}, name="occasion_bn"),
    path("sitemap.xml", seo.sitemap, name="sitemap"),
    path("robots.txt", seo.robots, name="robots"),
    path("challenge/photos/<int:pk>/", views.challenge_photo, name="challenge_photo"),
    path("challenge/photos/<int:pk>/delete/", views.challenge_photo_delete, name="challenge_photo_delete"),
    path("challenge/<slug:action>/", views.challenge_action, name="challenge_action"),
]
