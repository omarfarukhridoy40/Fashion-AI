"""GR-1 API: share cards (PNG) and the user's referral link. GR-2: the Glow Challenge."""

from django.http import Http404
from django.urls import reverse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import BaseRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from api.exceptions import JSONRenderer
from growth import challenge_services, seo, services
from growth.models import GlowPhoto, ReferralCode
from growth.occasions import OCCASIONS
from growth.views import card_response, photo_response
from skin.throttles import AnonymousSaveThrottle


class PNGRenderer(BaseRenderer):
    """GR-1 review M2: lets clients that send Accept: image/png (image loaders) through content negotiation."""

    media_type = "image/png"
    format = "png"
    charset = None
    render_style = "binary"

    def render(self, data, accepted_media_type=None, renderer_context=None):
        return data if isinstance(data, bytes) else b""


class ShareCardView(APIView):
    """GET a PNG share card: ?kind=skin|suit|capsule&size=wide|square&lang=en|bn&f=<field>&f=... (only ticked fields)."""

    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer, PNGRenderer]

    @extend_schema(parameters=[OpenApiParameter("kind", str), OpenApiParameter("size", str), OpenApiParameter("lang", str),
                               OpenApiParameter("f", str, many=True)],
                   responses={(200, "image/png"): OpenApiTypes.BINARY, 404: None, 429: None})
    def get(self, request):
        return card_response(request.query_params, request.user, self.throttle_ident(request))

    def throttle_ident(self, request):
        return AnonymousSaveThrottle().get_ident(request)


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


# --- GR-2: 28-Day Glow Challenge ---------------------------------------------------------------------------------

CHALLENGE_ACTIONS = ["start", "done", "checkin", "photo_consent"]


def _challenge_payload(item):
    if item is None:
        return {"challenge": None}
    data = challenge_services.state(item)
    data["started_on"] = data["started_on"].isoformat()
    data["checkins"] = {str(k): v for k, v in data["checkins"].items()}
    for photo in data["photos"]:
        photo["url"] = reverse("api_challenge_photo", args=[photo["id"]])
    return {"challenge": data}


class ChallengeView(APIView):
    """GET the user's challenge; POST {"action": "start" | "done" | "checkin" | "photo_consent", "checkpoint", "change", "agree"}."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        return Response(_challenge_payload(challenge_services.get(request.user)))

    @extend_schema(request=inline_serializer("ChallengeAction", {
        "action": serializers.ChoiceField(CHALLENGE_ACTIONS),
        "checkpoint": serializers.IntegerField(required=False), "change": serializers.CharField(required=False),
        "agree": serializers.BooleanField(required=False)}), responses={200: OpenApiTypes.OBJECT, 400: OpenApiTypes.OBJECT})
    def post(self, request):
        action, item = request.data.get("action"), challenge_services.get(request.user)
        if action == "start":
            if item is not None and request.data.get("confirm") is not True:
                return Response({"error": "confirm_restart"}, status=400)     # healthcare review 6
            try:
                item = challenge_services.start(request.user)
            except challenge_services.StartRefused:
                return Response({"error": "see_doctor"}, status=400)           # healthcare review 3
        elif item is None or action not in ("done", "checkin", "photo_consent"):
            return Response({"error": "no_challenge" if item is None else "action"}, status=400)
        elif action == "done":
            if not challenge_services.mark_done(item):
                return Response({"error": "over"}, status=400)
        elif action == "checkin":
            checkpoint = request.data.get("checkpoint")
            error = challenge_services.check_in(item, checkpoint if type(checkpoint) is int else 0, str(request.data.get("change", "")))
            if error:
                return Response({"error": error}, status=400)
        elif isinstance(request.data.get("agree"), bool):
            challenge_services.set_photo_consent(item, request.data.get("agree"))
        else:
            return Response({"error": "agree"}, status=400)
        return Response(_challenge_payload(item))


class ChallengePhotosView(APIView):
    """POST multipart {kind: before|after, photo}: needs the photo consent first."""

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]

    @extend_schema(request={"multipart/form-data": inline_serializer("ChallengePhoto", {
        "kind": serializers.ChoiceField(["before", "after"]), "photo": serializers.ImageField()})},
        responses={201: OpenApiTypes.OBJECT, 400: OpenApiTypes.OBJECT})
    def post(self, request):
        if challenge_services.too_large(request):
            return Response({"error": "photo_size"}, status=413)
        item = challenge_services.get(request.user)
        if item is None:
            return Response({"error": "no_challenge"}, status=400)
        upload = request.FILES.get("photo")
        error = challenge_services.add_photo(item, request.data.get("kind", ""), upload) if upload else "photo_type"
        if error:
            return Response({"error": error}, status=400)
        return Response(_challenge_payload(item), status=201)


class JPEGRenderer(PNGRenderer):
    """Django review H1: image clients (Accept: image/jpeg or image/*) pass content negotiation."""

    media_type = "image/jpeg"
    format = "jpg"


class ChallengePhotoView(APIView):
    """GET the user's own photo (JPEG); DELETE it."""

    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer, JPEGRenderer]

    @extend_schema(responses={(200, "image/jpeg"): OpenApiTypes.BINARY, 404: None})
    def get(self, request, pk):
        return photo_response(request.user, pk)

    @extend_schema(responses={204: None, 404: None})
    def delete(self, request, pk):
        deleted, _ = GlowPhoto.objects.filter(pk=pk, challenge__user=request.user).delete()
        return Response(status=204 if deleted else 404)


# --- GR-3: occasion pages ----------------------------------------------------------------------------------------

class OccasionListView(APIView):
    """The occasion pages (?lang=en|bn): slug, title, description and the web URL."""

    permission_classes = []
    authentication_classes = []

    @extend_schema(operation_id="occasions_list", parameters=[OpenApiParameter("lang", str)], responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        lang = request.query_params.get("lang") if request.query_params.get("lang") in seo.LANGS else "en"
        return Response({"occasions": [{k: seo.page_payload(slug, lang)[k] for k in ("slug", "title", "description", "url")}
                                       for slug in OCCASIONS]})


class OccasionDetailView(APIView):
    """One occasion page's content (?lang=en|bn), with links into the Skin, Fashion and Suit tools."""

    permission_classes = []
    authentication_classes = []

    @extend_schema(parameters=[OpenApiParameter("lang", str)], responses={200: OpenApiTypes.OBJECT, 404: None})
    def get(self, request, slug):
        if slug not in OCCASIONS:
            raise Http404
        lang = request.query_params.get("lang") if request.query_params.get("lang") in seo.LANGS else "en"
        return Response(seo.page_payload(slug, lang))
