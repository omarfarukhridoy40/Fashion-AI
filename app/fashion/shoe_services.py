"""FA-11 shoes guide services, shared by the web view and /api/v1/fashion/shoes/. Rules are in shoes.py (pure)."""

from django.utils.translation import gettext

from . import db_access, labels, logic, shoes
from .services import _bangla, _pick, _taka, current_season

GENDERS = ("men", "women")


ALLOWED = {"gender": GENDERS, "budget": logic.BUDGETS, "season": logic.SEASONS, "kind": shoes.KINDS}


def invalid(params):
    """Parameters given with a value outside their allowed set (FA-11 review M5: the API says so; the web page falls back)."""
    return sorted(name for name, allowed in ALLOWED.items() if params.get(name) and params.get(name) not in allowed)


def options(profile, params):
    """The choices this page shows: from the query string when valid, else from the style profile, else defaults."""
    def pick(name, allowed, fallback):
        value = params.get(name)
        return value if value in allowed else fallback

    gender = pick("gender", GENDERS, profile.gender if profile else "men")
    budget = pick("budget", logic.BUDGETS, profile.budget if profile else "mid")
    season = pick("season", logic.SEASONS, current_season())
    kind = pick("kind", shoes.KINDS, "")
    return {"gender": gender, "budget": budget, "season": season, "kind": kind}


def guide(profile, chosen):
    """The shoes guide in the active language. Search links only, never a product (RS-4d §5)."""
    data, bangla = db_access.get_shoe_content(), _bangla()
    gender, budget, season, kind = chosen["gender"], chosen["budget"], chosen["season"], chosen["kind"]
    undertone = profile.undertone if profile else None
    modesty = profile.modesty if profile else "regular"
    types = {row["key"]: row for row in data["types"]}
    shops = db_access.get_shops()

    def shoe(key, rain_warning=False):
        row = types[key]
        low, high = row[budget]
        return {
            "key": key,
            "label": _pick(row, "label", bangla),
            "note": _pick(row, "note", bangla),
            "formality": row["formality"],
            "price": {"tier": budget, "low": low, "high": high, "currency": "BDT"},
            "price_text": gettext("৳%(low)s to ৳%(high)s") % {"low": _taka(low), "high": _taka(high)},
            "cost_per_wear": shoes.cost_per_wear(row, budget),
            "rain_warning": rain_warning,
            "links": logic.shop_links({"category": "footwear", "search": row["search"]}, gender, budget, shops),
        }

    def colour(key):
        return {"key": key, "label": str(labels.SHOE_COLOUR.get(key, key))}

    pairings = {row["key"]: row for row in data["pairings"]}
    rows = shoes.guide(data["types"], data["pairings"], gender, budget, season, kind or None, modesty,
                       shoes.UNDERTONE_SHOE_COLOURS.get(undertone, ()))
    first_keys, first_row = shoes.first_buys(data["first_buys"], data["types"], gender, budget)
    return {
        **chosen,
        "kind_label": str(labels.SHOE_KIND[kind]) if kind else "",
        "season_label": str(labels.SEASON[season]),
        "budget_label": str(labels.BUDGET[budget]),
        "outfits": [{
            "key": row["key"],
            "label": _pick(pairings[row["key"]], "label", bangla),
            "kind": row["kind"],
            "kind_label": str(labels.SHOE_KIND[row["kind"]]),
            "note": _pick(pairings[row["key"]], "note", bangla),
            "shoes": [shoe(entry["key"], entry["rain_warning"]) for entry in row["shoes"]],
            "colours": [colour(key) for key in row["colours"]],
            "avoid": ([_pick(types[key], "label", bangla) for key in row["avoid_shoes"]]
                      + [str(labels.SHOE_COLOUR.get(key, key)) for key in row["avoid_colours"]]),
        } for row in rows],
        "first_buys": {"shoes": [shoe(key) for key in first_keys], "why": _pick(first_row, "why", bangla) if first_row else ""},
        "rules": [_pick(rule, "text", bangla) for rule in shoes.rules_for(data["rules"], gender)],
    }
