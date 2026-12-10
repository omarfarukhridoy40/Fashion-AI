"""L-2 API: the staff usage report (counts only)."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from metrics.reports import report


class StaffMetricsView(APIView):
    """Staff only: daily event counts (?days=30|90) and the main funnel."""

    permission_classes = [IsAdminUser]

    @extend_schema(parameters=[OpenApiParameter("days", int)], responses={200: OpenApiTypes.OBJECT, 403: None})
    def get(self, request):
        data = report(90 if request.query_params.get("days") == "90" else 30)
        data["since"], data["until"] = data["since"].isoformat(), data["until"].isoformat()
        data["daily"] = [{"day": row["day"].isoformat(), "counts": row["counts"]} for row in data["daily"]]
        response = Response(data)
        response["Cache-Control"] = "private, no-store"
        return response
