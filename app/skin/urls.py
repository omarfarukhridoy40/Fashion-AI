from django.urls import path
from . import checker_views, progress_views, scan, trend_views, views

urlpatterns = [
    path('', views.skin_form, name='skin_form'),
    path('confirm/', views.confirm_result, name='confirm_result'),
    path('my-routine/', views.my_routine, name='my_routine'),
    path('start-routine/', views.start_routine, name='start_routine'),
    path('delete-my-data/', views.delete_my_data, name='delete_my_data'),
    path('consent/', views.give_consent, name='skin_consent'),
    path('progress/', progress_views.skin_progress, name='skin_progress'),     # DF-2
    path('trends/', trend_views.trend_picks, name='trend_picks'),
    path('trends/check/', trend_views.trend_check, name='trend_check'),
    # IC-7: the ingredient checker
    path('check/', checker_views.ingredient_search, name='ingredient_search'),
    path('check/p/<int:pk>/', checker_views.product_check, name='product_check'),
    path('check/m/<int:pk>/', checker_views.medicine_check, name='medicine_check'),     # IC-9: a medicine entry
    path('check/sunscreens/', checker_views.sunscreen_list, name='sunscreen_list'),       # IC-10
    path('check/paste/', checker_views.ingredient_paste, name='ingredient_paste'),
    path('check/scan/', scan.label_scan, name='label_scan'),                         # SC-2
    path('check/i/<slug:key>/', checker_views.ingredient_detail, name='ingredient_detail'),
    path('check/suggest/', checker_views.product_suggest, name='product_suggest'),
]
