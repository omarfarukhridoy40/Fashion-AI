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
