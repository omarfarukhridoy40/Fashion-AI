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

from django.contrib.auth import authenticate
from django.http import QueryDict
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from skin.camera import CameraDataError, analyse_camera_payload
from skin.models import UserSkinProfile
from skin.views import _persist_skin_profile, _regenerate_result, _run_full_analysis

from .throttles import LoginEmailThrottle
from .serializers import (
    AnalyzeRequestSerializer,
    CameraMeasurementsSerializer,
    TokenRequestSerializer,
    TokenResponseSerializer,
    jsonable,
    profile_payload,
)

_DETAIL = inline_serializer("Detail", {"detail": serializers.CharField()})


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
            return Response({"detail": "Email or password is wrong."}, status=status.HTTP_400_BAD_REQUEST)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})

    @extend_schema(request=None, responses={204: None})
    def delete(self, request):
        # Revoke every token of this user (there is one per user with DRF tokens).
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def _quiz_querydict(data):
    """The validated answers as the QueryDict the web form would post (setlist for lists)."""
    qd = QueryDict("", mutable=True)
    for key, value in data.items():
        if key == "save":
            continue
        if key == "consent":
            qd["consent"] = "yes"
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
        responses={
            200: inline_serializer("AnalyzeResponse", {"result": serializers.DictField(), "saved": serializers.BooleanField()}),
            400: OpenApiResponse(description="Invalid answers or no consent."),
        },
    )
    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = _quiz_querydict(serializer.validated_data)

        result = _run_full_analysis(post)
        if result.get("error"):
            return Response({"detail": result["message"], "missing_fields": result.get("missing_fields", [])},
                            status=status.HTTP_400_BAD_REQUEST)

        saved = False
        if serializer.validated_data["save"] and request.user.is_authenticated:
            saved = _persist_skin_profile(request, result, post=post)
        return Response({"result": jsonable(result), "saved": saved})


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
        return Response(analysis)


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
            return Response({"detail": "No skin profile yet. Take the skin quiz first."}, status=status.HTTP_404_NOT_FOUND)
        result = _regenerate_result(profile)
        return Response({"profile": profile_payload(profile), "routine": jsonable(result) if result else None})

    @extend_schema(request=None, responses={200: inline_serializer("DeleteResponse", {"deleted": serializers.IntegerField()})})
    def delete(self, request):
        """S-10 delete-my-data: every skin profile of this user. The account stays."""
        profiles = UserSkinProfile.objects.filter(linked_user=request.user)
        count = profiles.count()
        profiles.delete()
        return Response({"deleted": count})
