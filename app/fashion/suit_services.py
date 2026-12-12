"""
FA-10 Suit Studio services, shared by the web views and /api/v1/fashion/suit/.
Rules are in suit.py (pure), the picture in suit_svg.py (pure), content in db_access.
"""

import math

from django.utils import translation
from django.utils.translation import gettext

from . import db_access, labels, logic, prices, suit, suit_svg
from .forms import SuitDesignForm
from .models import FashionProfile, SuitDesign
from .services import _bangla, _pick, _taka

PROFILE_TO_TAILOR = {"chest": "chest", "waist": "waist", "hip": "seat", "shoulder": "shoulder"}   # FA-2 key -> tailor key
SHOE_HEX = {"black": "#1B1A19", "dark_brown": "#3B2516", "burgundy": "#4E1A22", "tan": "#A8693A"}
DESIGN_FIELDS = suit.GROUPS + ("colour", "fabric", "occasion")
FRONT_LAYERS = suit_svg.front_layers()
BACK_LAYERS = suit_svg.back_layers()


def content():
    return db_access.get_suit_content()


def _profile(user):
    """The user's style profile, read once per request (review M4)."""
    if not hasattr(user, "_fashion_profile"):
        user._fashion_profile = FashionProfile.objects.filter(user=user).first()
    return user._fashion_profile


def _first_shoe(row):
    """The swatch's first shoe colour as a hex, black when the content row has none (review M3)."""
    return SHOE_HEX.get((row.get("shoes") or ["black"])[0], SHOE_HEX["black"])


def _facts(profile, measurements=None):
    """What the rules use from the style profile: men's body shape, skin depth and undertone, budget, height."""
    if profile is None:
        return {"shape": None, "depth": None, "undertone": None, "budget": "mid", "height": (measurements or {}).get("height")}
    shape = profile.body_shape if profile.body_shape in logic.MEN_SHAPES else None
    return {"shape": shape, "depth": profile.skin_depth, "undertone": profile.undertone, "budget": profile.budget,
            "height": (measurements or {}).get("height")}


def _prefill(profile):
    """Tailor measurements (cm) from the FA-2 measurements (inches), when the user measured."""
    measured = (profile.measurements if profile else None) or {}
    return {tailor: suit.to_cm(measured[key], "in") for key, tailor in PROFILE_TO_TAILOR.items() if measured.get(key)}


def recommendation(user, occasion=None, measurements=None):
    """The suggested design: profile shape, skin and budget, the occasion and the saved height (review M1)."""
    profile = _profile(user)
    data = content()
    facts = _facts(profile, measurements)
    design, notes = suit.recommend(data["rules"], facts["shape"], facts["height"], occasion, facts["depth"], facts["undertone"],
                                   facts["budget"], data["fabrics"])
    return design, notes


def initial(user, occasion=None):
    """The saved design, or a suggestion from the style profile (and the occasion asked for)."""
    saved = SuitDesign.objects.filter(user=user).first()
    if saved is not None and occasion is None:
        values, measurements, unit = saved.choices(), saved.measurements, saved.measure_unit
    else:
        measurements, unit = (saved.measurements, saved.measure_unit) if saved else (_prefill(_profile(user)), "in")
        values, _notes = recommendation(user, occasion, measurements)
    for key, value in measurements.items():
        values[f"m_{key}"] = value if key == "weight" else (round(value / suit.CM_PER_INCH, 1) if unit == "in" else value)
    values["measure_unit"] = unit
    return values


def build_form(user, data=None, occasion=None):
    kwargs = {"content": content(), "bangla": _bangla()}
    if data is not None:
        saved = SuitDesign.objects.filter(user=user).only("measure_unit").first()
        kwargs["saved_unit"] = saved.measure_unit if saved else None   # review L1
        return SuitDesignForm(data=data, **kwargs)
    return SuitDesignForm(initial=initial(user, occasion), **kwargs)


def _current(form):
    """The choices the picture should show: what was posted, else the initial values."""
    source = form.data if form.is_bound else form.initial
    return {field: source.get(field) or form.initial.get(field, "") for field in DESIGN_FIELDS}


def _height_cm(form):
    """Height in cm from the posted or initial values (None when missing or not a number)."""
    source = form.data if form.is_bound else form.initial
    try:
        value = float(source.get("m_height") or 0)
    except (TypeError, ValueError, OverflowError):
        return None
    if not value or not math.isfinite(value):   # review L2
        return None
    return suit.to_cm(value, source.get("measure_unit") or "in")


def _note_text(kind, key, row, bangla, colours=None):
    if kind == "colour" and colours:
        names = {colour["key"]: _pick(colour, "label", bangla) for colour in colours}
        best = ", ".join(names[colour].lower() for colour in row["colours"] if colour in names)
        text = gettext("Colours that suit your skin tone: %(best)s. Less flattering: %(avoid)s") % {"best": best, "avoid": _pick(row, "note", bangla)}
        return {"kind": kind, "key": key, "text": text}
    return {"kind": kind, "key": key, "text": _pick(row, "note", bangla)}


def page_context(user, form):
    data, bangla = content(), _bangla()
    profile = _profile(user)
    facts = _facts(profile, {"height": _height_cm(form)})
    design = _current(form)
    colours = {row["key"]: row for row in data["colours"]}
    colour = colours.get(design["colour"]) or (data["colours"][0] if data["colours"] else {"hex": suit_svg.FALLBACK_HEX})
    shoe = _first_shoe(colour)
    _design, notes = suit.recommend(data["rules"], facts["shape"], facts["height"], design.get("occasion") or None, facts["depth"],
                                    facts["undertone"], facts["budget"], data["fabrics"])
    guidance = [_note_text(kind, key, data["rules"][kind][key], bangla, data["colours"]) for kind, key in notes]
    warnings = describe_warnings(design, data, facts, bangla)
    swatches = [dict(row, label=_pick(row, "label", bangla), shade=suit_svg.shade(row["hex"]),
                     shoe=_first_shoe(row),
                     fit=suit.colour_fit(row["key"], data["rules"], facts["depth"], facts["undertone"])) for row in data["colours"]]
    fabrics = [dict(row, label=_pick(row, "label", bangla), pros=_pick(row, "pros", bangla), cons=_pick(row, "cons", bangla),
                    tier_label=labels.BUDGET[row["tier"]], price_text=_price_per_metre(row["price"])) for row in data["fabrics"]]
    option_info = {group: {row["key"]: {"description": _pick(row, "description", bangla), "best_for": _pick(row, "best_for", bangla)}
                           for row in rows} for group, rows in data["options"].items()}
    garments = {row["key"]: row["garment"] for row in data["measurements"]}
    return {
        "form": form,
        "groups": [{"name": group, "field": form[group],
                    "choices": [dict(option_info.get(group, {}).get(widget.data["value"], {}), widget=widget) for widget in form[group]]}
                   for group in suit.GROUPS],
        "swatches": [dict(row, checked=row["key"] == design["colour"]) for row in swatches],
        "fabrics": [dict(fabric_info, widget=widget) for widget in form["fabric"]
                    for fabric_info in fabrics if fabric_info["key"] == widget.data["value"]],
        "sheet_text": None,
        "measure_fields": [{"field": form[f"m_{key}"], "garment": garment} for key, garment in garments.items()],
        "front_svg": suit_svg.render(FRONT_LAYERS, design, colour["hex"], shoe),
        "back_svg": suit_svg.render(BACK_LAYERS, design, colour["hex"], shoe),
        "guidance": guidance,
        "warnings": warnings,
        "women": bool(profile and profile.gender == "women"),
        "has_profile": profile is not None,
        "occasions": [(key, _pick(row, "label", bangla)) for key, row in data["rules"]["occasion"].items()],
        "suit_prices": suit_prices(facts["budget"]),
    }


def suit_prices(tier):
    """FA-13: what a suit costs in Dhaka for the tier: the checked rows, or "price not checked yet" with the search links."""
    checked = db_access.get_item_prices()
    links = logic.shop_links(prices.SUIT_SEARCH, "men", tier, db_access.get_shops())
    return {
        "tier": tier,
        "intro": gettext(prices.TEXTS["suit_intro"]) % {"tier": str(labels.BUDGET[tier]).lower()},
        "items": [{"key": key, "label": gettext(label), "shop_price": prices.shop_price(checked, item, "men", tier, links)}
                  for key, item, label in prices.SUIT_ITEMS],
    }


def _price_per_metre(price):
    return gettext("৳%(low)s to ৳%(high)s a metre") % {"low": _taka(price[0]), "high": _taka(price[1])}


def describe_warnings(design, data, facts, bangla):
    found = suit.warnings(design, data["rules"], facts["shape"], facts["height"], design.get("occasion") or None, facts["depth"],
                          facts["undertone"])
    out = []
    for kind, key, group in found:
        if kind == "occasion":
            text = gettext("A shawl collar is for a groom's reception or an evening event only.")
        else:
            text = _pick(data["rules"][kind][key], "note", bangla)
        out.append({"kind": kind, "group": group, "text": text})
    return out


def save(user, cleaned):
    values = {field: cleaned.get(field) or "" for field in DESIGN_FIELDS}
    values.update(measure_unit=cleaned["measure_unit"], measurements=cleaned["measurements"])
    design, _created = SuitDesign.objects.update_or_create(user=user, defaults=values)
    return design


def _both(lazy_or_row, field=None):
    """English and Bangla side by side for the tailor sheet."""
    if field:
        row = lazy_or_row
        return {"en": row[field], "bn": row.get(f"{field}_bn") or row[field]}
    with translation.override("en"):
        en = str(lazy_or_row)
    with translation.override("bn"):
        bn = str(lazy_or_row)
    return {"en": en, "bn": bn}


SHEET_TEXT = {
    "title": labels.SHEET_TITLE, "choices": labels.SHEET_CHOICES, "cloth": labels.SHEET_CLOTH, "measurements": labels.SHEET_MEASUREMENTS,
    "remeasure": labels.SHEET_REMEASURE, "shoes": labels.SHEET_SHOES, "buy": labels.SHEET_BUY, "blank": labels.SHEET_BLANK,
}


def sheet_text():
    return {key: _both(text) for key, text in SHEET_TEXT.items()}


def tailor_sheet(design):
    """Everything the tailor needs, in English and Bangla (RS-4c §8): choices, cloth and metres, measurements in cm and inches."""
    data = content()
    options = {group: {row["key"]: row for row in rows} for group, rows in data["options"].items()}
    choices = []
    for group in suit.GROUPS:
        row = options.get(group, {}).get(getattr(design, group))
        if row is None or (group == "buttons" and design.breasting == "double_6x2"):
            continue
        choices.append({"group": group, "label": _both(labels.SUIT_GROUP[group]), "choice": _both(row, "label"),
                        "detail": _both(row, "description")})
    colour = next((row for row in data["colours"] if row["key"] == design.colour), None)
    fabric = next((row for row in data["fabrics"] if row["key"] == design.fabric), None)
    measurements = design.measurements or {}
    metres, yards = suit.fabric_metres(design.pieces, measurements.get("chest"), measurements.get("height"))
    rows = []
    for row in data["measurements"]:
        if row["garment"] == "waistcoat" and design.pieces != "three":
            continue
        value = measurements.get(row["key"])
        rows.append({"key": row["key"], "garment": row["garment"], "label": _both(row, "label"), "cm": value if row["key"] != "weight" else None,
                     "inches": round(value / suit.CM_PER_INCH, 1) if value and row["key"] != "weight" else None,
                     "kg": value if row["key"] == "weight" else None})
    occasion = data["rules"]["occasion"].get(design.occasion)
    return {
        "choices": choices,
        "colour": {"key": colour["key"], "label": _both(colour, "label"), "hex": colour["hex"],
                   "shoes": [_both(labels.SHOE_COLOUR[key]) for key in colour["shoes"] if key in labels.SHOE_COLOUR],
                   "shoe_styles": [_both(labels.SHOE_STYLE[key]) for key in colour["shoe_styles"] if key in labels.SHOE_STYLE]} if colour else None,
        "fabric": {"key": fabric["key"], "label": _both(fabric, "label"), "weight": fabric["weight"], "price_per_metre": fabric["price"],
                   "cost": suit.cloth_cost(metres, fabric["price"]), "currency": "BDT"} if fabric else None,
        "metres": metres,
        "yards": yards,
        "occasion": _both(occasion, "label") if occasion else None,
        "measurements": rows,
        "updated_at": design.updated_at.isoformat(),
        "text": sheet_text(),
    }


def design_payload(design):
    return {"design": {field: getattr(design, field) for field in DESIGN_FIELDS} | {"measure_unit": design.measure_unit,
                                                                                    "measurements": design.measurements},
            "tailor_sheet": tailor_sheet(design)}


def studio_payload(user, occasion=None):
    """GET /api/v1/fashion/suit/: the options in the active language, the suggestion and the saved design."""
    data, bangla = content(), _bangla()
    saved = SuitDesign.objects.filter(user=user).first()
    measurements = saved.measurements if saved else None
    suggestion, notes = recommendation(user, occasion, measurements)
    facts = _facts(_profile(user), measurements)
    return {
        "options": {group: [{"key": row["key"], "label": _pick(row, "label", bangla), "description": _pick(row, "description", bangla),
                             "best_for": _pick(row, "best_for", bangla)} for row in data["options"].get(group, [])] for group in suit.GROUPS},
        "colours": [{"key": row["key"], "label": _pick(row, "label", bangla), "hex": row["hex"],
                     "fit": suit.colour_fit(row["key"], data["rules"], facts["depth"], facts["undertone"])} for row in data["colours"]],
        "fabrics": [{"key": row["key"], "tier": row["tier"], "label": _pick(row, "label", bangla), "weight": row["weight"],
                     "price_per_metre": row["price"], "pros": _pick(row, "pros", bangla), "cons": _pick(row, "cons", bangla)}
                    for row in data["fabrics"]],
        "occasions": [{"key": key, "label": _pick(row, "label", bangla)} for key, row in data["rules"]["occasion"].items()],
        "measurements": [{"key": row["key"], "garment": row["garment"], "label": _pick(row, "label", bangla),
                          "how_to": _pick(row, "how_to", bangla)} for row in data["measurements"]],
        "suggestion": suggestion,
        "guidance": [_note_text(kind, key, data["rules"][kind][key], bangla, data["colours"]) for kind, key in notes],
        "saved": design_payload(saved) if saved else None,
        "suit_prices": suit_prices(facts["budget"]),
    }
