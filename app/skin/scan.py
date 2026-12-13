"""
SC-2: label scan. The page reads the label photo in the browser (static/skin/scan.js, Tesseract.js, English first): the photo
never leaves the device. Only the text, which the user can edit, is posted here. With fewer than MIN_KNOWN ingredients we
know there is no answer, just a calm note that a steadier photo reads better (no weak answer from a bad read); otherwise the
same check as a pasted list, with SC-1's answer card.
"""

from django.shortcuts import render
from django.utils.translation import gettext, gettext_noop, ngettext

from . import scan_assets
from .checker_views import CHECKS_PER_HOUR, for_baby_choice, my_avoid_keys, text_result, user_facts, visitor_key
from .ingredients import service as checker
from .ingredients.parse import MAX_INCI_CHARS
from .throttles import rate_allowed

MIN_KNOWN = 5
TEMPLATE = "skin_profile/checker_scan.html"
NO_PHOTOS = gettext_noop("Photos are never sent to us. Only the text read from the label is checked.")
EMPTY = gettext_noop("Take a photo of the ingredient list, or type the list in the box.")


def known_count(text):
    """How many different ingredients in the text the checker knows."""
    profile = checker.profile_for_text(text[:MAX_INCI_CHARS])
    return len({item["key"] for item in profile["items"] if item.get("key")})


def label_scan(request):
    user = user_facts(request.user)
    context = {"assets": scan_assets.asset_urls(), "max_chars": MAX_INCI_CHARS, "inci": "", "known": None, "min_known": MIN_KNOWN,
               "signed_in": request.user.is_authenticated, "has_profile": user is not None, "for_baby": None}
    status = 200
    if request.method == "POST":
        inci = request.POST.get("inci", "")[:MAX_INCI_CHARS]
        context.update(inci=inci, for_baby=for_baby_choice(request.POST.get("for_baby", "")))
        if not rate_allowed(visitor_key(request, "ic-check"), CHECKS_PER_HOUR, 3600):
            context["error"] = gettext("You have checked a lot of products this hour. Please try again later.")
            status = 429
        elif request.content_type.startswith("multipart/"):
            # Security: the page never sends a photo (its form is not multipart); a request that does is refused, its files unread.
            context["error"] = gettext(NO_PHOTOS)
            status = 400
        elif not inci.strip():
            context["error"] = gettext(EMPTY)
        else:
            context["known"] = known = known_count(inci)
            if known < MIN_KNOWN:
                context["retake"] = ngettext(
                    "We recognised only %(count)s ingredient we know, too few for an answer. A steadier photo in good light "
                    "usually reads better, or the text below can be corrected by hand.",
                    "We recognised only %(count)s ingredients we know, too few for an answer. A steadier photo in good light "
                    "usually reads better, or the text below can be corrected by hand.", known) % {"count": known}
            else:
                context["result"] = text_result(inci, user, context["for_baby"], my_avoid_keys(request.user), request.user)
                context["answer"] = context["result"]["answer"]
                context["for_baby"] = context["result"]["for_baby"]          # SC-3: the switch shows how it was checked
    response = render(request, TEMPLATE, context, status=status)
    response["Cache-Control"] = "no-store"
    return response
