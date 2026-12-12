"""
FC-2 / API-1: turn on-device face measurements into camera signals.

Pure module (no models, no I/O), like logic.py. The phone measures each face
region (static/skin/camera/measure.js) and sends ONLY these numbers to
POST /api/v1/skin/camera/; the photo never leaves the phone. This module checks
every number is in range, re-checks the capture quality, and maps the numbers
to bands (none / mild / marked) that the engine reads as the `camera` signal
source (FC-4).

THRESHOLDS ARE PROVISIONAL. They come from general colour-science reasoning, not
from measured Bangladeshi users. Redness in particular is harder to see on
brown skin (more melanin lowers the a* contrast), so the redness bands use the
cheek-minus-forehead difference rather than an absolute a* value. FC-5
(docs/research/FC-5-validation-plan.md) describes how they get tuned.
"""
from django.utils.translation import gettext, gettext_lazy

MEASUREMENT_VERSION = "fc2-2026-12"

BANDS = ("none", "mild", "marked")

# Field -> (min, max). CIELAB L* is 0-100; a* for skin sits well inside -20..60.
MEASUREMENT_RANGES = {
    "tzone_shine_fraction": (0.0, 1.0),   # share of T-zone pixels that are specular highlights
    "tzone_l_mean":         (0.0, 100.0),
    "tzone_a_mean":         (-20.0, 60.0),
    "cheek_l_mean":         (0.0, 100.0),
    "cheek_a_mean":         (-20.0, 60.0),
    "cheek_l_std":          (0.0, 50.0),  # spread of lightness across the cheeks
    "under_eye_l_mean":     (0.0, 100.0),
}

QUALITY_RANGES = {
    "brightness":       (0.0, 255.0),     # mean face luma, 0-255
    "sharpness":        (0.0, 100000.0),  # variance of the Laplacian on the face box
    "yaw":              (-90.0, 90.0),    # degrees
    "pitch":            (-90.0, 90.0),
    "roll":             (-90.0, 90.0),
    "face_width_ratio": (0.0, 1.0),       # face width / frame width
}

# The quality gate (FC-1). The phone applies the same limits before it measures
# (static/skin/camera/measure.js QUALITY_LIMITS); the server re-checks them.
QUALITY_LIMITS = {
    "min_brightness": 70.0,
    "max_brightness": 215.0,
    "min_sharpness": 60.0,
    "max_yaw": 15.0,
    "max_pitch": 15.0,
    "max_roll": 12.0,
    "min_face_width_ratio": 0.30,
    "max_face_width_ratio": 0.85,
}

QUALITY_MESSAGES = {
    "too_dark": gettext_lazy("The photo is too dark. Face a window or a bright light and try again."),
    "too_bright": gettext_lazy("The photo is too bright. Move out of direct sunlight or away from the lamp."),
    "blurry": gettext_lazy("The photo is blurry. Hold the phone still, or rest it on something, and try again."),
    "angled": gettext_lazy("Your face is turned or tilted. Look straight at the camera."),
    "too_far": gettext_lazy("Move the phone a little closer so your face fills the oval."),
    "too_close": gettext_lazy("Move the phone a little further away so your whole face fits in the oval."),
}

# Provisional band thresholds: (mild_at, marked_at) on each signal's value.
THRESHOLDS = {
    "oiliness":     (0.02, 0.06),  # tzone_shine_fraction
    "redness":      (3.0, 6.0),    # cheek a* minus T-zone a*
    "dark_circles": (6.0, 12.0),   # cheek L* minus under-eye L*
    "uneven_tone":  (4.0, 7.0),    # cheek L* standard deviation
}

SIGNAL_LABELS = {
    "oiliness": "shine",
    "redness": "redness",
    "dark_circles": "under-eye darkness",
    "uneven_tone": "uneven tone",
}


MAX_REPORTED_ERRORS = 20


class CameraDataError(ValueError):
    """The measurements are missing, malformed or out of range. `errors` maps field -> message."""

    def __init__(self, errors):
        super().__init__("; ".join(f"{k}: {v}" for k, v in errors.items()))
        self.errors = errors


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError
    try:
        value = float(value)
    except (ValueError, OverflowError):
        raise TypeError
    if value != value or value in (float("inf"), float("-inf")):
        raise TypeError
    return value


def validate_numbers(data, ranges):
    """Every field in `ranges` must be a finite number within range. Extra fields are an error."""
    if not isinstance(data, dict):
        raise CameraDataError({"non_field_errors": "Expected an object of numbers."})
    errors = {}
    clean = {}
    for field, (low, high) in ranges.items():
        if field not in data:
            errors[field] = gettext("This field is required.")
            continue
        try:
            value = _number(data[field])
        except TypeError:
            errors[field] = gettext("Must be a number.")
            continue
        if not low <= value <= high:
            errors[field] = gettext("Must be between %(low)s and %(high)s.") % {"low": f"{low:g}", "high": f"{high:g}"}
            continue
        clean[field] = value
    unknown = [field for field in data if field not in ranges]
    for field in unknown[:MAX_REPORTED_ERRORS]:
        errors[str(field)[:40]] = gettext("Unknown field.")
    if errors:
        raise CameraDataError(errors)
    return clean


def quality_problems(quality):
    """The FC-1 quality gate: a list of problem codes (empty means the shot is usable)."""
    limits = QUALITY_LIMITS
    problems = []
    if quality["brightness"] < limits["min_brightness"]:
        problems.append("too_dark")
    elif quality["brightness"] > limits["max_brightness"]:
        problems.append("too_bright")
    if quality["sharpness"] < limits["min_sharpness"]:
        problems.append("blurry")
    if (abs(quality["yaw"]) > limits["max_yaw"] or abs(quality["pitch"]) > limits["max_pitch"]
            or abs(quality["roll"]) > limits["max_roll"]):
        problems.append("angled")
    if quality["face_width_ratio"] < limits["min_face_width_ratio"]:
        problems.append("too_far")
    elif quality["face_width_ratio"] > limits["max_face_width_ratio"]:
        problems.append("too_close")
    return problems


def band(value, thresholds):
    mild_at, marked_at = thresholds
    if value >= marked_at:
        return "marked"
    if value >= mild_at:
        return "mild"
    return "none"


# FA-2 (RS-4b §3, PROVISIONAL): cheek L* -> the skin-depth band the Fashion
# palette is prefilled with. Cut-offs assume b* = 17 and a well-exposed cheek;
# the user always confirms the band. Not a signal: the skin engine never reads it.
SKIN_DEPTH_BANDS = ("light", "wheatish", "medium", "tan", "deep")
SKIN_DEPTH_L_CUTOFFS = ((65.0, "light"), (59.0, "wheatish"), (53.0, "medium"), (47.0, "tan"))


def skin_depth_band(cheek_l_mean):
    for cutoff, depth in SKIN_DEPTH_L_CUTOFFS:
        if cheek_l_mean >= cutoff:
            return depth
    return "deep"


def derive_signals(measurements):
    """Validated measurements -> {signal: {"value": float, "band": str}}."""
    values = {
        "oiliness": measurements["tzone_shine_fraction"],
        "redness": measurements["cheek_a_mean"] - measurements["tzone_a_mean"],
        "dark_circles": measurements["cheek_l_mean"] - measurements["under_eye_l_mean"],
        "uneven_tone": measurements["cheek_l_std"],
    }
    return {name: {"value": round(value, 4), "band": band(value, THRESHOLDS[name])} for name, value in values.items()}


def validate_payload(payload):
    """A full payload ({"version", "measurements", "quality"}) -> (measurements, quality), validated. Raises CameraDataError."""
    if not isinstance(payload, dict):
        raise CameraDataError({"non_field_errors": "Expected a JSON object."})
    if payload.get("version") != MEASUREMENT_VERSION:
        raise CameraDataError({"version": f"Must be {MEASUREMENT_VERSION!r}."})
    errors = {}
    measurements = quality = None
    try:
        measurements = validate_numbers(payload.get("measurements"), MEASUREMENT_RANGES)
    except CameraDataError as exc:
        errors.update({f"measurements.{k}": v for k, v in exc.errors.items()})
    try:
        quality = validate_numbers(payload.get("quality"), QUALITY_RANGES)
    except CameraDataError as exc:
        errors.update({f"quality.{k}": v for k, v in exc.errors.items()})
    for field in sorted(set(payload) - {"version", "measurements", "quality"}, key=str)[:MAX_REPORTED_ERRORS]:
        errors[str(field)[:40]] = gettext("Unknown field.")
    if errors:
        raise CameraDataError(errors)
    return measurements, quality


def analyse_camera_payload(payload):
    """
    Validate a full payload ({"version", "measurements", "quality"}) and return
    {"version", "quality_ok", "problems", "messages", "signals", "form_fields"}.
    Raises CameraDataError for malformed data. A shot that fails the quality
    gate returns quality_ok False and no signals.
    """
    measurements, quality = validate_payload(payload)
    problems = quality_problems(quality)
    if problems:
        return {"version": MEASUREMENT_VERSION, "quality_ok": False, "problems": problems,
                "messages": [QUALITY_MESSAGES[p] for p in problems], "signals": {}, "form_fields": {}}
    signals = derive_signals(measurements)
    return {
        "version": MEASUREMENT_VERSION,
        "quality_ok": True,
        "problems": [],
        "messages": [],
        "signals": signals,
        # What the web form posts on (hidden inputs) and the engine reads (FC-4).
        "form_fields": {**{f"camera_{name}": signal["band"] for name, signal in signals.items()},
                        "camera_skin_depth": skin_depth_band(measurements["cheek_l_mean"])},
    }


def scan_record(payload):
    """
    DF-1: what is kept of one camera scan, or None when the shot fails the quality gate. Only numbers validated
    here: the measurements, the band of each signal and the quality summary, with the measurement version (DF-2
    compares only scans of the same version). Raises CameraDataError for a malformed payload, including any field
    that is not one of the numbers (a photo, a frame), so nothing else can be stored.
    """
    measurements, quality = validate_payload(payload)
    if quality_problems(quality):
        return None
    return {
        "measurement_version": MEASUREMENT_VERSION,
        "numbers": measurements,
        "bands": {name: signal["band"] for name, signal in derive_signals(measurements).items()},
        "quality": quality,
    }
