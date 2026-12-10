"""GR-4: django-allauth adapters. Local signup stays on our own register page; Google accounts get no phone number."""

import secrets

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.utils.text import slugify


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request):
        return False             # email signup is our own register view (it asks for the phone number)


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(self, request, sociallogin):
        return settings.GOOGLE_LOGIN_ENABLED

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        user.first_name = (user.first_name or data.get("first_name") or "")[:50]
        user.last_name = (user.last_name or data.get("last_name") or "")[:50]
        user.phone_number = None                    # unique, so empty strings would clash
        if not user.username:
            base = slugify((user.email or "").split("@")[0])[:30] or "user"
            user.username = f"{base}-{secrets.token_hex(3)}"
        return user
