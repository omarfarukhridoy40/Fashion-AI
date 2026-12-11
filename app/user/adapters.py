"""GR-4: django-allauth adapters. Local signup stays on our own register page; Google accounts get no phone number."""

import secrets

from allauth.account.adapter import DefaultAccountAdapter
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import redirect
from django.utils.translation import gettext as _
from django.utils.text import slugify


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request):
        return False             # email signup is our own register view (it asks for the phone number)


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(self, request, sociallogin):
        return settings.GOOGLE_LOGIN_ENABLED

    def pre_social_login(self, request, sociallogin):
        """
        Review H1: a Google email that already belongs to a password account is sent back to our login page with
        a message (never joined automatically: PROVISIONAL, the owner decides). Review M4: a returning Google user
        keeps an analysis made while logged out (before login() cycles the session key).
        """
        from .views import _claim_anonymous_skin_profile

        if sociallogin.is_existing:
            _claim_anonymous_skin_profile(request, sociallogin.user)
            return
        email = (sociallogin.user.email or "").strip()
        if email and get_user_model().objects.filter(email__iexact=email).exists():
            messages.error(request, _("An account with this email already exists. Sign in with your email and password."))
            raise ImmediateHttpResponse(redirect("login"))

    def save_user(self, request, sociallogin, form=None):
        from .views import _claim_anonymous_skin_profile

        user = super().save_user(request, sociallogin, form)
        _claim_anonymous_skin_profile(request, user)          # review M4: a first Google sign-in keeps the analysis too
        return user

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        user.first_name = (user.first_name or data.get("first_name") or "")[:50]
        user.last_name = (user.last_name or data.get("last_name") or "")[:50]
        user.phone_number = None                    # unique, so empty strings would clash
        if not user.username:
            base = slugify((user.email or "").split("@")[0])[:30] or "user"
            user.username = f"{base}-{secrets.token_hex(3)}"
        return user
