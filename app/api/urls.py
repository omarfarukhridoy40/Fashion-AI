from django.conf import settings
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from . import doctor_views, fashion_views, growth_views, ingredient_views, metrics_views, views

urlpatterns = [
    path("auth/token/", views.TokenView.as_view(), name="api_token"),
    path("skin/analyze/", views.AnalyzeView.as_view(), name="api_skin_analyze"),
    path("skin/camera/", views.CameraView.as_view(), name="api_skin_camera"),
    path("skin/face-ai/", views.FaceAIView.as_view(), name="api_skin_face_ai"),
    path("me/profile/", views.ProfileView.as_view(), name="api_me_profile"),
    path("me/profile/consent/", views.ProfileConsentView.as_view(), name="api_me_profile_consent"),
    path("me/profile/goals/", views.ProfileGoalsView.as_view(), name="api_me_profile_goals"),
    path("trends/", views.TrendPicksView.as_view(), name="api_trends"),
    path("trends/check/", views.TrendCheckView.as_view(), name="api_trend_check"),
    # IC-7: the ingredient checker
    path("products/search/", ingredient_views.ProductSearchView.as_view(), name="api_product_search"),
    path("products/<int:pk>/check/", ingredient_views.ProductCheckView.as_view(), name="api_product_check"),
    path("products/suggest/", ingredient_views.ProductSuggestView.as_view(), name="api_product_suggest"),
    path("medicines/<int:pk>/", ingredient_views.MedicineCheckView.as_view(), name="api_medicine_check"),     # IC-9
    path("medicines/<int:pk>/red-flags/", ingredient_views.MedicineRedFlagView.as_view(), name="api_medicine_red_flags"),
    path("sunscreens/", ingredient_views.SunscreenListView.as_view(), name="api_sunscreen_list"),     # IC-10
    path("ingredients/check/", ingredient_views.IngredientCheckView.as_view(), name="api_ingredient_check"),
    path("ingredients/<slug:key>/", ingredient_views.IngredientDetailView.as_view(), name="api_ingredient_detail"),
    path("share/", growth_views.ShareOptionsView.as_view(), name="api_share"),
    path("share/card/", growth_views.ShareCardView.as_view(), name="api_share_card"),
    path("challenge/", growth_views.ChallengeView.as_view(), name="api_challenge"),
    path("challenge/photos/", growth_views.ChallengePhotosView.as_view(), name="api_challenge_photos"),
    path("challenge/photos/<int:pk>/", growth_views.ChallengePhotoView.as_view(), name="api_challenge_photo"),
    path("occasions/", growth_views.OccasionListView.as_view(), name="api_occasions"),
    path("occasions/<slug:slug>/", growth_views.OccasionDetailView.as_view(), name="api_occasion"),
    path("staff/metrics/", metrics_views.StaffMetricsView.as_view(), name="api_staff_metrics"),
    # CAM-1: aggregate questionnaire drop-off counts (no personal data).
    path("metrics/quiz-step/", views.QuizStepView.as_view(), name="api_quiz_step"),
    # FA-1: the Fashion pillar.
    path("doctors/", doctor_views.DoctorListView.as_view(), name="api_doctor_list"),
    path("doctors/<int:pk>/slots/", doctor_views.DoctorSlotsView.as_view(), name="api_doctor_slots"),
    path("doctor/me/", doctor_views.DoctorMeView.as_view(), name="api_doctor_me"),
    path("doctor/slots/", doctor_views.DoctorSlotCreateView.as_view(), name="api_doctor_slot_create"),
    path("doctor/slots/<int:slot_id>/", doctor_views.DoctorSlotView.as_view(), name="api_doctor_slot"),
    path("bookings/", doctor_views.BookingListView.as_view(), name="api_bookings"),
    path("bookings/<int:pk>/", doctor_views.BookingDetailView.as_view(), name="api_booking"),
    path("bookings/<int:pk>/cancel/", doctor_views.BookingCancelView.as_view(), name="api_booking_cancel"),
    path("bookings/<int:pk>/reschedule/", doctor_views.BookingRescheduleView.as_view(), name="api_booking_reschedule"),
    path("bookings/<int:pk>/photos/", doctor_views.BookingPhotosView.as_view(), name="api_booking_photos"),
    path("bookings/<int:pk>/payment/", doctor_views.BookingPaymentView.as_view(), name="api_booking_payment"),
    path("bookings/<int:pk>/photos/<int:photo_id>/", doctor_views.BookingPhotoView.as_view(), name="api_booking_photo"),
    path("doctor/bookings/", doctor_views.DoctorBookingListView.as_view(), name="api_doctor_bookings"),
    path("doctor/bookings/<int:pk>/", doctor_views.DoctorBookingDetailView.as_view(), name="api_doctor_booking"),
    path("doctor/bookings/<int:pk>/cancel/", doctor_views.DoctorBookingCancelView.as_view(), name="api_doctor_booking_cancel"),
    path("doctor/bookings/<int:pk>/video-link/", doctor_views.DoctorBookingVideoView.as_view(), name="api_doctor_booking_video"),
    path("doctor/bookings/<int:pk>/consultation/", doctor_views.DoctorBookingConsultationView.as_view(), name="api_doctor_booking_consultation"),
    path("me/consultations/", doctor_views.MyConsultationsView.as_view(), name="api_my_consultations"),
    path("doctor/bookings/<int:pk>/routine/", doctor_views.DoctorBookingRoutineView.as_view(), name="api_doctor_booking_routine"),
    path("me/routine-changes/", doctor_views.MyRoutineChangesView.as_view(), name="api_my_routine_changes"),
    path("fashion/", fashion_views.FashionIndexView.as_view(), name="api_fashion_index"),
    path("fashion/profile/", fashion_views.FashionProfileView.as_view(), name="api_fashion_profile"),
    path("fashion/planner/", fashion_views.FashionPlannerView.as_view(), name="api_fashion_planner"),
    path("fashion/suit/", fashion_views.FashionSuitView.as_view(), name="api_fashion_suit"),
    path("fashion/shoes/", fashion_views.FashionShoesView.as_view(), name="api_fashion_shoes"),
    path("fashion/suit/tailor-sheet/", fashion_views.FashionSuitSheetView.as_view(), name="api_fashion_suit_sheet"),
]

# Security review M1: schema and Swagger page only where the owner turned docs on
# (on in development; DJANGO_API_DOCS=1 in production).
if settings.API_DOCS_ENABLED:
    urlpatterns += [
        path("schema/", SpectacularAPIView.as_view(api_version="v1"), name="api_schema"),
        path("docs/", SpectacularSwaggerView.as_view(url_name="api_schema"), name="api_docs"),
    ]
