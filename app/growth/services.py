"""
GR-1: what each share card may show. Only fields listed here can ever reach a card, and only those the user
ticks. Never pregnancy, red flags, doctor data, measurements, free text or budget.
"""

from django.conf import settings
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext, gettext_lazy as _

from fashion.models import FashionProfile, SuitDesign
from fashion.services import current_season, planner
from fashion.suit_services import tailor_sheet
from skin.goals import get_goal_choices
from skin.models import UserSkinProfile
from skin.templatetags.skin_labels import skin_label
from skin.views import _regenerate_result

from . import cards
from .models import ReferralCode

KINDS = {"skin": _("My skin type"), "suit": _("My suit design"), "capsule": _("My season capsule")}
FIELDS = {
    "skin": {"skin_type": _("Skin type"), "concerns": _("Main concerns"), "goals": _("My goals")},
    "suit": {"colour": _("Colour"), "cut": _("Cut"), "lapel": _("Lapel"), "fabric": _("Fabric"), "occasion": _("Occasion")},
    "capsule": {"season": _("Season"), "items": _("Capsule pieces")},
}


def _skin(user):
    profile = UserSkinProfile.objects.filter(linked_user=user).first()
    result = _regenerate_result(profile)
    if result is None or result.get("red_flag"):
        return None                    # a red-flag result gets no card (nothing hints at it)
    labels = {g["key"]: g["label"] for g in get_goal_choices()}
    return {"skin_type": str(skin_label(result.get("skin_type", ""))),
            "concerns": ", ".join(str(skin_label(c)) for c in (result.get("top_concerns") or [])[:3]),
            "goals": ", ".join(str(labels.get(g, g)) for g in (result.get("selected_goals") or [])[:3])}


def _suit(user):
    design = SuitDesign.objects.filter(user=user).first()
    if design is None:
        return None
    sheet, lang = tailor_sheet(design), "bn" if translation.get_language() == "bn" else "en"
    choices = {row["group"]: row["choice"][lang] for row in sheet["choices"]}
    values = {"colour": sheet["colour"]["label"][lang] if sheet["colour"] else "", "cut": choices.get("cut", ""),
              "lapel": choices.get("lapel", ""), "fabric": sheet["fabric"]["label"][lang] if sheet["fabric"] else "",
              "occasion": sheet["occasion"][lang] if sheet["occasion"] else ""}
    values["_swatch"] = sheet["colour"]["hex"] if sheet["colour"] else None
    return values


def _capsule(user):
    profile = FashionProfile.objects.filter(user=user).first()
    if profile is None:
        return None
    plan = planner(profile, current_season())
    return {"season": plan["season_label"], "items": ", ".join(item["label"] for item in plan["capsule"][:6])}


SOURCES = {"skin": _skin, "suit": _suit, "capsule": _capsule}


def available(user):
    """{kind: {field: value}} for the cards this user can make (values in the active language)."""
    out = {}
    for kind, source in SOURCES.items():
        values = source(user)
        if values:
            out[kind] = values
    return out


def referral_url(user):
    return settings.SITE_URL + reverse("referral", args=[ReferralCode.for_user(user).code])


def card_png(user, kind, size_key, fields):
    """The PNG for the ticked fields (unknown or empty fields are ignored). None when the card is not available."""
    values = SOURCES[kind](user)
    if not values:
        return None
    chosen = [f for f in FIELDS[kind] if f in fields and values.get(f)]
    lines = [(str(FIELDS[kind][f]), values[f]) for f in chosen]
    footer = gettext("Made with Fashion AI · %(link)s") % {"link": referral_url(user)}
    return cards.render(kind, size_key, str(KINDS[kind]), lines, footer, swatch=values.get("_swatch") if "colour" in chosen else None)
