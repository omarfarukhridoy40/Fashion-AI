"""GR-1 share cards and referral links."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import FileResponse, Http404, HttpResponse, QueryDict
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.translation import gettext, gettext_lazy as _
from django.views.decorators.http import require_POST

from skin.throttles import click_counted, rate_allowed

from . import cards, challenge_services, services
from .models import GlowPhoto, ReferralCode

CARDS_PER_HOUR = 60


def card_request(request):
    """(kind, size, language, fields) from the query, or None when invalid."""
    kind, size = request.GET.get("kind", ""), request.GET.get("size", "wide")
    lang = request.GET.get("lang", translation.get_language())
    if kind not in services.FIELDS or size not in cards.SIZES or lang not in ("en", "bn"):
        return None
    if lang == "bn" and not cards.bangla_supported():
        lang = "en"                          # no shaping engine: an English card, never broken Bangla
    return kind, size, lang, [f for f in request.GET.getlist("f") if f in services.FIELDS[kind]]


def card_response(request, user=None):
    """The PNG response (web and API). `user` is the API's authenticated user (token auth sets it on the DRF request)."""
    user = user or request.user
    parsed = card_request(request)
    if parsed is None:
        raise Http404
    kind, size, lang, fields = parsed
    if not rate_allowed(f"gr1-card:{user.pk}", CARDS_PER_HOUR, 3600):
        return HttpResponse(status=429)
    with translation.override(lang):
        png = services.card_png(user, kind, size, fields)
    if png is None:
        raise Http404
    response = HttpResponse(png, content_type="image/png")
    response["Cache-Control"] = "private, no-store"
    response["Content-Language"] = lang
    if request.GET.get("download"):
        response["Content-Disposition"] = f'attachment; filename="fashion-ai-{kind}-{size}.png"'
    return response


def _query(kind, request, ticked):
    if not kind:
        return ""
    query = QueryDict(mutable=True)
    query["kind"] = kind
    query["size"] = request.GET.get("size") if request.GET.get("size") in cards.SIZES else "wide"
    query["lang"] = request.GET.get("lang") if request.GET.get("lang") in ("en", "bn") else translation.get_language()
    query.setlist("f", [f for f in ticked if f in services.FIELDS[kind]])
    return query.urlencode()


@login_required
def share(request):
    """Pick a card, tick what to include, preview and download it."""
    available = services.available(request.user)
    kind = request.GET.get("kind") if request.GET.get("kind") in available else next(iter(available), None)
    ticked = request.GET.getlist("f") if "f" in request.GET else (list(services.FIELDS[kind])[:1] if kind else [])
    context = {
        "kinds": [{"key": k, "label": services.KINDS[k], "available": k in available} for k in services.KINDS],
        "kind": kind, "size": request.GET.get("size", "wide") if request.GET.get("size") in cards.SIZES else "wide",
        "lang": request.GET.get("lang") if request.GET.get("lang") in ("en", "bn") else translation.get_language(),
        "fields": [{"key": f, "label": label, "value": available[kind].get(f), "ticked": f in ticked}
                   for f, label in services.FIELDS[kind].items() if available[kind].get(f)] if kind else [],
        "bangla_supported": cards.bangla_supported(),
        "query": _query(kind, request, ticked),
        "referral_url": services.referral_url(request.user),
    }
    return render(request, "growth/share.html", context)


@login_required
def share_card(request):
    return card_response(request)


def referral(request, code):
    """/r/<code>/: count the visit (once per visitor in 10 minutes, no visitor data kept), remember the code, go home."""
    if ReferralCode.objects.filter(code=code).exists():
        if click_counted(request, f"ref-{code}"):
            ReferralCode.objects.filter(code=code).update(visits=F("visits") + 1)
        request.session["ref"] = code
    return redirect("home")


# --- GR-2: 28-Day Glow Challenge -------------------------------------------------------------------------------

PHOTO_ERRORS = {
    "consent": _("Tick the photo consent first."),
    "photos_off": _("Photo upload is not available yet."),
    "kind": _("Choose before or after."),
    "photo_count": _("You can keep up to 4 photos. Delete one first."),
    "photo_size": _("Each photo must be under 5 MB."),
    "photo_type": _("Use a JPEG, PNG or WEBP photo."),
}
CHECKIN_ERRORS = {"change": _("Choose how your skin has changed."), "not_due": _("This check-in is not open now.")}


@login_required
def challenge_page(request):
    item = challenge_services.get(request.user)
    context = {"challenge": challenge_services.state(item) if item else None, "max_photos": challenge_services.MAX_PHOTOS}
    response = render(request, "growth/challenge.html", context)
    response["Cache-Control"] = "no-store"
    return response


@login_required
@require_POST
def challenge_action(request, action):
    item = challenge_services.get(request.user)
    if action == "start":
        challenge_services.start(request.user)
        messages.success(request, gettext("Your 28-Day Glow Challenge has started. Do your routine and tick today."))
    elif item is None:
        raise Http404
    elif action == "done":
        if not challenge_services.mark_done(item):
            messages.info(request, gettext("This challenge is over. Start a new one any time."))
    elif action == "checkin":
        checkpoint = request.POST.get("checkpoint", "")
        error = challenge_services.check_in(item, int(checkpoint) if checkpoint.isdigit() else 0, request.POST.get("change", ""))
        if error:
            messages.error(request, CHECKIN_ERRORS[error])
    elif action == "photo-consent":
        challenge_services.set_photo_consent(item, request.POST.get("agree") == "yes")
    elif action == "photo":
        error = challenge_services.add_photo(item, request.POST.get("kind", ""), request.FILES.get("photo")) \
            if request.FILES.get("photo") else "photo_type"
        if error:
            messages.error(request, PHOTO_ERRORS[error])
    else:
        raise Http404
    return redirect("challenge")


@login_required
@require_POST
def challenge_photo_delete(request, pk):
    GlowPhoto.objects.filter(pk=pk, challenge__user=request.user).delete()
    return redirect("challenge")


@login_required
def challenge_photo(request, pk):
    return photo_response(request.user, pk)


def photo_response(user, pk):
    """The owner's own photo only; nobody else, not staff. Shared with the API."""
    photo = GlowPhoto.objects.filter(pk=pk, challenge__user=user).first()
    if photo is None:
        raise Http404
    try:
        handle = photo.image.open("rb")
    except (FileNotFoundError, OSError):
        raise Http404
    response = FileResponse(handle, content_type="image/jpeg")
    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"
    return response
