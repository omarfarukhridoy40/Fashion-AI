"""
FA-10 Suit Studio rules (RS-4c). Pure functions on plain dicts: no models, no
Django. Content (options, colours, fabrics, rules) comes in from db_access.
"""

import math

GROUPS = ("cut", "breasting", "buttons", "lapel", "lapel_width", "vents", "pockets", "trouser_break", "trouser_rise", "pieces")
# RS-4c §1: the house default (soft-leaning cut, single-breasted, 2 buttons, notch ~8-9 cm, double vents, flap pockets). PROVISIONAL.
HOUSE_DEFAULT = {
    "cut": "roman", "breasting": "single", "buttons": "two", "lapel": "notch", "lapel_width": "medium", "vents": "double",
    "pockets": "flap", "trouser_break": "quarter", "trouser_rise": "mid", "pieces": "two",
}
HOUSE_COLOUR = "navy"
RULE_KINDS = ("colour", "shape", "height", "occasion")
SHORT_CM, TALL_CM = 163, 180          # PROVISIONAL: RS-4c gives no numbers; Bangladeshi men average about 165 cm
CM_PER_INCH = 2.54
YARD_M = 0.9144
# RS-4c §6: 150 cm cloth; add 0.5 m for a big chest or tall man.
BASE_METRES = {"two": 3.5, "three": 4.5}
EXTRA_METRES, BIG_CHEST_CM, VERY_TALL_CM = 0.5, 112, 185
RANGE_CM = (5.0, 250.0)
HEIGHT_RANGE_CM = (120.0, 230.0)
WEIGHT_RANGE_KG = (30.0, 250.0)


def height_band(height_cm):
    if not height_cm:
        return None
    if height_cm < SHORT_CM:
        return "short"
    if height_cm >= TALL_CM:
        return "tall"
    return None


def _applies(rule, design):
    for group, value in rule.get("suggest", {}).items():
        if group in design:
            design[group] = value


def recommend(rules, shape=None, height_cm=None, occasion=None, depth=None, undertone=None, budget=None, fabrics=()):
    """
    RS-4c §4-6: start from the house default, then apply the body-shape row,
    the occasion row (formality wins over shape for lapel, pockets and pieces)
    and the height row, then undo anything a shape or height row says to avoid.
    Returns (design, notes): notes are (kind, key) pairs whose advice applies.
    """
    design, notes = dict(HOUSE_DEFAULT), []
    shape_rule = rules["shape"].get(shape)
    occasion_rule = rules["occasion"].get(occasion)
    height_rule = rules["height"].get(height_band(height_cm))
    for kind, key, rule in (("shape", shape, shape_rule), ("occasion", occasion, occasion_rule), ("height", height_band(height_cm), height_rule)):
        if rule:
            _applies(rule, design)
            notes.append((kind, key))
    for rule in (shape_rule, height_rule):
        for group, avoided in (rule or {}).get("avoid", {}).items():
            if design.get(group) in avoided:
                design[group] = HOUSE_DEFAULT[group]
    design = fix_constraints(design, occasion)
    colour_rule = rules["colour"].get(f"{depth}:{undertone}")
    if colour_rule:
        notes.append(("colour", f"{depth}:{undertone}"))
    design["colour"] = pick_colour(occasion_rule, colour_rule)
    tier_fabrics = [fabric["key"] for fabric in fabrics if fabric["tier"] == budget] or [fabric["key"] for fabric in fabrics]
    design["fabric"] = tier_fabrics[0] if tier_fabrics else ""
    design["occasion"] = occasion or ""
    return design, notes


def pick_colour(occasion_rule, colour_rule):
    """The first occasion colour that flatters the skin; else the first that isn't avoided; else the skin's best; else navy."""
    occasion_colours = (occasion_rule or {}).get("colours", [])
    best = (colour_rule or {}).get("colours", [])
    avoid = (colour_rule or {}).get("avoid", {}).get("colour", [])
    for colour in occasion_colours:
        if colour in best:
            return colour
    for colour in occasion_colours:
        if colour not in avoid:
            return colour
    return best[0] if best else HOUSE_COLOUR


def fix_constraints(design, occasion=None):
    """RS-4c §3: a double-breasted jacket has a peak lapel; a shawl collar is for the groom's reception only."""
    design = dict(design)
    if design.get("breasting") == "double_6x2" and design.get("lapel") == "notch":
        design["lapel"] = "peak"
    if design.get("lapel") == "shawl" and occasion != "groom_reception":
        design["lapel"] = "peak" if design.get("breasting") == "double_6x2" else "notch"
    return design


def constraint_errors(design):
    """Hard rules a saved design must meet. Returns {group: code}."""
    errors = {}
    if design.get("breasting") == "double_6x2" and design.get("lapel") == "notch":
        errors["lapel"] = "double_needs_peak"
    return errors


def warnings(design, rules, shape=None, height_cm=None, occasion=None, depth=None, undertone=None):
    """Choices the guides advise against: [(kind, key, group)]. Advice, not errors."""
    found = []
    for kind, key in (("shape", shape), ("height", height_band(height_cm))):
        rule = rules[kind].get(key)
        for group, avoided in (rule or {}).get("avoid", {}).items():
            if design.get(group) in avoided:
                found.append((kind, key, group))
    if design.get("lapel") == "shawl" and occasion != "groom_reception":
        found.append(("occasion", occasion or "", "lapel"))
    colour_rule = rules["colour"].get(f"{depth}:{undertone}")
    if colour_rule and design.get("colour") in colour_rule.get("avoid", {}).get("colour", []):
        found.append(("colour", f"{depth}:{undertone}", "colour"))
    return found


def colour_fit(colour, rules, depth=None, undertone=None):
    """'best', 'avoid' or 'ok' for this skin; navy and charcoal always pass (RS-4c §5)."""
    rule = rules["colour"].get(f"{depth}:{undertone}")
    if not rule:
        return "ok"
    if colour in rule.get("colours", []):
        return "best"
    if colour in rule.get("avoid", {}).get("colour", []):
        return "avoid"
    return "ok"


def fabric_metres(pieces, chest_cm=None, height_cm=None):
    """RS-4c §6: metres of 150 cm cloth to buy, and the same in yards (rounded up to half a yard)."""
    metres = BASE_METRES.get(pieces, BASE_METRES["two"])
    if (chest_cm and chest_cm > BIG_CHEST_CM) or (height_cm and height_cm > VERY_TALL_CM):
        metres += EXTRA_METRES
    return metres, math.ceil(metres / YARD_M * 2) / 2


def cloth_cost(metres, price_per_metre):
    """Estimated cloth cost range for the metres needed (BDT, rounded to 100)."""
    low, high = price_per_metre
    return [int(round(metres * low, -2)), int(round(metres * high, -2))]


def to_cm(value, unit):
    return round(value * CM_PER_INCH, 1) if unit == "in" else round(value, 1)


def clean_measurements(values, unit, keys):
    """
    {key: number or None} in `unit` -> ({key: cm, weight in kg}, {key: 'range'}).
    Every measurement is optional: the tailor sheet prints blanks for the
    missing ones and the tailor re-measures anyway.
    """
    cleaned, problems = {}, {}
    for key in keys:
        value = values.get(key)
        if value in (None, ""):
            continue
        if key == "weight":
            low, high = WEIGHT_RANGE_KG
            number = round(float(value), 1)
        else:
            low, high = HEIGHT_RANGE_CM if key == "height" else RANGE_CM
            number = to_cm(float(value), unit)
        if not low <= number <= high:
            problems[key] = "range"
            continue
        cleaned[key] = number
    return cleaned, problems
