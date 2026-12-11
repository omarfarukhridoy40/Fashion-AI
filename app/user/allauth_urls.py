"""
GR-4 review H2: the only allauth routes this site exposes. The Google login and callback (404 unless configured),
the social error, cancel and signup pages, and the names allauth reverses, pointed at our own pages: no allauth
email management, password or account-connection pages exist.
"""

from allauth.socialaccount import views as social_views
from django.urls import path
from django.views.generic import RedirectView

from . import views


def to(name):
    return RedirectView.as_view(pattern_name=name, query_string=True)


urlpatterns = [
    path("google/login/", views.google_login, name="google_login"),
    path("google/login/callback/", views.google_callback, name="google_callback"),
    path("3rdparty/login/cancelled/", social_views.login_cancelled, name="socialaccount_login_cancelled"),
    path("3rdparty/login/error/", social_views.login_error, name="socialaccount_login_error"),
    path("3rdparty/signup/", views.google_only(social_views.signup), name="socialaccount_signup"),
    # Names allauth may reverse: our own pages instead of allauth's.
    path("login/", to("login"), name="account_login"),
    path("signup/", to("register"), name="account_signup"),
    path("logout/", to("logout"), name="account_logout"),
    path("inactive/", to("login"), name="account_inactive"),
    path("3rdparty/", to("dashboard"), name="socialaccount_connections"),
    path("email/", to("dashboard"), name="account_email"),
    path("password/change/", to("dashboard"), name="account_change_password"),
    path("password/set/", to("dashboard"), name="account_set_password"),
    path("password/reset/", to("login"), name="account_reset_password"),
    path("reauthenticate/", to("login"), name="account_reauthenticate"),
]
