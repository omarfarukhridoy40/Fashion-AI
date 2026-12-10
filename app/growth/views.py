"""GR-1 share cards and referral links."""

from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import Http404, HttpResponse, QueryDict
from django.shortcuts import redirect, render
from django.utils import translation

from skin.throttles import click_counted, rate_allowed

from . import cards, services
from .models import ReferralCode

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
