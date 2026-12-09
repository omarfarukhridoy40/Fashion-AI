"""
FA-1 onwards: the Fashion API under /api/v1/fashion/. The web pages call the
same functions (ARCHITECTURE.md §1: a feature isn't done without its endpoint).
"""

from django.urls import reverse
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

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
