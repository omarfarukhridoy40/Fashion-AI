"""
FA-2: profile save and result, shared by the web views and the API (one
function each, so both always agree).
"""

import logging

from django.db import transaction
from django.utils import timezone, translation
from django.utils.translation import gettext

from skin.models import UserSkinProfile

from . import db_access, labels, logic, prices, svg
from .models import FashionProfile, SuitDesign

MEASURE_LAYOUT = (("bust", "women"), ("chest", "men"), ("waist", ""), ("high_hip", "women"), ("hip", ""), ("shoulder", "men"))
logger = logging.getLogger(__name__)
PROFILE_FIELDS = ("gender", "persona", "budget", "modesty", "city", "measure_unit", "skin_depth", "cloth_test", "metal_test")


def _bangla():
    return (translation.get_language() or "").startswith("bn")


def _pick(row, field, bangla):
    return (row.get(f"{field}_bn") if bangla else None) or row[field]


def camera_depth(user):
    """The skin-depth band of the user's latest consented Skin result with a camera reading (RS-4b: a prefill only)."""
    for profile in UserSkinProfile.objects.filter(linked_user=user).only("raw_input", "consent_version", "consent_given_at")[:10]:
        values = (profile.raw_input or {}).get("camera_skin_depth") or []
        if profile.has_consent and values and values[0] in logic.DEPTHS:
            return values[0]
    return None


def form_initial(profile, user):
    if profile is None:
        depth = camera_depth(user)
        return {"shape_method": "measure", "measure_unit": "in", "occasions": ["everyday"], "skin_depth": depth}
    initial = {field: getattr(profile, field) for field in PROFILE_FIELDS}
    initial["occasions"] = profile.occasions
    initial["shape_method"] = "measure" if profile.shape_source == "measured" else "pick"
    if profile.shape_source == "picked":
        initial["picked_shape"] = profile.body_shape
    for field, value in profile.measurements.items():
        initial[field] = logic.from_inches(value, profile.measure_unit)
    return initial


def form_context(form, prefilled):
    return {
        "form": form,
        "camera_prefilled": prefilled,
        "persona_genders": logic.PERSONAS,
        "picker": [{"key": key, "gender": gender, "label": labels.SHAPE[key], "points": svg.outline(key)}
                   for gender in logic.GENDERS for key in logic.PICKER[gender]],
        "depths": [{"key": key, "label": labels.DEPTH[key], "hex": labels.DEPTH_SWATCH[key]} for key in logic.DEPTHS],
        # Each measurement once, tagged with the clothing set it belongs to ("" = both).
        "measure_fields": [{"field": form[name], "gender": gender} for name, gender in MEASURE_LAYOUT],
    }


def save_profile(user, data):
    """A valid FashionProfileForm's cleaned_data -> the user's saved profile."""
    defaults = {field: data[field] for field in PROFILE_FIELDS}
    defaults.update(
        occasions=list(data.get("occasions") or []),
        measurements=data["measurements"],
        body_shape=data["body_shape"],
        shape_source=data["shape_source"],
        # Server-side (review M1): the depth counts as from the Skin result only when it matches the camera reading.
        depth_source="skin_result" if camera_depth(user) == data["skin_depth"] else "picked",
        undertone=logic.undertone(data["cloth_test"], data["metal_test"]),
    )
    # Keep the time of the first agreement (security review L2); a new profile gets now.
    profile, _ = FashionProfile.objects.update_or_create(user=user, defaults=defaults, create_defaults=dict(defaults, consent_at=timezone.now()))
    return profile


def delete_fashion_data(user):
    """
    Delete-my-data for fashion (security review H1): the style profile (measurements, skin depth, undertone,
    owned counts) and the saved suit design. The account stays. Returns how many rows went.
    """
    deleted, _ = FashionProfile.objects.filter(user=user).delete()
    suits, _ = SuitDesign.objects.filter(user=user).delete()
    return deleted + suits


def _shape_note(profile):
    if profile.body_shape == "w_unclassified":
        return labels.SHAPE_NOTE["unclassified"]
    return labels.SHAPE_NOTE[profile.shape_source]


def profile_result(profile):
    """The shape (with advice) and the colour palette for a saved profile, in the active language."""
    bangla = _bangla()
    palette = db_access.get_palettes().get(f"{profile.skin_depth}:{profile.undertone}")
    if palette is None:
        logger.warning("fashion: no palette for %s:%s", profile.skin_depth, profile.undertone)
        palette = {"tip": "", "best": [], "neutral": [], "care": []}
    advice = db_access.get_shape_advice().get(profile.body_shape, [])

    def colours(role):
        return [{"name": _pick(colour, "name", bangla), "hex": colour["hex"]} for colour in palette[role]]

    return {
        "body_shape": {
            "key": profile.body_shape,
            "label": str(labels.SHAPE[profile.body_shape]),
            "source": profile.shape_source,
            "note": str(_shape_note(profile)),
            "outline": svg.outline(profile.body_shape),
            "advice": [{"garment": row["garment"], "garment_label": str(labels.GARMENT.get(row["garment"], row["garment"])),
                        "text": _pick(row, "advice", bangla)} for row in advice],
        },
        "palette": {
            "depth": profile.skin_depth,
            "depth_label": str(labels.DEPTH[profile.skin_depth]),
            "undertone": profile.undertone,
            "undertone_label": str(labels.UNDERTONE[profile.undertone]),
            "best": colours("best"),
            "neutrals": colours("neutral"),
            "use_with_care": colours("care"),
            "tip": _pick(palette, "tip", bangla) if palette["tip"] else "",
        },
    }


def profile_data(profile):
    data = {field: getattr(profile, field) for field in PROFILE_FIELDS}
    data.update(occasions=profile.occasions, measurements=profile.measurements, body_shape=profile.body_shape,
                shape_source=profile.shape_source, depth_source=profile.depth_source, undertone=profile.undertone,
                updated_at=profile.updated_at.isoformat())
    return data


def profile_payload(profile):
    return {"profile": profile_data(profile), "result": profile_result(profile)}


# --- FA-9: Needs Planner ---------------------------------------------------

def current_season():
    return logic.season_for_month(timezone.localdate().month)


_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def _taka(value):
    """A taka amount with thousands commas; S8-10 (owner decision 12): Bangla digits when the language is Bangla."""
    text = f"{value:,}"
    return text.translate(_BANGLA_DIGITS) if _bangla() else text


def planner(profile, season):
    """The season's capsule (with what the user owns) and the next 3 items to buy, in the active language."""
    bangla = _bangla()
    capsule, next_items = logic.plan(db_access.get_capsule_items(), profile.owned_items, profile.persona, profile.gender,
                                     profile.modesty, profile.budget, season)
    shops = db_access.get_shops()
    checked = db_access.get_item_prices()

    def describe(entry, suggestion):
        low, high = entry[profile.budget]
        links = logic.shop_links(entry, profile.gender, profile.budget, shops)
        data = {
            "key": entry["key"],
            "label": _pick(entry, "label", bangla),
            "category": entry["category"],
            "category_label": str(labels.CATEGORY[entry["category"]]),
            "qty_needed": entry["qty"],
            "owned": entry["owned"],
            "gap": entry["gap"],
            "price": {"tier": profile.budget, "low": low, "high": high, "currency": "BDT"},
            # OD-1: the RS-4d research range is labelled, so it doesn't contradict "price not checked yet" beside it.
            "price_text": gettext("older research estimate: ৳%(low)s to ৳%(high)s") % {"low": _taka(low), "high": _taka(high)},
            "cost_per_wear": entry["cost_per_wear"],
            "cost_per_wear_text": gettext("About ৳%(price)s ÷ %(wears)s wears ≈ ৳%(cpw)s per wear") % {
                "price": _taka((low + high) // 2), "wears": _taka(entry["lifetime_wears"]), "cpw": _taka(entry["cost_per_wear"])},
            # FA-13: the checked shop price for this item, clothing set and tier, or "price not checked yet" with the links.
            "shop_price": prices.shop_price(checked, prices.CAPSULE_ITEMS.get(entry["key"]), profile.gender, profile.budget, links),
        }
        if suggestion:
            data["why"] = gettext("You have %(owned)s of the %(qty)s you need.") % {"owned": entry["owned"], "qty": entry["qty"]}
            data["for_next_season"] = entry["for_next_season"]
            if entry["for_next_season"]:
                data["why"] += " " + gettext("Buy it before next season.")
            if entry.get("upgrade"):
                data["upgrade"] = entry["upgrade"]
                data["upgrade_text"] = gettext("Worth a look: at %(tier)s prices it costs about ৳%(cpw)s per wear, because it lasts longer.") % {
                    "tier": str(labels.BUDGET[entry["upgrade"]["tier"]]), "cpw": _taka(entry["upgrade"]["cost_per_wear"])}
            data["links"] = links
        return data

    return {
        "season": season,
        "season_label": str(labels.SEASON[season]),
        "season_months": str(labels.SEASON_MONTHS[season]),
        "current_season": current_season(),
        "budget": profile.budget,
        "next_items": [describe(entry, True) for entry in next_items],
        "capsule": [describe(entry, False) for entry in capsule],
    }


def save_owned(profile, raw):
    """Merge {item_key: count} into the user's owned items. Returns the errors (empty when saved)."""
    owned, errors = logic.clean_owned(raw, {item["key"] for item in db_access.get_capsule_items()})
    if errors:
        return errors
    with transaction.atomic():   # review L2: two tabs saving at once must not drop each other's counts
        locked = FashionProfile.objects.select_for_update().get(pk=profile.pk)
        merged = {key: count for key, count in locked.owned_items.items() if key not in raw}
        merged.update(owned)
        locked.owned_items = merged
        locked.save(update_fields=["owned_items", "updated_at"])
    profile.owned_items = merged
    return {}
