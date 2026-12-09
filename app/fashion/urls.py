from django.urls import path

from . import views

urlpatterns = [
    path("", views.fashion_home, name="fashion_home"),
    path("profile/", views.fashion_profile, name="fashion_profile"),
    path("profile/result/", views.fashion_profile_result, name="fashion_profile_result"),
    path("profile/delete/", views.fashion_profile_delete, name="fashion_profile_delete"),
    path("planner/", views.fashion_planner, name="fashion_planner"),
    path("suit/", views.fashion_suit, name="fashion_suit"),
    path("shoes/", views.fashion_shoes, name="fashion_shoes"),
    path("suit/tailor-sheet/", views.fashion_suit_sheet, name="fashion_suit_sheet"),
]
