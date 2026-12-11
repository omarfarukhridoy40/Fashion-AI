"""
FA-1 onwards: the Fashion API under /api/v1/fashion/. The web pages call the
same functions (ARCHITECTURE.md §1: a feature isn't done without its endpoint).
"""

from collections.abc import Mapping

from django.urls import reverse
from django.utils.translation import gettext as _
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from fashion import labels, logic, services, shoe_services, shoes, suit, suit_services
from fashion.forms import FashionProfileForm
from fashion.models import FashionProfile, SuitDesign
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

    @extend_schema(request=None, responses={200: inline_serializer("FashionDeleteResponse", {"deleted": serializers.IntegerField()})})
    def delete(self, request):
        """Delete-my-data for fashion: the style profile and the saved suit design. The account stays."""
        return Response({"deleted": services.delete_fashion_data(request.user)})


PLANNER_RESPONSE = inline_serializer("FashionPlannerResponse", {
    "season": serializers.CharField(), "season_label": serializers.CharField(), "season_months": serializers.CharField(),
    "current_season": serializers.CharField(), "budget": serializers.CharField(),
    "next_items": serializers.ListField(child=serializers.DictField()), "capsule": serializers.ListField(child=serializers.DictField()),
})
SEASON_PARAMETER = OpenApiParameter("season", str, enum=list(logic.SEASONS), required=False,
                                    description="Default: the current season in Dhaka.")


class FashionPlannerView(APIView):
    """FA-9: the Needs Planner. GET the season's capsule and next items; POST {"owned": {item_key: count}}."""

    permission_classes = [IsAuthenticated]

    def _season(self, request):
        season = request.query_params.get("season")
        return season if season in logic.SEASONS else services.current_season()

    @extend_schema(parameters=[SEASON_PARAMETER],
                   responses={200: PLANNER_RESPONSE, 404: OpenApiResponse(description="No style profile yet.")})
    def get(self, request):
        profile = FashionProfile.objects.filter(user=request.user).first()
        if profile is None:
            return Response({"detail": _("No style profile yet.")}, status=status.HTTP_404_NOT_FOUND)
        return Response(services.planner(profile, self._season(request)))

    @extend_schema(parameters=[SEASON_PARAMETER],
                   request=inline_serializer("FashionOwnedRequest", {"owned": serializers.DictField(child=serializers.IntegerField())}),
                   responses={200: PLANNER_RESPONSE, 400: OpenApiResponse(description="Unknown item or bad count."),
                              404: OpenApiResponse(description="No style profile yet.")})
    def post(self, request):
        profile = FashionProfile.objects.filter(user=request.user).first()
        if profile is None:
            return Response({"detail": _("No style profile yet.")}, status=status.HTTP_404_NOT_FOUND)
        owned = request.data.get("owned") if isinstance(request.data, Mapping) else None
        if not isinstance(owned, Mapping) or len(owned) > 200:
            return Response({"errors": {"owned": _("Send an object of item keys and counts.")}}, status=status.HTTP_400_BAD_REQUEST)
        errors = services.save_owned(profile, dict(owned))
        if errors:
            return Response({"errors": {key: _("Unknown item.") if code == "unknown" else _("Use a whole number from 0 to 20.")
                                        for key, code in errors.items()}}, status=status.HTTP_400_BAD_REQUEST)
        return Response(services.planner(profile, self._season(request)))


SUIT_RESPONSE = inline_serializer("FashionSuitStudio", {
    "options": serializers.DictField(), "colours": serializers.ListField(child=serializers.DictField()),
    "fabrics": serializers.ListField(child=serializers.DictField()), "occasions": serializers.ListField(child=serializers.DictField()),
    "measurements": serializers.ListField(child=serializers.DictField()), "suggestion": serializers.DictField(),
    "guidance": serializers.ListField(child=serializers.DictField()), "saved": serializers.DictField(allow_null=True),
})
SUIT_SAVED = inline_serializer("FashionSuitDesign", {"design": serializers.DictField(), "tailor_sheet": serializers.DictField()})
SUIT_REQUEST = inline_serializer("FashionSuitRequest", {
    **{group: serializers.CharField() for group in suit.GROUPS},
    "colour": serializers.CharField(), "fabric": serializers.CharField(), "occasion": serializers.CharField(required=False),
    "measure_unit": serializers.ChoiceField(choices=list(logic.UNITS), required=False),
    "m_height": serializers.FloatField(required=False, help_text="Any tailor measurement as m_<key>, in measure_unit (weight in kg)."),
})


class FashionSuitView(APIView):
    """FA-10: the Suit Studio. GET options, the suggestion and the saved design; PUT a design (same form as the web page)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[OpenApiParameter("occasion", str, required=False, description="Suggest for this occasion.")],
                   responses={200: SUIT_RESPONSE})
    def get(self, request):
        occasion = request.query_params.get("occasion")
        if occasion not in suit_services.content()["rules"]["occasion"]:
            occasion = None
        return Response(suit_services.studio_payload(request.user, occasion))

    @extend_schema(request=SUIT_REQUEST, responses={200: SUIT_SAVED, 400: OpenApiResponse(description="Invalid choices.")})
    def put(self, request):
        if not isinstance(request.data, Mapping):
            return Response({"errors": {"__all__": [{"message": _("Send a JSON object."), "code": "invalid"}]}},
                            status=status.HTTP_400_BAD_REQUEST)
        form = suit_services.build_form(request.user, data=request.data)
        if not form.is_valid():
            return Response({"errors": form.errors.get_json_data()}, status=status.HTTP_400_BAD_REQUEST)
        return Response(suit_services.design_payload(suit_services.save(request.user, form.cleaned_data)))


class FashionSuitSheetView(APIView):
    """FA-10: the tailor sheet of the saved design, in English and Bangla."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: SUIT_SAVED, 404: OpenApiResponse(description="No suit design yet.")})
    def get(self, request):
        design = SuitDesign.objects.filter(user=request.user).first()
        if design is None:
            return Response({"detail": _("No suit design yet.")}, status=status.HTTP_404_NOT_FOUND)
        return Response(suit_services.design_payload(design))


SHOES_RESPONSE = inline_serializer("FashionShoesGuide", {
    "gender": serializers.CharField(), "budget": serializers.CharField(), "season": serializers.CharField(), "kind": serializers.CharField(),
    "outfits": serializers.ListField(child=serializers.DictField()), "first_buys": serializers.DictField(),
    "rules": serializers.ListField(child=serializers.CharField()),
})


class FashionShoesView(APIView):
    """FA-11: the shoes guide. Defaults come from the style profile (optional); query parameters override them."""

    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[
        OpenApiParameter("gender", str, enum=list(shoe_services.GENDERS), required=False),
        OpenApiParameter("budget", str, enum=list(logic.BUDGETS), required=False),
        OpenApiParameter("season", str, enum=list(logic.SEASONS), required=False, description="Default: the current season in Dhaka."),
        OpenApiParameter("kind", str, enum=list(shoes.KINDS), required=False, description="Default: formal and casual."),
    ], responses={200: SHOES_RESPONSE, 400: OpenApiResponse(description="A parameter has a value outside its allowed set.")})
    def get(self, request):
        bad = shoe_services.invalid(request.query_params)
        if bad:
            return Response({"errors": {name: _("Choose one of: %(choices)s.") % {"choices": ", ".join(shoe_services.ALLOWED[name])}
                                        for name in bad}}, status=status.HTTP_400_BAD_REQUEST)
        profile = FashionProfile.objects.filter(user=request.user).first()
        return Response(shoe_services.guide(profile, shoe_services.options(profile, request.query_params)))
