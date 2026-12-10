"""GR-1 share cards and referral links."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import FileResponse, Http404, HttpResponse, QueryDict
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.translation import gettext, gettext_lazy as _
from django.views.decorators.http import require_POST

from rest_framework.request import Request

from skin.throttles import AnonymousSaveThrottle, click_counted, rate_allowed

from . import cards, challenge_services, services
from .models import GlowPhoto, ReferralCode

CARDS_PER_HOUR = 60


def card_request(query):
    """(kind, size, language, fields) from the query string, or None when invalid."""
    kind, size = query.get("kind", ""), query.get("size", "wide")
    lang = query.get("lang", translation.get_language())
    if kind not in services.FIELDS or size not in cards.SIZES or lang not in ("en", "bn"):
        return None
    if lang == "bn" and not cards.bangla_supported():
        lang = "en"                          # no shaping engine: an English card, never broken Bangla
    return kind, size, lang, [f for f in query.getlist("f") if f in services.FIELDS[kind]]


def card_response(query, user, ident):
    """
    The PNG response, shared by the web page and the API (query: the GET QueryDict; ident: the client's IP).
    Only a new render counts toward the limits: 60 an hour per user and per client (GR-1 review H1, M5).
    """
    parsed = card_request(query)
    if parsed is None:
        raise Http404

    def allow_render():
        return rate_allowed(f"gr1-card:{user.pk}", CARDS_PER_HOUR, 3600) and rate_allowed(f"gr1-card-ip:{ident}", CARDS_PER_HOUR, 3600)

    kind, size, lang, fields = parsed
    try:
        with translation.override(lang):
            png = services.card_png(user, kind, size, fields, allow_render)
    except services.RateLimited:
        response = HttpResponse(gettext("Too many new cards in an hour. Try again later."), status=429, content_type="text/plain; charset=utf-8")
        response["Retry-After"] = "3600"
        return response
    if png is None:
        raise Http404
    response = HttpResponse(png, content_type="image/png")
    response["Cache-Control"] = "private, no-store"
    response["Content-Language"] = lang
    if query.get("download"):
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


def client_ident(request):
    return AnonymousSaveThrottle().get_ident(Request(request))


@login_required
def share_card(request):
    return card_response(request.GET, request.user, client_ident(request))


def referral(request, code):
    """
    /r/<code>/: count the visit (once per visitor in 10 minutes, no visitor data kept), remember the code, go home.
    Review M3/M4: one UPDATE checks the code; the session is written only when it has no code yet, so a loop of
    cookieless visits cannot fill the session table beyond the per-client limit.
    """
    if click_counted(request, f"ref-{code}"):
        known = ReferralCode.objects.filter(code=code).update(visits=F("visits") + 1)
    else:
        known = ReferralCode.objects.filter(code=code).exists()
    if known and "ref" not in request.session and rate_allowed(f"gr1-ref:{client_ident(request)}", 30, 3600):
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
    "photo_rate": _("Too many photos in an hour. Try again later."),
}
CHECKIN_ERRORS = {"change": _("Choose how your skin has changed."), "not_due": _("This check-in is not open now.")}


@login_required
def challenge_page(request):
    item = challenge_services.get(request.user)
    red_flag, pregnant = challenge_services.skin_flags(request.user) if item is None else (False, False)
    context = {"challenge": challenge_services.state(item) if item else None, "max_photos": challenge_services.MAX_PHOTOS,
               "start_refused": red_flag, "start_pregnant": pregnant}
    response = render(request, "growth/challenge.html", context)
    response["Cache-Control"] = "no-store"
    return response


@login_required
@require_POST
def challenge_action(request, action):
    if action == "photo" and challenge_services.too_large(request):
        messages.error(request, PHOTO_ERRORS["photo_size"])
        return redirect("challenge")
    item = challenge_services.get(request.user)
    if action == "start":
        if item is not None and request.POST.get("confirm") != "yes":
            # Healthcare review 6: a restart deletes the ticks, check-ins and photos, so it is confirmed first.
            messages.error(request, gettext("Tick the box to confirm: starting again deletes this challenge's ticks, check-ins and photos."))
            return redirect("challenge")
        try:
            challenge_services.start(request.user)
        except challenge_services.StartRefused:
            messages.error(request, gettext("Please see a doctor before starting a new routine challenge."))
            return redirect("challenge")
        messages.success(request, gettext("Your 28-Day Glow Challenge has started. Follow your routine and tick today."))
    elif item is None:
        raise Http404
    elif action == "done":
        if not challenge_services.mark_done(item):
            messages.info(request, gettext("This challenge is over. Start a new one any time."))
    elif action == "checkin":
        checkpoint = request.POST.get("checkpoint", "")
        error = challenge_services.check_in(item, int(checkpoint) if checkpoint.isascii() and checkpoint.isdigit() else 0,
                                            request.POST.get("change", ""))
        if error:
            messages.error(request, CHECKIN_ERRORS[error])
    elif action == "photo-consent":
        if request.POST.get("agree") in ("yes", "no"):       # review L10: only an explicit answer changes it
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
