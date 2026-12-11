"""
S8-2 (owner decision 2, 11 December 2026): an account is made only at booking, inside the booking flow.

The quiz and results stay anonymous. On the booking page a visitor who isn't signed in fills in the shortest
sign-up there is (name, email, phone, password): we create the account (or sign in an existing one when the
password matches), claim the anonymous skin result from this session, sign them in and book. No email
verification (owner decision). The same limits as the web sign-up and login apply.
"""

import secrets

from django.contrib.auth import authenticate, login
from django.db import IntegrityError, transaction
from django.utils.text import slugify

from skin.throttles import client_ident, rate_count, rate_used

from .models import User


def _unique_username(email):
    base = slugify((email or "").split("@")[0])[:30] or "user"
    for _attempt in range(20):
        candidate = f"{base}-{secrets.token_hex(3)}"
        if not User.objects.filter(username=candidate).exists():
            return candidate
    return f"user-{secrets.token_hex(8)}"


def _split_name(full_name):
    parts = (full_name or "").strip().split(None, 1)
    first = parts[0][:50] if parts else ""
    last = parts[1][:50] if len(parts) > 1 else ""
    return first, last


def account_for_booking(request, data):
    """
    Sign the visitor in for a booking. Returns (user, None) or (None, code):
    "limited" (too many attempts from this address or for this email), "signin" (an account with this email
    exists and the password doesn't match it).
    """
    from .views import (LOGIN_FAILURES_PER_ADDRESS, LOGIN_FAILURES_PER_EMAIL, REGISTRATIONS_PER_ADDRESS,
                        _claim_anonymous_skin_profile, login_rate_keys)

    email = User.objects.normalize_email(data["email"]).strip().lower()      # S8-2 review L3: one case for every email
    ident = client_ident(request)
    existing = User.objects.filter(email__iexact=email).first()
    if existing is not None:
        # A sign-in: the login's own failure budget (one budget for the web, admin and booking logins).
        email_key, ip_key = login_rate_keys(email, ident)
        if rate_used(email_key) >= LOGIN_FAILURES_PER_EMAIL[0] or rate_used(ip_key) >= LOGIN_FAILURES_PER_ADDRESS[0]:
            return None, "limited"
        user = authenticate(request, username=existing.email, password=data["password"])
        if user is None or not user.is_active:
            rate_count(email_key, LOGIN_FAILURES_PER_EMAIL[1])
            rate_count(ip_key, LOGIN_FAILURES_PER_ADDRESS[1])
            return None, "signin"
    else:
        register_key = f"web-register:{ident}"
        if rate_used(register_key) >= REGISTRATIONS_PER_ADDRESS[0]:
            return None, "limited"
        first, last = _split_name(data["name"])
        phone = (data.get("phone_number") or "").strip() or None
        # PROVISIONAL (S8-2/S8-3): a phone number already on another account is not saved here rather than
        # refused, so the form never tells anyone which numbers are registered. The patient can add it later.
        if phone and User.objects.filter(phone_number=phone).exists():
            phone = None
        user = None
        # S8-2 review L1/L2: a clash on the phone number or username (a race) retries once without the phone and with a
        # new username; only an email that now exists is a sign-in problem.
        for attempt_phone in (phone, None):
            try:
                with transaction.atomic():
                    user = User(first_name=first, last_name=last, email=email, username=_unique_username(email), phone_number=attempt_phone)
                    user.set_password(data["password"])
                    user.save()
                break
            except IntegrityError:
                user = None
                if User.objects.filter(email__iexact=email).exists():      # the same email, a moment ago (a double tap)
                    return None, "signin"
        if user is None:
            return None, "signin"
        rate_count(register_key, REGISTRATIONS_PER_ADDRESS[1])
    _claim_anonymous_skin_profile(request, user)          # before login() cycles the session key
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return user, None
