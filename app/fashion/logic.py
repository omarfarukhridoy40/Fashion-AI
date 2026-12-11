"""
FA-2: the Fashion rules as pure functions (no models, no I/O), like skin/logic.py.
Content (palettes, shape advice) comes in only through fashion/db_access.py.

Sources: docs/research/RS-4a-body-shape.md (body shape) and
RS-4b-colour-palettes.md (skin depth, undertone). Every threshold marked
PROVISIONAL there is PROVISIONAL here; the men's rules are all convention.
"""

CM_PER_INCH = 2.54

GENDERS = ("women", "men")
DEPTHS = ("light", "wheatish", "medium", "tan", "deep")
UNDERTONES = ("warm", "neutral", "cool")
TONE_ANSWERS = ("warm", "cool", "not_sure")
BUDGETS = ("budget", "mid", "premium")
MODESTY_LEVELS = ("regular", "modest", "hijab")
UNITS = ("in", "cm")
SHAPE_METHODS = ("measure", "pick")
OCCASIONS = ("everyday", "office", "wedding", "eid", "pohela_boishakh", "funeral")
CITIES = ("dhaka", "chattogram", "khulna", "rajshahi", "sylhet", "barishal", "rangpur", "mymensingh", "other")

# RS-4d §3.1: persona -> the clothing set it belongs to ("any" fits both).
PERSONAS = {
    "student": "any", "office_men": "men", "office_women": "women", "creative": "any",
    "modest": "women", "homemaker": "women", "traveller": "any",
}

MEASUREMENTS = {"women": ("bust", "waist", "high_hip", "hip"), "men": ("chest", "waist", "hip", "shoulder")}
REQUIRED_MEASUREMENTS = {"women": ("bust", "waist", "hip"), "men": ("chest", "waist")}
GIRTH_RANGE_IN = (20.0, 70.0)      # RS-4a §2.3 (51-178 cm)
SHOULDER_RANGE_IN = (10.0, 30.0)   # PROVISIONAL
BUST_HIP_UNIT_CHECK_IN = 20.0      # RS-4a §2.3: bigger gaps are usually a unit mix-up

WOMEN_SHAPES = ("w_diamond", "w_oval", "w_hourglass", "w_bottom_hourglass", "w_top_hourglass", "w_spoon",
                "w_triangle", "w_inverted_triangle", "w_rectangle", "w_unclassified")
MEN_SHAPES = ("m_oval", "m_triangle", "m_inverted_triangle", "m_trapezoid", "m_rectangle")
SHAPES = WOMEN_SHAPES + MEN_SHAPES
# RS-4a §4.1: the five silhouettes per clothing set.
PICKER = {
    "women": ("w_hourglass", "w_triangle", "w_inverted_triangle", "w_rectangle", "w_oval"),
    "men": ("m_trapezoid", "m_inverted_triangle", "m_rectangle", "m_triangle", "m_oval"),
}
HIGH_HIP_SPLIT = 1.193  # FFIT: high hip / waist splits bottom hourglass from spoon


def to_inches(value, unit):
    """A girth in the user's unit -> inches, one decimal (RS-4a §2.2)."""
    return round(value / CM_PER_INCH if unit == "cm" else value, 1)


def from_inches(value, unit):
    return round(value * CM_PER_INCH if unit == "cm" else value, 1)


def clean_measurements(gender, values, unit):
    """
    The user's measurements -> (inches, problems).

    `values` maps each field of MEASUREMENTS[gender] to a number or None.
    `inches` holds the usable values only. `problems` maps a field to
    "missing" (required and absent), "range" (outside the sane range) or
    "unit_check" (bust and hip too far apart: inches vs cm?). A high hip that
    fails the RS-4a sanity check is dropped silently (treated as missing).
    """
    inches, problems = {}, {}
    for field in MEASUREMENTS[gender]:
        value = values.get(field)
        if value is None:
            if field in REQUIRED_MEASUREMENTS[gender]:
                problems[field] = "missing"
            continue
        value = to_inches(value, unit)
        low, high = SHOULDER_RANGE_IN if field == "shoulder" else GIRTH_RANGE_IN
        if not low <= value <= high:
            problems[field] = "range"
            continue
        inches[field] = value
    high_hip = inches.get("high_hip")
    if high_hip is not None and ("hip" not in inches or "waist" not in inches
                                 or not inches["waist"] - 2 <= high_hip <= inches["hip"] + 2):
        del inches["high_hip"]
    if gender == "women" and "bust" in inches and "hip" in inches and abs(inches["bust"] - inches["hip"]) > BUST_HIP_UNIT_CHECK_IN:
        problems["hip"] = "unit_check"
    return inches, problems


def _tenths(inches):
    return round(inches * 10)


def women_shape(bust, waist, hip, high_hip=None):
    """
    RS-4a §5.1 rows 10-999, in test order (FFIT with the 2020 plus-size fix).
    With no high hip the spoon rule can't match and the split defaults to
    bottom hourglass (PROVISIONAL, RS-4a §4).
    """
    # Whole tenths of an inch, so 33.8 - 30.2 is exactly 36 and hits the 3.6 threshold (binary floats give 3.5999...).
    bust, waist, hip = _tenths(bust), _tenths(waist), _tenths(hip)
    b_w, h_w, b_h, h_b = bust - waist, hip - waist, bust - hip, hip - bust
    ratio = _tenths(high_hip) / waist if high_hip else None
    if b_w < 0 and h_w < 0:
        return "w_diamond"
    if h_w < 0 and b_w >= 0:
        return "w_oval"
    if b_h <= 10 and h_b < 36 and (b_w >= 90 or h_w >= 100):
        return "w_hourglass"
    if 36 <= h_b < 100 and h_w >= 90 and (ratio is None or ratio < HIGH_HIP_SPLIT):
        return "w_bottom_hourglass"
    if 10 < b_h < 100 and b_w >= 90:
        return "w_top_hourglass"
    if h_b > 20 and h_w >= 70 and ratio is not None and ratio >= HIGH_HIP_SPLIT:
        return "w_spoon"
    if (h_b >= 36 and 0 <= h_w < 90) or (b_w < 0 and h_w >= 0):
        return "w_triangle"
    if b_h >= 36 and b_w < 90 and h_w >= 0:
        return "w_inverted_triangle"
    if abs(b_h) < 36 and 0 <= b_w < 90 and 0 <= h_w < 100:
        return "w_rectangle"
    return "w_unclassified"


def men_shape(chest, waist, hip=None):
    """RS-4a §3.2: the suit drop (chest - waist). Every threshold is convention (PROVISIONAL)."""
    chest, waist = _tenths(chest), _tenths(waist)
    drop = chest - waist
    if waist >= chest:
        return "m_oval"
    if hip is not None and _tenths(hip) - chest >= 20:
        return "m_triangle"
    if drop >= 80:
        return "m_inverted_triangle"
    if drop >= 40:
        return "m_trapezoid"
    return "m_rectangle"


def body_shape(gender, inches):
    """Cleaned measurements (inches) -> shape key, or None when a required one is missing."""
    if any(field not in inches for field in REQUIRED_MEASUREMENTS[gender]):
        return None
    if gender == "women":
        return women_shape(inches["bust"], inches["waist"], inches["hip"], inches.get("high_hip"))
    return men_shape(inches["chest"], inches["waist"], inches.get("hip"))


def undertone(cloth, metal):
    """
    RS-4b §4: two picture questions (white vs off-white cloth, gold vs silver),
    each warm / cool / not_sure. Both agree -> that; one answer plus one
    not_sure -> that one; anything else -> neutral.
    """
    answers = {cloth, metal} - {"not_sure"}
    return answers.pop() if len(answers) == 1 else "neutral"


def persona_fits(persona, gender):
    return PERSONAS.get(persona) in ("any", gender)


# --- FA-9: Needs Planner (RS-4d) -------------------------------------------

SEASONS = ("winter", "summer", "monsoon")
# RS-4d §2.2: Dhaka months (November counts as winter so warm wear comes early; PROVISIONAL).
SEASON_MONTHS = {"winter": (11, 12, 1, 2), "summer": (3, 4, 5), "monsoon": (6, 7, 8, 9, 10)}
NEXT_SEASON = {"winter": "summer", "summer": "monsoon", "monsoon": "winter"}
CATEGORIES = ("top", "bottom", "traditional", "outer", "accessory", "footwear", "rain")
MAX_OWNED = 20
NEXT_SEASON_FIT = 0.6        # RS-4d §6.3 (PROVISIONAL weights)
UPGRADE_CPW_RATIO = 0.8      # mention the next tier only when its cost per wear is at least 20% lower (PROVISIONAL)
PERSONA_FIT = 1.2            # an item listed for the user's own persona beats a generic one (RS-4d §6.2 rule 3; PROVISIONAL)
TIER_ABOVE = {"budget": "mid", "mid": "premium"}


def season_for_month(month):
    return next(season for season, months in SEASON_MONTHS.items() if month in months)


def item_fits(item, persona, gender, modesty):
    """RS-4d §3.1 and §4.1: persona, clothing set and (for modest or hijab dress) modest-friendly items only."""
    if item["gender"] not in ("any", gender):
        return False
    if "all" not in item["personas"] and persona not in item["personas"]:
        return False
    return modesty == "regular" or item["modest"]


def cost_per_wear(item, tier):
    """Mid-point price of the tier ÷ lifetime wears (life years × wears per year), in whole taka."""
    low, high = item[tier]
    return round((low + high) / 2 / (item["life_years"] * item["wears_per_year"]))


def lifetime_wears(item):
    return round(item["life_years"] * item["wears_per_year"])


def clean_owned(raw, valid_keys):
    """{item_key: count} from a user -> (counts, errors). Counts are whole numbers 0..MAX_OWNED; 0 is dropped."""
    owned, errors = {}, {}
    for key, value in raw.items():
        if key not in valid_keys:
            errors[key] = "unknown"
            continue
        if isinstance(value, bool) or (isinstance(value, float) and not value.is_integer()):
            errors[key] = "number"
            continue
        try:
            count = int(value)
        except (TypeError, ValueError, OverflowError):
            errors[key] = "number"
            continue
        if not 0 <= count <= MAX_OWNED:
            errors[key] = "number"
            continue
        if count:
            owned[key] = count
    return owned, errors


def plan(items, owned, persona, gender, modesty, budget, season, count=3):
    """
    RS-4d §6.2-6.3. Returns (capsule, next_items).

    capsule: the items for `season` that fit the profile, in table order, each
    with owned and gap. next_items: up to `count` items with a gap, from this
    season or (weighted down) the next, best first: score = (4 - priority) x
    gap share x season fit x (1 + 0.1 x seasons covered) x persona fit; ties
    go to the lower cost per wear, then table order. At most one item per
    category, so the three aren't all footwear (PROVISIONAL). Prices stay
    inside the user's tier; the tier above is mentioned only when its cost per
    wear is clearly lower.
    """
    upcoming = NEXT_SEASON[season]
    capsule, candidates = [], []
    for item in items:
        if not item_fits(item, persona, gender, modesty):
            continue
        have = owned.get(item["key"], 0)
        gap = max(0, item["qty"] - have)
        entry = dict(item, owned=have, gap=gap, cost_per_wear=cost_per_wear(item, budget), lifetime_wears=lifetime_wears(item))
        if season in item["seasons"]:
            capsule.append(entry)
            fit = 1.0
        elif upcoming in item["seasons"]:
            fit = NEXT_SEASON_FIT
        else:
            continue
        if gap:
            persona_fit = PERSONA_FIT if persona in item["personas"] else 1.0
            entry["score"] = round((4 - item["priority"]) * (gap / item["qty"]) * fit * (1 + 0.1 * len(item["seasons"])) * persona_fit, 6)
            entry["for_next_season"] = fit < 1
            above = TIER_ABOVE.get(budget)
            if above and cost_per_wear(item, above) <= UPGRADE_CPW_RATIO * entry["cost_per_wear"]:
                entry["upgrade"] = {"tier": above, "cost_per_wear": cost_per_wear(item, above)}
            candidates.append(entry)
    candidates.sort(key=lambda entry: (-entry["score"], entry["cost_per_wear"]))
    picked, categories = [], set()
    for entry in candidates:
        if entry["category"] not in categories:
            picked.append(entry)
            categories.add(entry["category"])
        if len(picked) == count:
            break
    return capsule, picked


def shop_links(item, gender, budget, shops, limit=3):
    """Search links only (never a product): verified https shops that sell this category, tier and clothing set.
    RS-4d §5.1: a query-string template gets quote_plus, a path template quote(safe="")."""
    from urllib.parse import quote, quote_plus

    links = []
    for shop in shops:
        template = shop["template"]
        if not (shop["verified"] and template.startswith("https://") and "{q}" in template):
            continue
        if budget not in shop["tiers"] or item["category"] not in shop["categories"] or gender not in shop["genders"]:
            continue
        in_query = "?" in template.split("{q}", 1)[0]
        words = quote_plus(item["search"]) if in_query else quote(item["search"], safe="")
        links.append({"shop": shop["name"], "url": template.replace("{q}", words)})
        if len(links) == limit:
            break
    return links
