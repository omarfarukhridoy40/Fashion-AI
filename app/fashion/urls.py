from django.urls import path

from . import views

urlpatterns = [
    path("", views.fashion_home, name="fashion_home"),
]
