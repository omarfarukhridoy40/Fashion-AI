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
        return Response({"detail": RequestTooLarge.default_detail}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
    return drf_exception_handler(exc, context)
