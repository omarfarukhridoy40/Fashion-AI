"""
S8-7 (owner decision 7): what survives when a skin profile is deleted.

Pure functions (no model imports). A deleted profile leaves a copy of its
structured answers and results with nothing that identifies the person: no user
or session link, no name, email or phone, no free text, no photo, and the month
only (IC-0b, owner decision of 11 December 2026; it was the day in Sprint 8). Only answers given under a consent text that named this keeping are
copied (KEEP_CONSENT_VERSIONS); earlier consent promised deletion.
"""

import re

from django.db.models import Count

# Consent texts that tell the user their answers are kept without identity. Add each new version here.
# 2026-12-3: the questionnaire box; 2026-12-3d: the dashboard box for answers saved before consent existed;
# 2026-12-4 (DF-1): the questionnaire box that also names the camera numbers; 2026-12-5: the same box, "not linked to me" (L13);
# 2026-12-5d (OD-1, N-18d): the dashboard box, "not linked to me".
KEEP_CONSENT_VERSIONS = frozenset({"2026-12-3", "2026-12-3d", "2026-12-4", "2026-12-5", "2026-12-5d"})

# DF-1: consent texts that tell the user their camera scan numbers are kept, and kept without identity after a
# deletion. A scan saved under any other version is deleted, not copied. Add a version only if its text names this.
SCAN_KEEP_CONSENT_VERSIONS = frozenset({"2026-12-4", "2026-12-5"})

# The questionnaire's structured answers: each value is one key from a fixed list of choices.
# Free text (plain_text_input) and anything not listed here is never kept.
STRUCTURED_FIELDS = (
    "concerns", "skin_goals", "age_group", "pregnancy", "after_wash", "after_hours", "flaky", "pores", "reaction",
    "experience", "sun_exposure", "mark_tendency", "capture_mode",
    "camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone", "camera_skin_depth",
)
_ANSWER_KEY = re.compile(r"[a-z0-9_\-]{1,40}")
MAX_VALUES = 12     # api.serializers.MAX_LIST_ITEMS


# SEC-1 (OD-1 security review; owner decisions N-7 and N-18e): no export, staff page or query helper shows a group of
# fewer than MIN_GROUP_SIZE people. The rows hold no identity, but in a small group the month, skin type, concerns,
# pregnancy and age group together could point to a person (docs/design/anonymised-rows.md). group_counts is the one way
# to read the anonymised rows for display; skin.tests.test_sec1 fails if anything else names the models.
MIN_GROUP_SIZE = 30

# The fields a count may be grouped by, one at a time. Single fields only: two counts by one field each cannot be
# combined into the count of a smaller group, while a count by two fields at once could single out a few people. Free
# text, the answers (pregnancy, age group, concerns) and the camera numbers are never grouped here; add a field only with
# a security review.
GROUP_FIELDS = {
    "AnonymisedSkinResult": ("day", "skin_type", "primary_concern", "red_flag", "questionnaire_version"),
    "AnonymisedCameraScan": ("day", "measurement_version"),
}


def group_counts(queryset, field):
    """
    SEC-1: how many anonymised rows share each value of one field, as [{"value", "count"}] in value order. Two rules:
    1. a group of fewer than MIN_GROUP_SIZE people is left out, with no count and no "other" row;
    2. when 1 to MIN_GROUP_SIZE - 1 people would be left out of the table, it shows nothing. Otherwise a total (another
       table whose groups are all shown) minus the shown counts would give the size of the small group. Leaving out only
       the smallest shown group as well is not enough: 31 left out would then tell that a 30 and a 1 were hidden
       (security review LOW-4).
    A filtered queryset (one month) is counted the same way, so a filter cannot narrow a group below the minimum. One
    row is one deleted profile, so a count is a count of people.
    """
    fields = GROUP_FIELDS.get(queryset.model.__name__, ())
    if field not in fields:
        raise ValueError(f"{queryset.model.__name__} counts may be grouped by one of {fields}")
    groups = list(queryset.order_by(field).values(field).annotate(people=Count("pk")))
    shown = [{"value": g[field], "count": g["people"]} for g in groups if g["people"] >= MIN_GROUP_SIZE]
    left_out = sum(g["people"] for g in groups) - sum(s["count"] for s in shown)
    return [] if 0 < left_out < MIN_GROUP_SIZE else shown


# IC-0b: the anonymised copy keeps the month, stored as its first day. Set to "day" to keep the exact date again.
DATE_PRECISION = "month"


def anonymised_date(day):
    """The date kept on an anonymised copy: the first day of the month (or the day itself if DATE_PRECISION is "day")."""
    if day is None or DATE_PRECISION == "day":
        return day
    return day.replace(day=1)


def keeps(consent_version, consent_given):
    """Whether a profile's answers may be kept, anonymised, after it is deleted."""
    return bool(consent_given) and consent_version in KEEP_CONSENT_VERSIONS


def structured_answers(raw_input, allowed=None):
    """
    The known structured answers of a raw questionnaire dict-of-lists. Security review M1: with `allowed`
    ({field: set of choice keys}) a value is kept only if it is one of that field's real choices, so free text
    posted into a choice field (a name, a phone number) is never kept. A field missing from `allowed` is dropped.
    """
    kept = {}
    for name in STRUCTURED_FIELDS:
        values = raw_input.get(name) if isinstance(raw_input, dict) else None
        if not isinstance(values, list):
            continue
        choices = None if allowed is None else allowed.get(name, frozenset())
        clean = [value for value in values if isinstance(value, str) and _ANSWER_KEY.fullmatch(value)
                 and (choices is None or value in choices)]
        if clean:
            kept[name] = list(dict.fromkeys(clean))[:MAX_VALUES]
    return kept


def anonymised_fields(profile, allowed=None):
    """The fields of the anonymised copy of a profile (any object with the UserSkinProfile attributes)."""
    created = profile.created_at
    return {
        "day": anonymised_date(created.date()) if created else None,
        "questionnaire_version": profile.questionnaire_version or "",
        "answers": structured_answers(profile.raw_input or {}, allowed),
        "skin_type": profile.skin_type or "",
        "skin_states": profile.skin_states or "",
        "top_concerns": profile.top_concerns or "",
        "primary_concern": profile.primary_concern or "",
        "conflict_detected": bool(profile.conflict_detected),
        "is_phased": bool(profile.is_phased),
        "phased_reason": profile.phased_reason or "",
        "red_flag": bool(profile.red_flag),
        "consent_version": profile.consent_version,
    }


def allowed_choices(quiz_choices, concern_choices, goal_keys, camera_bands, depth_bands):
    """{field: frozenset of choice keys} from the questionnaire's own choice lists (skin.apps passes them in)."""
    allowed = {name: frozenset(values) for name, values in quiz_choices.items()}
    allowed["concerns"] = frozenset(concern_choices)
    allowed["skin_goals"] = frozenset(goal_keys)
    allowed["capture_mode"] = frozenset(("camera", "quiz"))
    for name in ("camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone"):
        allowed[name] = frozenset(camera_bands)
    allowed["camera_skin_depth"] = frozenset(depth_bands)
    return allowed


def keeps_scan(consent_version):
    """DF-1: whether a camera scan may be kept, anonymised, after it is deleted."""
    return consent_version in SCAN_KEEP_CONSENT_VERSIONS


def _numbers(data, keys):
    """Only the known keys whose value is a plain finite number: anything else in the JSON is never copied."""
    if not isinstance(data, dict):
        return {}
    return {key: float(data[key]) for key in keys
            if isinstance(data.get(key), (int, float)) and not isinstance(data[key], bool) and data[key] == data[key]
            and abs(data[key]) != float("inf")}


def anonymised_scan_fields(scan):
    """The fields of the anonymised copy of a camera scan (any object with the CameraScan attributes)."""
    from .camera import BANDS, MEASUREMENT_RANGES, QUALITY_RANGES, THRESHOLDS     # pure module: no models

    created = scan.created_at
    bands = scan.bands if isinstance(scan.bands, dict) else {}
    return {
        "day": anonymised_date(created.date()) if created else None,
        "measurement_version": scan.measurement_version or "",
        "numbers": _numbers(scan.numbers, MEASUREMENT_RANGES),
        "bands": {name: bands[name] for name in THRESHOLDS if bands.get(name) in BANDS},
        "quality": _numbers(scan.quality, QUALITY_RANGES),
        "consent_version": scan.consent_version,
    }
