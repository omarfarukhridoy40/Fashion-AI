"""
S8-7 (owner decision 7): what survives when a skin profile is deleted.

Pure functions (no model imports). A deleted profile leaves a copy of its
structured answers and results with nothing that identifies the person: no user
or session link, no name, email or phone, no free text, no photo, and the month
only (IC-0b, owner decision of 11 December 2026; it was the day in Sprint 8). Only answers given under a consent text that named this keeping are
copied (KEEP_CONSENT_VERSIONS); earlier consent promised deletion.
"""

import re

# Consent texts that tell the user their answers are kept without identity. Add each new version here.
# 2026-12-3: the questionnaire box; 2026-12-3d: the dashboard box for answers saved before consent existed.
KEEP_CONSENT_VERSIONS = frozenset({"2026-12-3", "2026-12-3d"})

# The questionnaire's structured answers: each value is one key from a fixed list of choices.
# Free text (plain_text_input) and anything not listed here is never kept.
STRUCTURED_FIELDS = (
    "concerns", "skin_goals", "age_group", "pregnancy", "after_wash", "after_hours", "flaky", "pores", "reaction",
    "experience", "sun_exposure", "mark_tendency", "capture_mode",
    "camera_oiliness", "camera_redness", "camera_dark_circles", "camera_uneven_tone", "camera_skin_depth",
)
_ANSWER_KEY = re.compile(r"[a-z0-9_\-]{1,40}")
MAX_VALUES = 12     # api.serializers.MAX_LIST_ITEMS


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
