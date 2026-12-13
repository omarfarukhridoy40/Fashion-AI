from django.urls import path

from . import views

urlpatterns = [
    path("", views.shelf_page, name="shelf"),
    path("consent/", views.shelf_consent, name="shelf_consent"),
    path("add/", views.shelf_add_product, name="shelf_add_product"),
    path("add-list/", views.shelf_add_list, name="shelf_add_list"),
    path("items/<int:pk>/", views.shelf_item, name="shelf_item"),
    path("items/<int:pk>/remove/", views.shelf_item_remove, name="shelf_item_remove"),
    path("items/<int:pk>/reacted/", views.shelf_item_reacted, name="shelf_item_reacted"),     # F2
    path("items/<int:pk>/patch/", views.shelf_patch, name="shelf_patch"),
    path("avoid/add/", views.shelf_avoid_add, name="shelf_avoid_add"),
    path("avoid/<int:pk>/remove/", views.shelf_avoid_remove, name="shelf_avoid_remove"),
    path("delete/", views.shelf_delete, name="shelf_delete"),
    path("share/", views.shelf_share, name="shelf_share"),
    path("s/<str:token>/", views.shelf_shared, name="shelf_shared"),
    path("s/<str:token>/card.png", views.shelf_shared_card, name="shelf_shared_card"),
]
