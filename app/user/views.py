import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.crypto import salted_hmac
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone

from .forms import UserLoginForm, UserRegistrationForm
from doctor.db_access import doctor_for, has_completed_consultation
from skin.models import UserSkinProfile
from skin.throttles import client_ident, rate_count, rate_used
from django.utils.translation import gettext as _


def _claim_anonymous_skin_profile(request, user):
    """
    Attach an anonymous skin profile (analysed while logged out) to an account
    on register or login, so the analysis — including its raw_input — survives,
    shows on the dashboard and is covered by "Delete my data" (S-10).

    Anonymous profiles are written by the skin app with linked_user=None and
    session_key set to the browsing session's key. We re-key the single matching
    row to the new user. This is conservative: it only ever re-points ONE
    genuinely-anonymous row for THIS session, and never touches any other row.
    """
    # No persisted session -> there can be no anonymous profile to claim. The
    # key is None until the session is saved, which happens when the skin flow
    # stores an anonymous profile; a visitor who never analysed has no key here.
    session_key = request.session.session_key
    if not session_key:
        return

    # Match ONLY a genuinely anonymous profile (linked_user IS NULL) for THIS
    # exact session. linked_user__isnull guarantees we never steal a row that
    # already belongs to some other account that happened to reuse a key.
    # Default ordering is -created_at, so .first() is the newest anonymous row.
    anon = UserSkinProfile.objects.filter(
        linked_user__isnull=True, session_key=session_key
    ).first()
    if anon is None:
        return

    # Never clobber: if the new account somehow already has a profile, leave the
    # anonymous one alone rather than creating a second/conflicting row.
    if UserSkinProfile.objects.filter(linked_user=user).exists():
        return

    # Re-key the single row. "updated_at" MUST be in update_fields for its
    # auto_now to fire on a partial save (same pattern as skin.start_routine).
    anon.linked_user = user
    anon.save(update_fields=["linked_user", "updated_at"])


# HD-4 (Sprint 7, H1 and M1): the web login and sign-up had no limits. Failed logins are counted per email (5 in 15
# minutes, like the API's token endpoint) and per address (30 an hour); a locked attempt never reaches the password
# check. Successful logins are not counted. Sign-ups: 10 an hour per address.
LOGIN_FAILURES_PER_EMAIL = (5, 15 * 60)
LOGIN_FAILURES_PER_ADDRESS = (30, 60 * 60)
REGISTRATIONS_PER_ADDRESS = (10, 60 * 60)


def _too_many(request, window):
    from core.errors import too_many_requests      # HD-5: a friendly 429 page

    return too_many_requests(request, retry_after=window)


def login_rate_keys(email, ident):
    """The failure counters for one email and one address (shared by the web and admin logins: one budget)."""
    hashed = salted_hmac("web-login", (email or "").strip().lower()).hexdigest()[:32]       # no email addresses in cache keys
    return f"web-login:email:{hashed}", f"web-login:ip:{ident}"


def _login_keys(request):
    return login_rate_keys(request.POST.get("email"), client_ident(request))


def _save_new_account(form):
    """S8-3: save the account; a phone number already in use is left off rather than refused (it would reveal it)."""
    from django.db import IntegrityError, transaction

    user = form.save(commit=False)
    user.email = user.email.strip().lower()
    if form.phone_taken:
        user.phone_number = None
    try:
        with transaction.atomic():
            user.save()
    except IntegrityError:           # the same email or number a moment ago
        return None
    return user


def _tell_owner_of_signup_attempt(email):
    """S8-3: someone tried to sign up with an email that has an account; its owner hears it, the visitor learns nothing."""
    import hashlib

    from django.core.cache import cache
    from django.core.mail import send_mail
    from django.urls import reverse

    # Sprint 8 security review M2: at most one notice per address a day, so nobody can flood an inbox through it.
    if not cache.add("signup-notice:" + hashlib.sha256(email.strip().lower().encode()).hexdigest(), 1, 24 * 3600):
        return
    body = _("Someone tried to create a Fashion AI account with this email address. You already have an account, so "
             "nothing was changed. If it was you, log in here: %(url)s\n\nIf it wasn't you, you can ignore this email.") % {
        "url": settings.SITE_URL + reverse("login")}
    try:
        send_mail(_("Your Fashion AI account"), body, settings.DEFAULT_FROM_EMAIL, [email])
    except Exception:                # noqa: BLE001 - a mail failure must never change the answer
        import logging
        logging.getLogger(__name__).warning("sign-up notice email failed")


def register(request):
    # HD-4 review M2: only accounts actually made count, so typos on a shared mobile address (CGNAT) lock nobody out.
    register_key = f"web-register:{client_ident(request)}"
    if request.method == "POST" and rate_used(register_key) >= REGISTRATIONS_PER_ADDRESS[0]:
        return _too_many(request, REGISTRATIONS_PER_ADDRESS[1])
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Capture the created user so we can claim any anonymous skin profile
            # left by this session before signup. form.save() on a ModelForm
            # returns the instance.
            rate_count(register_key, REGISTRATIONS_PER_ADDRESS[1])
            user = None if form.email_taken else _save_new_account(form)
            if user is None:
                # S8-3: the same answer as a new account; the address's owner is told by email instead.
                _tell_owner_of_signup_attempt(form.cleaned_data["email"])
            else:
                # Migrate a pre-signup anonymous analysis onto the new account.
                _claim_anonymous_skin_profile(request, user)
                if form.cleaned_data.get("marketing_opt_in"):
                    # DF-4: only a new account; a taken email never changes the existing account's choice.
                    from .marketing import opt_in
                    opt_in(user)

            messages.success(
                request, _("Account created successfully! Please log in.")
            )
            return redirect("login")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    label = form.fields[field].label or field.replace("_", " ").capitalize() if field in form.fields else ""
                    messages.error(request, f"{label}: {error}" if label else error)
    else:
        form = UserRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        email_key, ip_key = _login_keys(request)
        if rate_used(email_key) >= LOGIN_FAILURES_PER_EMAIL[0]:
            return _too_many(request, LOGIN_FAILURES_PER_EMAIL[1])
        if rate_used(ip_key) >= LOGIN_FAILURES_PER_ADDRESS[0]:
            return _too_many(request, LOGIN_FAILURES_PER_ADDRESS[1])
        form = UserLoginForm(request.POST)
        if not form.is_valid():
            rate_count(email_key, LOGIN_FAILURES_PER_EMAIL[1])
            rate_count(ip_key, LOGIN_FAILURES_PER_ADDRESS[1])
        if form.is_valid():
            user = form.get_user()
            # S-10 review: claim a logged-out analysis BEFORE login() cycles the
            # session key, so it joins the account (and "Delete my data" reaches
            # it). An account that already has a profile keeps its own; the
            # anonymous row is then purged after 90 days.
            _claim_anonymous_skin_profile(request, user)
            login(request, user)
            messages.success(request, _("You have successfully logged in."))
            # S8-2: back to the booking that sent them here ("Log in" on the booking form); only this site's own paths.
            target = request.POST.get("next") or request.GET.get("next") or ""
            if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                return redirect(target)
            return redirect("dashboard")
        else:
            messages.error(request, _("Invalid username or password."))
    else:
        form = UserLoginForm()
    return render(request, "accounts/login.html", {"form": form, "google_login_enabled": settings.GOOGLE_LOGIN_ENABLED})


def logout_view(request):
    # HD-8 (security pass L1): only a POST logs out, so another site (an image tag) can't sign a user out.
    # A GET (an old bookmark) shows a one-button page instead.
    if request.method == "POST":
        logout(request)
        return redirect("home")
    if not request.user.is_authenticated:
        return redirect("home")
    return render(request, "accounts/logout.html")


@login_required
def dashboard(request):
    # Two-pillar dashboard. The Skin pillar is driven by the user's saved
    # UserSkinProfile (persisted by the skin app's confirm_result flow); the
    # Fashion pillar is all coming-soon cards rendered in the template.
    #
    # Brief 01 keeps one current profile per user via update_or_create, so
    # .first() returns that single row (or None for a user who has not analysed
    # their skin yet).
    profile = UserSkinProfile.objects.filter(linked_user=request.user).first()

    # skin_profile is a small dict the template consumes, or None for the empty
    # state. Building it here keeps the template free of parsing logic.
    skin_profile = None
    has_routine_started = False
    routine_day = None
    # S-11 (decision 5): a profile without consent is not used until the user agrees.
    consent_needed = profile is not None and not profile.has_consent
    if consent_needed:
        profile = None
    if profile is not None:
        # skin_states was persisted as json.dumps([{state, reason, ...}, ...]).
        # Wrap the load so a malformed or legacy blob degrades to [] instead of
        # raising and returning a 500 for the whole dashboard.
        try:
            skin_states = json.loads(profile.skin_states) if profile.skin_states else []
        except (ValueError, TypeError):
            skin_states = []

        # top_concerns was persisted as comma-separated concern keys. The "if c"
        # guard drops empty strings so a blank field yields [] rather than [''].
        top_concerns = [c for c in profile.top_concerns.split(",") if c]

        skin_profile = {
            "skin_type":         profile.skin_type,
            "primary_concern":   profile.primary_concern,
            "conflict_detected": profile.conflict_detected,
            "is_phased":         profile.is_phased,
            "red_flag":          profile.red_flag,
            "skin_states":       skin_states,
            "top_concerns":      top_concerns,
        }

        # Routine progress for the "Your Progress" card. routine_start_date is
        # set by skin.start_routine; None until the user taps Start.
        has_routine_started = profile.routine_start_date is not None
        if has_routine_started:
            # Day number from calendar dates: +1 so the start day reads as
            # "Day 1" (not "Day 0"). Compared on .date() so the count rolls over
            # at midnight rather than on the 24-hour mark.
            delta_days = (timezone.now().date() - profile.routine_start_date.date()).days
            routine_day = delta_days + 1

    return render(
        request,
        "dashboards/dashboard.html",
        {
            "skin_profile":        skin_profile,
            "has_routine_started": has_routine_started,
            "routine_day":         routine_day,
            "consent_needed":      consent_needed,
            # S8-11 C13: a red-flag badge after a completed consultation says so.
            "seen_doctor":         bool(skin_profile and skin_profile["red_flag"] and has_completed_consultation(request.user, profile.updated_at)),
            "is_doctor":           doctor_for(request.user) is not None,
        },
    )


GOOGLE_STARTS_PER_HOUR = 30


def google_only(view):
    """GR-4: an allauth view that exists only when Google sign-in is configured (otherwise 404, never a 500)."""
    from functools import wraps

    from django.http import Http404

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not settings.GOOGLE_LOGIN_ENABLED:
            raise Http404
        return view(request, *args, **kwargs)
    return wrapper


def google_login(request):
    """GR-4: start Google sign-in (POST). 404 unless configured; 30 starts an hour per client (review M6)."""
    from allauth.socialaccount.providers.google.views import oauth2_login
    from django.http import HttpResponse
    from rest_framework.request import Request

    from skin.throttles import AnonymousSaveThrottle, rate_allowed

    if not settings.GOOGLE_LOGIN_ENABLED:
        from django.http import Http404
        raise Http404
    if request.method == "POST":
        ident = AnonymousSaveThrottle().get_ident(Request(request))
        if not rate_allowed(f"gr4-google:{ident}", GOOGLE_STARTS_PER_HOUR, 3600):
            return HttpResponse(_("Too many sign-in attempts. Try again later."), status=429, content_type="text/plain; charset=utf-8")
    return oauth2_login(request)


def google_callback(request):
    from allauth.socialaccount.providers.google.views import oauth2_callback

    return google_only(oauth2_callback)(request)
