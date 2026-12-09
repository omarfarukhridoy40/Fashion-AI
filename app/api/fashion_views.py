"""
FA-1 onwards: the Fashion API under /api/v1/fashion/. The web pages call the
same functions (ARCHITECTURE.md §1: a feature isn't done without its endpoint).
"""

from collections.abc import Mapping

from django.urls import reverse
from django.utils.translation import gettext as _
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from fashion import labels, logic, services
from fashion.forms import FashionProfileForm
from fashion.models import FashionProfile
from fashion.sections import sections


class FashionIndexView(APIView):
    """The Fashion sections and whether each is live, with its API URL when it is."""

    permission_classes = [AllowAny]

    @extend_schema(responses=inline_serializer("FashionIndex", {"sections": serializers.ListField(child=inline_serializer("FashionSection", {
        "key": serializers.CharField(), "title": serializers.CharField(), "text": serializers.CharField(),
        "live": serializers.BooleanField(), "api": serializers.CharField(allow_null=True)}))}))
    def get(self, request):
        items = []
        for section in sections():
            items.append({
                "key": section["key"],
                "title": str(section["title"]),
                "text": str(section["text"]),
                "live": section["live"],
                "api": reverse(section["api"]) if section["api"] else None,
            })
        return Response({"sections": items})


def _choice(mapping, **kwargs):
    return serializers.ChoiceField(list(mapping), **kwargs)


def _measurement():
    return serializers.FloatField(required=False, allow_null=True)


PROFILE_REQUEST = inline_serializer("FashionProfileRequest", {
    "gender": _choice(labels.GENDER), "persona": _choice(labels.PERSONA),
    "occasions": serializers.ListField(child=_choice(labels.OCCASION), required=False),
    "budget": _choice(labels.BUDGET), "modesty": _choice(labels.MODESTY), "city": _choice(labels.CITY),
    "shape_method": _choice(labels.SHAPE_METHOD), "measure_unit": _choice(labels.UNIT),
    "bust": _measurement(), "chest": _measurement(), "waist": _measurement(), "high_hip": _measurement(), "hip": _measurement(),
    "shoulder": _measurement(), "picked_shape": serializers.ChoiceField([key for g in logic.GENDERS for key in logic.PICKER[g]], required=False),
    "skin_depth": _choice(labels.DEPTH), "cloth_test": _choice(labels.CLOTH_TEST), "metal_test": _choice(labels.METAL_TEST),
    "consent": serializers.BooleanField(help_text="Must be true: the user agrees to store the profile and measurements."),
})
PROFILE_RESPONSE = inline_serializer("FashionProfileResponse", {"profile": serializers.DictField(), "result": serializers.DictField()})


class FashionProfileView(APIView):
    """FA-2: the signed-in user's style profile (body shape, colour palette)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: PROFILE_RESPONSE, 404: OpenApiResponse(description="No style profile yet.")})
    def get(self, request):
        profile = FashionProfile.objects.filter(user=request.user).first()
        if profile is None:
            return Response({"detail": _("No style profile yet.")}, status=status.HTTP_404_NOT_FOUND)
        return Response(services.profile_payload(profile))

    @extend_schema(request=PROFILE_REQUEST, responses={200: PROFILE_RESPONSE, 400: OpenApiResponse(description="Invalid answers.")})
    def put(self, request):
        if not isinstance(request.data, Mapping):
            return Response({"errors": {"__all__": [{"message": _("Send a JSON object."), "code": "invalid"}]}},
                            status=status.HTTP_400_BAD_REQUEST)
        form = FashionProfileForm(data=request.data)
        if not form.is_valid():
            return Response({"errors": form.errors.get_json_data()}, status=status.HTTP_400_BAD_REQUEST)
        return Response(services.profile_payload(services.save_profile(request.user, form.cleaned_data)))
