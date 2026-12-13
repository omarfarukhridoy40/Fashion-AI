"""
IC-7: the ingredient checker API under /api/v1/ (docs/design/ingredient-checker.md §6). The web pages call the same
functions (skin/checker_views.py). The personal verdict is included only with a token of a user with a saved skin
profile; everything else is open. We judge only what's printed on the label.
"""

from django.utils.cache import patch_vary_headers
from django.utils.translation import gettext as _
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from metrics.models import record
from skin import checker_views
from skin.ingredients import medicine as medicines
from skin.ingredients import service as checker
from skin.ingredients.parse import MAX_INCI_CHARS
from skin.ingredients.suggest import SuggestionForm, save_suggestion, suggestion_allowed

_DETAIL = inline_serializer("IngredientCheckerDetail", {"detail": serializers.CharField()})


FOR_BABY_VALUES = {"true": True, "1": True, "yes": True, "on": True, "false": False, "0": False, "no": False, "off": False}


def api_for_baby(value):
    """
    Review D3: the API's for_baby is a JSON bool, null (false) or one of a closed set of strings (case and spaces ignored).
    -> True / False, or None for anything else (a 400). The web form's box stays lenient (checker_views.for_baby_value).
    """
    if value is None or isinstance(value, bool):
        return bool(value)
    if isinstance(value, str):
        return FOR_BABY_VALUES.get(value.strip().lower())
    return None


def _no_store(response, request=None):
    """IC-8b: no-store for any signed-in request (and the pasted-list check); private, max-age=300 only signed out."""
    signed_in = request is None or request.user.is_authenticated
    response["Cache-Control"] = "no-store" if signed_in else "private, max-age=300"
    # Security review S6: the header depends on who is signed in (session cookie or token), so caches must key on both.
    patch_vary_headers(response, ["Cookie", "Authorization"])
    return response


class ProductSearchView(APIView):
    """Products and BSTI-named creams matching a name (English, Bangla or Banglish); at least 2 characters."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_search"

    @extend_schema(parameters=[OpenApiParameter("q", str, required=True)], responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        q = request.query_params.get("q", "")[:200]
        found = checker.search_products(q)
        if q.strip():
            record("ic_search")             # a count only: never the query
        return _no_store(Response(found), request)


class ProductCheckView(APIView):
    """One product: its facts, the safety check, every ingredient explained, and the personal verdict with a token."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_check"

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 404: _DETAIL})
    def get(self, request, pk):
        product = checker_views.visible_products().filter(pk=pk).first()
        if product is None:
            return Response({"detail": _("No such product.")}, status=status.HTTP_404_NOT_FOUND)
        user = checker_views.user_facts(request.user)
        choice = checker_views.for_baby_choice(request.query_params.get("for"))       # SC-3: ?for=me / ?for=baby
        body = {"product": checker_views.product_info(product),
                **checker_views.product_result(product, user, checker_views.my_avoid_keys(request.user), request.user, choice)}  # F2, SC-1
        if product.category_id == checker.SUNSCREEN_CATEGORY:      # IC-10: null when the size or price isn't known
            body["sunscreen_cost"] = checker_views.sunscreen_cost(product)
        return _no_store(Response(body), request)


class IngredientCheckView(APIView):
    """
    A pasted ingredient list (up to 5000 characters): the safety check, each ingredient explained, the personal verdict.
    "for_baby": true checks it against the EU rules for children under 3 and leaves out the personal verdict; false checks it
    for the user; missing or null decides from baby words on the label (SC-3).
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_check"

    @extend_schema(request=inline_serializer("IngredientCheck", {"inci": serializers.CharField(max_length=MAX_INCI_CHARS),
                                                                 "for_baby": serializers.BooleanField(required=False, allow_null=True, default=None)}),
                   responses={200: OpenApiTypes.OBJECT, 400: _DETAIL})
    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        inci = data.get("inci")
        if not isinstance(inci, str) or not inci.strip() or len(inci) > MAX_INCI_CHARS:
            return Response({"detail": _("Send an ingredient list of up to 5000 characters.")}, status=status.HTTP_400_BAD_REQUEST)
        # IC-8: the children's rules, no personal verdict. SC-3 review M5: missing or null means "decide from the label's words"
        # (stricter only); false is an explicit "me".
        raw = data.get("for_baby")
        for_baby = None if raw is None else api_for_baby(raw)
        if raw is not None and for_baby is None:
            return Response({"detail": _("for_baby must be true or false.")}, status=status.HTTP_400_BAD_REQUEST)
        return _no_store(Response(checker_views.text_result(inci, checker_views.user_facts(request.user), for_baby,
                                                            checker_views.my_avoid_keys(request.user), request.user)))


class IngredientDetailView(APIView):
    """One ingredient: what it does, its functions, the names it is printed as, and its flags with sources."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_search"

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 404: _DETAIL})
    def get(self, request, key):
        info = checker_views.ingredient_info(key)
        if info is None:
            return Response({"detail": _("No such ingredient.")}, status=status.HTTP_404_NOT_FOUND)
        return _no_store(Response(info), request)


class MedicineCheckView(APIView):
    """
    IC-9: one medicine entry (a steroid cream sold in Bangladesh): its facts with their source, what it may do and what to
    know, and the optional red-flag questions (answer them with POST .../red-flags/).
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_check"

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 404: _DETAIL})
    def get(self, request, pk):
        entry = checker_views.visible_medicines().filter(pk=pk).first()
        if entry is None:
            return Response({"detail": _("No such medicine.")}, status=status.HTTP_404_NOT_FOUND)
        body = {"medicine": checker_views.medicine_info(entry), "safety": medicines.describe(entry.generics or []),
                "red_flag_check": medicines.red_flag_questions()}
        return _no_store(Response(body), request)


class MedicineRedFlagView(APIView):
    """
    IC-9: the red-flag check for a rash. Send "ring", "spreading", "came_back" and "face_or_child" as true or false. Any true: "see_doctor"
    with the booking link; all false: "clear". The answers are never stored.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_check"

    @extend_schema(request=inline_serializer("MedicineRedFlags", {key: serializers.BooleanField() for key, _t in medicines.RF_QUESTIONS}),
                   responses={200: OpenApiTypes.OBJECT, 400: _DETAIL, 404: _DETAIL})
    def post(self, request, pk):
        if not checker_views.visible_medicines().filter(pk=pk).exists():
            return Response({"detail": _("No such medicine.")}, status=status.HTTP_404_NOT_FOUND)
        data = request.data if isinstance(request.data, dict) else {}
        answers = {key: checker_views.red_flag_answer(data.get(key)) for key, _text in medicines.RF_QUESTIONS}
        if medicines.red_flag_outcome(answers) is None:
            return Response({"detail": _("Answer all four questions with true or false.")}, status=status.HTTP_400_BAD_REQUEST)
        found = checker_views.red_flag_result(answers)
        if found["booking_url"]:
            found["booking_url"] = request.build_absolute_uri(found["booking_url"])
        return _no_store(Response(found))


class SunscreenListView(APIView):
    """
    IC-10: sunscreens with a known cost per day (one application a day on the face and neck at the tested amount),
    cheapest first, each with its safety level; "personal" is the personal verdict with a token of a user with a skin
    profile, else null. A list, not a suggestion.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_search"

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        user = checker_views.user_facts(request.user)
        texts = checker.sunscreen_page_texts()
        body = {"grams_per_day": str(checker.ss.GRAMS_PER_DAY), "note": texts["intro"], "basis": texts["basis"],
                "sunscreens": checker.sunscreen_list(user), "coach": checker.sunscreen_coach()}
        return _no_store(Response(body), request)


class ProductSuggestView(APIView):
    """Suggest a product we don't have, or (with "product") say what is wrong with one. Signed in; 10 a day."""

    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ic_suggest"

    @extend_schema(request=inline_serializer("ProductSuggest", {
        "name": serializers.CharField(max_length=200), "brand": serializers.CharField(required=False, max_length=120),
        "inci_text": serializers.CharField(required=False, max_length=MAX_INCI_CHARS),
        "note": serializers.CharField(required=False, max_length=500), "product": serializers.IntegerField(required=False)}),
        responses={201: inline_serializer("ProductSuggestDone", {"id": serializers.IntegerField(), "kind": serializers.CharField()}),
                   400: OpenApiTypes.OBJECT})
    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        form = SuggestionForm({k: data.get(k, "") for k in ("brand", "name", "inci_text", "note")})
        if not form.is_valid():
            return Response(form.errors, status=status.HTTP_400_BAD_REQUEST)
        product = data.get("product")
        if product is not None:
            if not isinstance(product, int) or isinstance(product, bool) or not checker_views.visible_products().filter(pk=product).exists():
                return Response({"product": [_("No such product.")]}, status=status.HTTP_400_BAD_REQUEST)
        if not suggestion_allowed(request.user):     # one daily count shared with the web form
            return Response({"detail": _("You have sent a lot of suggestions today. Please try again tomorrow.")},
                            status=status.HTTP_429_TOO_MANY_REQUESTS)
        suggestion = save_suggestion(request.user, form.cleaned_data, product)
        return Response({"id": suggestion.pk, "kind": suggestion.kind}, status=status.HTTP_201_CREATED)
