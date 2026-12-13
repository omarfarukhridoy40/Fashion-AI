"""
API-1: the versioned REST API at /api/v1/.

Every feature goes through here first (API-first, MASTER_PLAN): the web pages
and the Android app (AND-1) call the same engine through the same rules.

- auth/token/      POST email + password -> token; DELETE revokes the token.
- skin/analyze/    quiz answers in, full result JSON out (consent required).
- skin/camera/     on-device face measurements in (numbers only), bands out.
- me/profile/      the signed-in user's saved profile and regenerated routine;
                   DELETE removes it (delete-my-data, S-10).
"""

import json
import logging

from django.contrib.auth import authenticate
from django.core.files.uploadhandler import MemoryFileUploadHandler
from django.http import Http404, QueryDict
from django.urls import reverse
from django.utils.translation import gettext as _
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.parsers import MultiPartParser
from rest_framework.views import APIView

from core.idempotency import idempotent
from doctor.services import delete_patient_data
from fashion.services import delete_fashion_data
from skin import face_ai
from skin.camera import CameraDataError, analyse_camera_payload
from skin.models import CameraScan, ProductClick, QuizStepCount, UserSkinProfile
from skin.localize import localize, localize_text
from metrics.models import record
from skin.views import (CONSENT_VERSION, DASHBOARD_CONSENT_VERSION, _persist_skin_profile, _regenerate_result, _run_full_analysis,
                        record_quiz_finished, result_suggestions, stamp_consent)

from .throttles import LoginEmailThrottle, WriteScopedThrottle
from .serializers import (
    AnalyzeRequestSerializer,
    CameraMeasurementsSerializer,
    TokenRequestSerializer,
    TokenResponseSerializer,
    jsonable,
    profile_payload,
)

_DETAIL = inline_serializer("Detail", {"detail": serializers.CharField()})
_CONSENT_VERSION_HELP = "SEC-1: the version of the consent text the client showed; it must be the current one."
_CONSENT_REFUSED = inline_serializer("ConsentVersionRefused", {
    "consent_version": serializers.ListField(child=serializers.CharField()),
    "current_consent_version": serializers.CharField()})


def consent_version_refusal(sent, current):
    """
    SEC-1 (OD-1 security review): consent is stamped only for the text the client showed. None when `sent` (the version
    the client says it showed) is `current`; else the 400 that names the current version, so the client can show that
    text and ask again. Nothing is stored on a refusal.
    """
    if sent == current:
        return None
    return Response({"consent_version": [_("Send the version of the consent text you showed; it must be the current one "
                                           "(current_consent_version).")],
                     "current_consent_version": current}, status=status.HTTP_400_BAD_REQUEST)


logger = logging.getLogger(__name__)


class TokenView(APIView):
    """Exchange email + password for an API token, or revoke the current token."""

    throttle_scope = "auth"

    def get_permissions(self):
        return [AllowAny()] if self.request.method == "POST" else [IsAuthenticated()]

    def get_throttles(self):
        throttles = super().get_throttles()
        return throttles + [LoginEmailThrottle()] if self.request.method == "POST" else throttles

    @extend_schema(request=TokenRequestSerializer, responses={200: TokenResponseSerializer, 400: _DETAIL}, auth=[])
    def post(self, request):
        serializer = TokenRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request._request,
            username=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        if user is None or not user.is_active:
            # One message for every failure: no hint whether the email exists.
            return Response({"detail": _("Email or password is wrong.")}, status=status.HTTP_400_BAD_REQUEST)
        token, _created = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})

    @extend_schema(request=None, responses={204: None})
    def delete(self, request):
        # Revoke every token of this user (there is one per user with DRF tokens).
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def _quiz_querydict(data):
    """
    The validated answers as the QueryDict the web form would post (setlist for lists). consent_version goes through like the
    web form's hidden field (SEC-1 LOW-1: the save checks it); AnalyzeView has already refused any version that is not current.
    """
    qd = QueryDict("", mutable=True)
    for key, value in data.items():
        if key == "save":
            continue
        if key == "consent":
            qd["consent"] = "yes"
        elif key == "camera_scan":
            qd[key] = json.dumps(value)      # DF-1: skin.camera_scans reads it as the web form posts it
        elif isinstance(value, list):
            qd.setlist(key, [str(v) for v in value])
        elif value not in (None, ""):
            qd[key] = str(value)
    return qd


class AnalyzeView(APIView):
    """Run the skin engine on quiz answers and return the full result."""

    permission_classes = [AllowAny]
    throttle_scope = "analyze"

    @extend_schema(
        request=AnalyzeRequestSerializer,
        parameters=[OpenApiParameter(
            "Idempotency-Key", str, OpenApiParameter.HEADER, required=False,
            description="ARC-2: send the same key when retrying; the first answer is returned again (1 h).")],
        responses={
            200: inline_serializer("AnalyzeResponse", {"result": serializers.DictField(), "saved": serializers.BooleanField(),
                                                       "suggestions": serializers.DictField(allow_null=True)}),
            400: OpenApiResponse(description="Invalid answers, no consent, or (SEC-1) consent_version missing with save=true "
                                             "or not the current version (the body then names current_consent_version)."),
        },
    )
    @idempotent
    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        # SEC-1: a signed-in save stamps CONSENT_VERSION on the profile (and keeps a camera scan under it), so the client must
        # say it showed that text. Otherwise nothing is stamped, but a version that is sent must still be the current one.
        if (data["save"] and request.user.is_authenticated) or "consent_version" in data:
            refusal = consent_version_refusal(data.get("consent_version"), CONSENT_VERSION)
            if refusal:
                return refusal
        post = _quiz_querydict(data)

        result = _run_full_analysis(post, user=request.user)
        if result.get("error"):
            return Response({"detail": localize_text(result["message"]), "missing_fields": result.get("missing_fields", [])},
                            status=status.HTTP_400_BAD_REQUEST)
        record_quiz_finished(post)

        saved = False
        if serializer.validated_data["save"] and request.user.is_authenticated:
            saved = _persist_skin_profile(request, result, post=post)
        # BIZ-1: beside the result (which stays the engine's own), with the web page's rules.
        return Response({"result": jsonable(localize(result)), "suggestions": jsonable(result_suggestions(request, result, post)),
                         "saved": saved})


class CameraView(APIView):
    """
    FC-2: the phone sends only the numbers it measured on the face (the photo
    never leaves the phone). The server checks every number is in range,
    re-applies the quality gate and returns the bands the questionnaire posts
    on (camera_oiliness, camera_redness, camera_dark_circles, camera_uneven_tone).
    """

    permission_classes = [AllowAny]
    throttle_scope = "camera"

    @extend_schema(
        request=CameraMeasurementsSerializer,
        responses={
            200: inline_serializer("CameraResponse", {
                "version": serializers.CharField(),
                "quality_ok": serializers.BooleanField(),
                "problems": serializers.ListField(child=serializers.CharField()),
                "messages": serializers.ListField(child=serializers.CharField()),
                "signals": serializers.DictField(),
                "form_fields": serializers.DictField(child=serializers.CharField()),
            }),
            400: OpenApiResponse(description="Missing, malformed or out-of-range numbers."),
        },
    )
    def post(self, request):
        try:
            analysis = analyse_camera_payload(request.data)
        except CameraDataError as exc:
            # Same shape as every other validation error: {field: [message]}.
            raise ValidationError({field: [message] for field, message in exc.errors.items()})
        record("camera_used")
        return Response(analysis)


class FaceAIView(APIView):
    """
    FC-3: optional AI read of one face photo. OFF (404) unless AI_ENABLED and
    the face_read AI task are on (AI-0). Needs its own consent
    (face_ai_consent=true). The photo is read into memory, passed to the
    client once and dropped: never written to disk, the database or logs.
    """

    # Signed-in users only (security review M1): an open endpoint would expose
    # paid third-party spend to anyone once the flag is on.
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]
    throttle_scope = "face_ai"

    def initial(self, request, *args, **kwargs):
        if not face_ai.is_enabled():
            raise Http404
        # Refuse an oversized body before anything reads it (the memory handler alone
        # would still stream a huge body to the end before dropping the file).
        try:
            length = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = -1
        if not 0 < length <= face_ai.MAX_IMAGE_BYTES + 64 * 1024:
            raise ValidationError({"photo": [_("No photo, or the photo is larger than 2 MB.")]})
        # Memory only: an upload too big for memory is dropped, never spooled to a temp file.
        request._request.upload_handlers = [MemoryFileUploadHandler(request._request)]
        super().initial(request, *args, **kwargs)

    @extend_schema(
        request=inline_serializer("FaceAIRequest", {
            "photo": serializers.ImageField(),
            "face_ai_consent": serializers.BooleanField(),
        }),
        responses={
            200: inline_serializer("FaceAIResponse", {"version": serializers.CharField(), "read": serializers.DictField()}),
            400: OpenApiResponse(description="No consent, or a missing, unsupported or too large photo."),
            404: OpenApiResponse(description="The AI read is turned off."),
            429: OpenApiResponse(description="The caller used up today's AI reads (face_read daily limit)."),
            502: OpenApiResponse(description="The AI reply did not match the schema; nothing was used."),
        },
    )
    def post(self, request):
        if str(request.data.get("face_ai_consent", "")).lower() not in ("true", "yes", "1", "on"):
            raise ValidationError({"face_ai_consent": [_("Please agree to send this one photo for the AI read.")]})
        photo = request.FILES.get("photo")
        if photo is None:
            raise ValidationError({"photo": [_("No photo, or the photo is larger than 2 MB.")]})
        try:
            result = face_ai.read_face(photo.read(face_ai.MAX_IMAGE_BYTES + 1), photo.content_type, user=request.user)
        except face_ai.FaceAIInputError as exc:
            raise ValidationError({"photo": [str(exc)]})
        except face_ai.FaceAILimitReached:
            return Response({"detail": _("You've used today's AI reads. Please try again tomorrow.")}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except face_ai.FaceAIUnavailable:
            logger.error("FC-3 AI read unavailable: task off, budget used up or provider not built")
            return Response({"detail": _("The AI read is not available right now.")}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as exc:  # noqa: BLE001 - never echo provider text; log only the class name
            logger.warning("FC-3 AI read failed: %s", type(exc).__name__)
            return Response({"detail": _("The AI read could not be used. Nothing was saved.")}, status=status.HTTP_502_BAD_GATEWAY)
        finally:
            photo.close()
        return Response(result)


class ProfileView(APIView):
    """The signed-in user's saved skin profile and the routine regenerated from it."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={
        200: inline_serializer("ProfileResponse", {"profile": serializers.DictField(), "routine": serializers.DictField(allow_null=True)}),
        404: _DETAIL,
    })
    def get(self, request):
        profile = UserSkinProfile.objects.filter(linked_user=request.user).first()
        if profile is None:
            return Response({"detail": _("No skin profile yet. Take the skin quiz first.")}, status=status.HTTP_404_NOT_FOUND)
        if not profile.has_consent:
            # S-11 (decision 5): answers saved before consent are not used until the user agrees.
            # SEC-1: the version of the text to show; me/profile/consent/ stamps only that version.
            return Response({"consent_required": True, "consent_version": DASHBOARD_CONSENT_VERSION, "profile": None, "routine": None,
                             "detail": _("Agree to the use of your saved answers first: POST me/profile/consent/.")})
        result = _regenerate_result(profile)
        return Response({"consent_required": False, "profile": profile_payload(profile),
                         "routine": jsonable(localize(result)) if result else None})

    @extend_schema(request=None, responses={200: inline_serializer(
        "DeleteResponse", {"deleted": serializers.IntegerField(), "fashion_deleted": serializers.IntegerField(),
                           "doctor_deleted": serializers.IntegerField(), "growth_deleted": serializers.IntegerField(),
                           "camera_scans_deleted": serializers.IntegerField(), "shelf_deleted": serializers.IntegerField()})})
    def delete(self, request):
        """S-10 delete-my-data: every skin profile of this user, and (Sprint 4 security H1) the fashion profile and suit. The account stays."""
        profiles = UserSkinProfile.objects.filter(linked_user=request.user)
        count = profiles.count()
        profiles.delete()
        scans = CameraScan.objects.filter(user=request.user).delete()[0]     # DF-1: anonymised or deleted (skin.apps)
        ProductClick.objects.filter(user=request.user).update(user=None)   # P-1: clicks stay as counts, unlinked
        from user.marketing import opt_out
        opt_out(request.user)                      # DF-4 (N-7): no email is kept for marketing after deletion
        from growth.challenge_services import delete_growth_data   # local: growth imports skin views
        from shelf.services import delete_shelf_data                # F1 + F2: My Shelf, no anonymised copy
        return Response({"shelf_deleted": delete_shelf_data(request.user),
                         "deleted": count, "fashion_deleted": delete_fashion_data(request.user),
                         "doctor_deleted": delete_patient_data(request.user), "growth_deleted": delete_growth_data(request.user),
                         "camera_scans_deleted": scans})


class QuizStepView(APIView):
    """
    CAM-1: count that a questionnaire step was shown (privacy-safe drop-off).

    Anonymous and cookie-free: no authentication, so no session and no CSRF.
    Only the step name is read and it must be a known step; nothing about the
    caller is stored. Throttled per IP like every anonymous endpoint.
    """

    authentication_classes = []
    permission_classes = [AllowAny]
    # Only the scoped limit: the global anon limit would cut a normal quiz short.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "quiz_step"

    @extend_schema(
        request=inline_serializer("QuizStep", {"step": serializers.ChoiceField(QuizStepCount.CLIENT_STEPS)}),
        responses={204: None, 400: _DETAIL},
    )
    def post(self, request):
        step = request.data.get("step") if isinstance(request.data, dict) else None
        if not isinstance(step, str) or step not in QuizStepCount.CLIENT_STEPS:
            return Response({"detail": _("Unknown step.")}, status=status.HTTP_400_BAD_REQUEST)
        QuizStepCount.bump(step)  # never raises; a lost count still answers 204
        if step == "1":
            record("quiz_started")      # L-2
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileGoalsView(APIView):
    """SG-1 (decision 5): set the skin goals of the saved profile after the result (body: {"skin_goals": ["even_tone", ...]})."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=inline_serializer("ProfileGoals", {"skin_goals": serializers.ListField(child=serializers.CharField())}),
        responses={200: inline_serializer("ProfileGoalsResponse", {"profile": serializers.DictField(), "routine": serializers.DictField()}),
                   400: _DETAIL, 404: _DETAIL})
    def post(self, request):
        from skin.goals import get_goal_choices

        goals = request.data.get("skin_goals") if isinstance(request.data, dict) else None
        known = {g["key"] for g in get_goal_choices()}
        if not isinstance(goals, list) or len(goals) > len(known) or not all(isinstance(g, str) and g in known for g in goals):
            return Response({"detail": _("skin_goals must be a list of known goal keys.")}, status=status.HTTP_400_BAD_REQUEST)
        from django.db import transaction

        with transaction.atomic():         # review L5: no lost update against a concurrent re-analysis
            profile = UserSkinProfile.objects.select_for_update().filter(linked_user=request.user).first()
            if profile is None or not profile.has_consent or not isinstance(profile.raw_input, dict) or not profile.raw_input:
                return Response({"detail": _("No skin profile yet. Take the skin quiz first.")}, status=status.HTTP_404_NOT_FOUND)
            if profile.red_flag:           # review M2: as on the web, goals wait until a dermatologist has seen a red-flag result
                return Response({"detail": _("Goals are held back until a dermatologist has seen this result.")},
                                status=status.HTTP_409_CONFLICT)
            raw = dict(profile.raw_input)
            raw["skin_goals"] = list(dict.fromkeys(goals))
            profile.raw_input = raw
            profile.save(update_fields=["raw_input", "updated_at"])
        result = _regenerate_result(profile)
        return Response({"profile": profile_payload(profile), "routine": jsonable(localize(result)) if result else None})


class TrendPicksView(APIView):
    """TR-1: this week's trend items that fit the signed-in user's saved skin profile, with the reason and the check."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: inline_serializer("TrendPicks", {"picks": serializers.ListField(child=serializers.DictField())}),
                              404: _DETAIL})
    def get(self, request):
        from skin.trend_views import picks_for, trend_user

        user = trend_user(request.user)
        if user is None:
            return Response({"detail": _("No skin profile yet. Take the skin quiz first.")}, status=status.HTTP_404_NOT_FOUND)
        picks = [{"id": p["item"].pk, "title": p["title"], "why": p["why"], "reason": p["reason"], "verdict": p["verdict"],
                  "verdict_label": p["verdict_label"], "reasons": p["reasons"], "good": p["good"],
                  "go_url": reverse("product_go", args=[p["item"].product_id]) if p["item"].product_id else ""}
                 for p in picks_for(user)]
        return Response({"picks": picks})


class TrendCheckView(APIView):
    """TR-1 "Is this viral product right for me?": body {"item": <trend id>} or {"inci": "<ingredient list>"}."""

    permission_classes = [IsAuthenticated]
    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "trend_check"

    @extend_schema(request=inline_serializer("TrendCheck", {"item": serializers.IntegerField(required=False),
                                                            "inci": serializers.CharField(required=False)}),
                   responses={200: OpenApiTypes.OBJECT, 400: _DETAIL, 404: _DETAIL})
    def post(self, request):
        from skin.models import TrendItem
        from skin.trend_views import check, item_parsed, trend_user
        from skin.ingredients.service import profile_for_text
        from skin.trends import MAX_INCI_CHARS

        user = trend_user(request.user)
        if user is None:
            return Response({"detail": _("No skin profile yet. Take the skin quiz first.")}, status=status.HTTP_404_NOT_FOUND)
        data = request.data if isinstance(request.data, dict) else {}
        item_id, inci = data.get("item"), data.get("inci")
        if isinstance(item_id, int) and not isinstance(item_id, bool):
            item = TrendItem.objects.filter(pk=item_id, active=True).first()
            if item is None:
                return Response({"detail": _("No such trend item.")}, status=status.HTTP_404_NOT_FOUND)
            return Response(check(item_parsed(item), user))
        if isinstance(inci, str) and inci.strip() and len(inci) <= MAX_INCI_CHARS:
            return Response(check(profile_for_text(inci), user))
        return Response({"detail": _("Send a trend item id or an ingredient list of up to 5000 characters.")},
                        status=status.HTTP_400_BAD_REQUEST)


class ProfileConsentView(APIView):
    """
    S-11: agree that answers saved before consent existed may be used. Body: {"consent": true, "consent_version": "..."},
    the version of the dashboard consent text the client showed (SEC-1; me/profile/ names it while consent is missing).
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=inline_serializer("ProfileConsent", {"consent": serializers.BooleanField(),
                                                     "consent_version": serializers.CharField(help_text=_CONSENT_VERSION_HELP)}),
        responses={200: inline_serializer("ProfileConsentResponse", {"updated": serializers.IntegerField()}),
                   400: OpenApiResponse(_CONSENT_REFUSED, description="consent is not true (detail), or consent_version is "
                                                                      "missing or not the current version.")},
    )
    def post(self, request):
        if not isinstance(request.data, dict) or request.data.get("consent") is not True:
            return Response({"detail": _("consent must be true.")}, status=status.HTTP_400_BAD_REQUEST)
        refusal = consent_version_refusal(request.data.get("consent_version"), DASHBOARD_CONSENT_VERSION)
        if refusal:
            return refusal
        return Response({"updated": stamp_consent(request.user)})
