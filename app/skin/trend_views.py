"""TR-1: Trend Picks and "Is this viral product right for me?" (web pages; the API reuses trend_user and check)."""

from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone, translation
from django.utils.translation import gettext, gettext_noop

from fashion.models import FashionProfile
from fashion.services import current_season
from metrics.models import record

from .db_access import get_ingredient_db
from .logic import REACTIVE_REACTIONS, pregnancy_unsafe_keys
from .models import TrendItem, UserSkinProfile
from .templatetags.skin_labels import skin_label
from .throttles import rate_allowed
from .trends import MAX_INCI_CHARS, NOT_FOR_YOU, item_fits, parse_inci, verdict
from .views import _regenerate_result, _user_is_sensitivity_restricted

MAX_ITEMS = 50
RECENT_WEEKS = 8            # PROVISIONAL: items older than 8 weeks drop off Trend Picks
CHECKS_PER_HOUR = 60        # review H3: the web check, like the API's trend_check scope
VERDICT_LABELS = {"good_fit": gettext_noop("Good fit"), "use_with_care": gettext_noop("Use with care"), "not_for_you": gettext_noop("Not for you")}


def trend_user(user):
    """The user's own facts for TR-1, from the saved (consented) skin profile; None without one."""
    profile = UserSkinProfile.objects.filter(linked_user=user).first()
    result = _regenerate_result(profile)
    if result is None or result.get("error"):
        return None
    fashion = FashionProfile.objects.filter(user=user).only("persona", "budget").first()
    answers = profile.raw_input if isinstance(profile.raw_input, dict) else {}
    reaction = (answers.get("reaction") or [""])[0] if isinstance(answers.get("reaction"), list) else answers.get("reaction")
    keys = (result.get("recommendation") or {}).get("ingredient_keys") or []
    return {
        "skin_type": result.get("skin_type", ""), "concerns": list(result.get("top_concerns") or []),
        # S8-11 review H1: the result's flag, so an unsure reaction answer counts as reactive here too.
        "pregnant": bool(result.get("pregnancy_filter")), "reactive": bool(result.get("reactive_filter")) or reaction in REACTIVE_REACTIONS,
        "sensitive": _user_is_sensitivity_restricted(result), "red_flag": bool(result.get("red_flag")),
        "phased": result.get("phased_reason"), "routine_keys": list(keys),
        "persona": fashion.persona if fashion else None, "budget": fashion.budget if fashion else None, "season": current_season(),
    }


def _arg(value):
    """A reason argument in the active language: concern keys become labels; the one fixed phrase is translated."""
    if isinstance(value, list):
        return ", ".join(str(skin_label(v)) for v in value)
    return gettext(value) if value == "exfoliating acids" else value


def _text(message, args):
    return gettext(message) % {k: _arg(v) for k, v in args.items()} if args else gettext(message)


def check(parsed, user, ingredient_db=None, unsafe=None):
    """The verdict for parsed ingredients, with every reason translated (pass the tables when checking many)."""
    ingredient_db = get_ingredient_db() if ingredient_db is None else ingredient_db
    found = verdict(parsed, user, ingredient_db, pregnancy_unsafe_keys() if unsafe is None else unsafe)
    record("trend_check")                       # L-2: a count only, never the list or the verdict
    return {"verdict": found["verdict"], "verdict_label": gettext(VERDICT_LABELS[found["verdict"]]),
            "reasons": [{"level": r["level"], "text": _text(r["text"], r["args"])} for r in found["reasons"]],
            "good": [_text(g["text"], g["args"]) for g in found["good"]],
            "unknown": parsed.get("unknown", [])[:30], "keys": parsed.get("keys", [])}


def item_parsed(item):
    """A curated item's ingredients: its keys plus whatever its ingredient list adds."""
    parsed = parse_inci(item.inci_text) if item.inci_text else {"keys": [], "flags": [], "unknown": [], "pregnancy_names": []}
    parsed["keys"] = list(dict.fromkeys(item.as_dict()["keys"] + parsed["keys"]))
    return parsed            # healthcare review 4: the owner's unrecognised names count too


def _reason_line(matched):
    parts = []
    for field, value in matched:
        if field == "concerns":
            parts.append(gettext("your concerns: %(list)s") % {"list": ", ".join(str(skin_label(v)) for v in value)})
        elif field == "skin_type":
            parts.append(gettext("your %(type)s skin") % {"type": skin_label(value)})
        elif field == "season":
            parts.append(gettext("this season"))
        elif field == "persona":
            parts.append(gettext("your style profile"))
        elif field == "budget":
            parts.append(gettext("your budget"))
    return gettext("Picked for %(what)s.") % {"what": ", ".join(parts)} if parts else gettext("Picked for everyone this week.")


def recent_items():
    """Active items from the last RECENT_WEEKS weeks, newest first (review M2: the cap applies to a recent window)."""
    since = timezone.localdate() - timedelta(weeks=RECENT_WEEKS)
    return TrendItem.objects.filter(active=True, week_of__gte=since).select_related("product")[:MAX_ITEMS]


def picks_for(user):
    """[{item, title, why, reason, verdict...}] that fit this user, newest first; 'not for you' items are left out."""
    bangla = translation.get_language() == "bn"
    ingredient_db, unsafe = get_ingredient_db(), pregnancy_unsafe_keys()      # review M1: once, not per item
    picks = []
    for item in recent_items():
        fits, matched = item_fits(item.as_dict(), user)
        if not fits:
            continue
        found = check(item_parsed(item), user, ingredient_db, unsafe)
        if found["verdict"] == NOT_FOR_YOU:
            continue
        picks.append({"item": item, "title": (bangla and item.title_bn) or item.title,
                      "why": (bangla and item.why_trending_bn) or item.why_trending, "reason": _reason_line(matched), **found})
    return picks


@login_required
def trend_picks(request):
    user = trend_user(request.user)
    if user is None:
        return redirect("my_routine")       # it explains how to take the quiz and save a result
    picks = picks_for(user)
    return render(request, "skin_profile/trends.html", {"picks": picks, "items": [p["item"] for p in picks], "max_chars": MAX_INCI_CHARS})


@login_required
def trend_check(request):
    user = trend_user(request.user)
    if user is None:
        return redirect("my_routine")
    context = {"items": recent_items(), "max_chars": MAX_INCI_CHARS}
    source = request.POST if request.method == "POST" else request.GET
    if request.method == "POST" and not rate_allowed(f"tr1-check:{request.user.pk}", CHECKS_PER_HOUR, 3600):
        context["error"] = gettext("You have checked a lot of products this hour. Please try again later.")
        return render(request, "skin_profile/trend_check.html", context, status=429)
    item_id, inci = source.get("item", ""), (source.get("inci", "") if request.method == "POST" else "")[:MAX_INCI_CHARS]
    if item_id.isdigit():
        item = get_object_or_404(TrendItem, pk=int(item_id), active=True)
        context.update(checked=item.title, result=check(item_parsed(item), user), item=item)
    elif inci.strip():
        context.update(checked=gettext("The ingredient list you pasted"), result=check(parse_inci(inci), user), inci=inci)
    elif request.method == "POST":
        context["error"] = gettext("Pick a trend item or paste an ingredient list.")
    response = render(request, "skin_profile/trend_check.html", context)
    response["Cache-Control"] = "no-store"
    return response
