"""
API error answers.

HD-4 (Sprint 7): DRF 3.18 reads request.body itself, so Django's DATA_UPLOAD_MAX_MEMORY_SIZE refuses a large JSON body
(RequestDataTooBig) before LimitedJSONParser runs. Without this, the client got Django's HTML 400 page instead of the
API's JSON 413.
"""

from django.core.exceptions import RequestDataTooBig
from rest_framework import status
from rest_framework.renderers import JSONRenderer as BaseJSONRenderer
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from .parsers import RequestTooLarge


def api_exception_handler(exc, context):
    if isinstance(exc, RequestDataTooBig):
        return Response({"detail": RequestTooLarge.default_detail, "code": RequestTooLarge.default_code},
                        status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
    response = drf_exception_handler(exc, context)
    # HD-5: every error with a "detail" also says which error it is, in a stable machine word ("not_authenticated",
    # "throttled", ...), the same as core.errors gives for unknown addresses and crashes. Field errors keep DRF's shape.
    # HD-5 review L6: only a single message; a serializer field that happens to be called "detail" keeps DRF's shape.
    if response is not None and isinstance(response.data, dict) and isinstance(response.data.get("detail"), str) \
            and "code" not in response.data:
        detail = response.data["detail"]
        response.data["code"] = getattr(detail, "code", None) or getattr(exc, "default_code", "error")
    return response


STATUS_CODES = {400: "invalid", 401: "not_authenticated", 403: "permission_denied", 404: "not_found", 409: "conflict",
                413: "too_large", 429: "throttled", 500: "server_error", 502: "bad_gateway", 503: "unavailable"}


class JSONRenderer(BaseJSONRenderer):
    """
    HD-5 review L6: the views' own error answers ({"detail": "..."} written by hand) get the same stable "code" as the
    exception handler gives, chosen by status. Answers that already have a code, and field errors, are left as they are.
    """

    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = (renderer_context or {}).get("response")
        if response is not None and response.status_code >= 400 and isinstance(data, dict) \
                and isinstance(data.get("detail"), str) and "code" not in data:
            data = {**data, "code": STATUS_CODES.get(response.status_code, "error")}
        return super().render(data, accepted_media_type, renderer_context)
