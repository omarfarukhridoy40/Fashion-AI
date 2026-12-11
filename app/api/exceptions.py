"""
API error answers.

HD-4 (Sprint 7): DRF 3.18 reads request.body itself, so Django's DATA_UPLOAD_MAX_MEMORY_SIZE refuses a large JSON body
(RequestDataTooBig) before LimitedJSONParser runs. Without this, the client got Django's HTML 400 page instead of the
API's JSON 413.
"""

from django.core.exceptions import RequestDataTooBig
from rest_framework import status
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
    if response is not None and isinstance(response.data, dict) and "detail" in response.data and "code" not in response.data:
        detail = response.data["detail"]
        response.data["code"] = getattr(detail, "code", None) or getattr(exc, "default_code", "error")
    return response
