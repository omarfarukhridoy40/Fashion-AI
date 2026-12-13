"""
API-1 serializers.

The analyze serializer mirrors the questionnaire in skin_form.html: the same
field names and option values, so the engine receives exactly what the web form
would post. Choices are listed here once; test_api_analyze checks they still
match the form's options.
"""

import json

from django.db.models import Model
from django.urls import reverse
from rest_framework import serializers

from skin.goals import get_goal_choices
from skin.logic import CAMERA_BANDS, CAMERA_STAND_IN_BANDS, PLAIN_TEXT_MAX_CHARS
from skin.camera import SKIN_DEPTH_BANDS
from django.utils.translation import gettext as _

# CAM-1: every question accepts "unsure" ("Not sure"), counted as skipped.
QUIZ_CHOICES = {
    "after_wash": ("tight", "normal", "oily", "unsure"),
    "after_hours": ("dry", "normal", "oily_tzone", "very_oily", "unsure"),
    "pores": ("not_visible", "visible", "very_visible", "unsure"),
    "flaky": ("no", "seasonal", "sometimes", "yes_often", "unsure"),
    "reaction": ("fine", "slight", "redness", "burning", "unsure"),
    "experience": ("none", "basic", "intermediate", "advanced", "unsure"),
    "age_group": ("teen", "adult_20_27", "adult_28_35", "adult_35_plus", "unknown"),
    "sun_exposure": ("low_sun", "medium_sun", "high_sun", "unsure"),
    "mark_tendency": ("none", "fades", "lingers", "unsure"),
    "pregnancy": ("yes", "no", "prefer_not"),
}
CONCERN_CHOICES = (
    "acne", "pigmentation", "dullness", "dryness", "excess_oil", "sensitivity",
    "aging", "comedones", "dark_circles", "none",
)
MAX_LIST_ITEMS = 12


class AnalyzeRequestSerializer(serializers.Serializer):
    after_wash = serializers.ChoiceField(QUIZ_CHOICES["after_wash"])
    # Required unless camera_oiliness is mild or marked (camera + 3 questions mode, FC-4, CAM-1).
    after_hours = serializers.ChoiceField(QUIZ_CHOICES["after_hours"], required=False)
    pores = serializers.ChoiceField(QUIZ_CHOICES["pores"], required=False)
    flaky = serializers.ChoiceField(QUIZ_CHOICES["flaky"], required=False)
    reaction = serializers.ChoiceField(QUIZ_CHOICES["reaction"], required=False)
    experience = serializers.ChoiceField(QUIZ_CHOICES["experience"], required=False)
    age_group = serializers.ChoiceField(QUIZ_CHOICES["age_group"], required=False)
    sun_exposure = serializers.ChoiceField(QUIZ_CHOICES["sun_exposure"], required=False)
    mark_tendency = serializers.ChoiceField(QUIZ_CHOICES["mark_tendency"], required=False)
    pregnancy = serializers.ChoiceField(QUIZ_CHOICES["pregnancy"], required=False)
    concerns = serializers.ListField(
        child=serializers.ChoiceField(CONCERN_CHOICES), required=False, max_length=MAX_LIST_ITEMS,
    )
    skin_goals = serializers.ListField(
        child=serializers.CharField(max_length=50), required=False, max_length=MAX_LIST_ITEMS,
    )
    plain_text_input = serializers.CharField(required=False, allow_blank=True, max_length=PLAIN_TEXT_MAX_CHARS, trim_whitespace=False)
    # FC-4: bands from POST /api/v1/skin/camera/ (form_fields), passed back here.
    camera_oiliness = serializers.ChoiceField(CAMERA_BANDS, required=False)
    camera_redness = serializers.ChoiceField(CAMERA_BANDS, required=False)
    camera_dark_circles = serializers.ChoiceField(CAMERA_BANDS, required=False)
    camera_uneven_tone = serializers.ChoiceField(CAMERA_BANDS, required=False)
    # FA-2: not read by the engine; prefills the Fashion palette (RS-4b).
    camera_skin_depth = serializers.ChoiceField(SKIN_DEPTH_BANDS, required=False)
    # DF-1: the same body sent to skin/camera/. With save=true it is validated again and its numbers kept (never a
    # photo: any field that is not one of the numbers drops the scan).
    camera_scan = serializers.JSONField(required=False, help_text="DF-1: the skin/camera/ request body, kept with save=true.")
    consent = serializers.BooleanField(
        help_text="S-10: the user agreed that their answers may be used to suggest a routine. Must be true.",
    )
    # SEC-1: no max_length or choices here, so any wrong value gets the same 400 naming the current version (api.views).
    consent_version = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, trim_whitespace=False,
        help_text="SEC-1: the version of the consent text the client showed. Required with save=true, and when sent it must "
                  "be the current version; otherwise 400 with current_consent_version and nothing is stored.",
    )
    save = serializers.BooleanField(
        required=False, default=False,
        help_text="Signed-in users only: store these answers as the user's skin profile.",
    )

    def validate(self, attrs):
        # CAM-1 (decision 2): only photo shine (mild or marked) stands in for the
        # after-hours answer; with no shine the question must be answered.
        if not attrs.get("after_hours") and attrs.get("camera_oiliness") not in CAMERA_STAND_IN_BANDS:
            raise serializers.ValidationError(
                {"after_hours": [_("This field is required unless camera_oiliness is mild or marked.")]})
        return attrs

    def validate_consent(self, value):
        if value is not True:
            raise serializers.ValidationError(_("Consent is required before we can analyse your skin."))
        return value

    def validate_concerns(self, value):
        # The engine counts each entry; a repeated concern must not count twice.
        return list(dict.fromkeys(value))

    def validate_skin_goals(self, value):
        value = list(dict.fromkeys(value))
        known = {choice["key"] for choice in get_goal_choices()}
        unknown = [goal for goal in value if goal not in known]
        if unknown:
            raise serializers.ValidationError(_("Unknown goal(s): %(goals)s.") % {"goals": ", ".join(unknown[:5])})
        return value


class TokenRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=100)
    password = serializers.CharField(max_length=128, trim_whitespace=False, style={"input_type": "password"})


class TokenResponseSerializer(serializers.Serializer):
    token = serializers.CharField()


class CameraMeasurementsSerializer(serializers.Serializer):
    """Schema-only description of the camera payload; skin.camera validates it."""
    version = serializers.CharField()
    measurements = serializers.DictField(child=serializers.FloatField())
    quality = serializers.DictField(child=serializers.FloatField())


def jsonable(value):
    """
    Make an engine result JSON-safe. Product rows become plain dicts (only the
    fields the result page shows); anything else unknown becomes its string.
    """
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [jsonable(item) for item in value]
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, Model) and value._meta.model_name == "product":
        return {
            "id": value.pk,
            "name": value.name,
            "note": value.note,
            "buy_link": value.buy_link,
            # P-1: clients open go_url (it logs the click and adds the affiliate tag), not buy_link.
            "go_url": reverse("product_go", args=[value.pk]) if value.buy_link else "",
            "shop": value.shop,
            "price_bdt": value.price_bdt,
            "budget_tier": value.budget_tier,
            "sensitivity_safe": value.sensitivity_safe,
            "pregnancy_safe": value.pregnancy_safe,
            "is_demo": value.is_demo,
        }
    return str(value)


def profile_payload(profile):
    try:
        skin_states = json.loads(profile.skin_states) if profile.skin_states else []
    except ValueError:
        skin_states = []
    return {
        "skin_type": profile.skin_type,
        "skin_states": skin_states,
        "top_concerns": [c for c in profile.top_concerns.split(",") if c],
        "primary_concern": profile.primary_concern,
        "is_phased": profile.is_phased,
        "red_flag": profile.red_flag,
        "phased_reason": profile.phased_reason,
        "questionnaire_version": profile.questionnaire_version,
        "consent_version": profile.consent_version,
        "consent_given_at": profile.consent_given_at.isoformat() if profile.consent_given_at else None,
        "routine_start_date": profile.routine_start_date.isoformat() if profile.routine_start_date else None,
        "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
    }
