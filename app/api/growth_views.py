"""GR-1 API: share cards (PNG) and the user's referral link."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from growth import services
from growth.models import ReferralCode
from growth.views import card_response


class ShareCardView(APIView):
    """GET a PNG share card: ?kind=skin|suit|capsule&size=wide|square&lang=en|bn&f=<field>&f=... (only ticked fields)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[OpenApiParameter("kind", str), OpenApiParameter("size", str), OpenApiParameter("lang", str),
                               OpenApiParameter("f", str, many=True)],
                   responses={(200, "image/png"): OpenApiTypes.BINARY, 404: None, 429: None})
    def get(self, request):
        return card_response(request._request, request.user)


class ShareOptionsView(APIView):
    """The cards this user can make, the fields each may show (with their values) and the referral link."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: inline_serializer("ShareOptions", {
        "cards": serializers.DictField(), "referral_url": serializers.CharField(), "referral_visits": serializers.IntegerField()})})
    def get(self, request):
        available = services.available(request.user)
        cards = {kind: {"label": str(services.KINDS[kind]),
                        "fields": [{"key": f, "label": str(label), "value": available[kind][f]}
                                   for f, label in services.FIELDS[kind].items() if available[kind].get(f)]}
                 for kind in available}
        return Response({"cards": cards, "referral_url": services.referral_url(request.user),
                         "referral_visits": ReferralCode.for_user(request.user).visits})
