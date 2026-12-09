"""
Sprint 5: the Doctor API under /api/v1/. Patients browse verified doctors and
their open slots; a doctor manages their own slots. The web pages call the same
services (ARCHITECTURE.md §1).
"""

from django.http import Http404
from django.utils.dateparse import parse_datetime
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from doctor import db_access, rules, services


class DoctorSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    fee_bdt = serializers.IntegerField()
    languages = serializers.ListField(child=serializers.CharField())
    languages_text = serializers.CharField()
    about = serializers.CharField()


class SlotSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    starts_at = serializers.DateTimeField()
    minutes = serializers.IntegerField()
    local = serializers.CharField()


DOCTOR = DoctorSerializer
SLOT = SlotSerializer


def own_doctor(request):
    """The requesting user's Doctor row; 404 for everyone else (the doctor area doesn't exist for them)."""
    doctor = db_access.doctor_for(request.user)
    if doctor is None:
        raise Http404
    return doctor


class DoctorListView(APIView):
    """Verified doctors patients can book."""

    permission_classes = [AllowAny]

    @extend_schema(responses=inline_serializer("DoctorList", {"doctors": serializers.ListField(child=DOCTOR())}))
    def get(self, request):
        return Response({"doctors": [services.doctor_card(d) for d in db_access.listed_doctors()]})


class DoctorSlotsView(APIView):
    """One verified doctor and their open slots."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: inline_serializer("DoctorWithSlots", {"doctor": DOCTOR(), "slots": serializers.ListField(child=SLOT())}),
                              404: OpenApiResponse(description="No such verified doctor.")})
    def get(self, request, pk):
        doctor = db_access.listed_doctor(pk)
        if doctor is None:
            raise Http404
        return Response({"doctor": services.doctor_card(doctor), "slots": [services.slot_card(s) for s in db_access.open_slots(doctor)]})


SLOT_REQUEST = inline_serializer("DoctorSlotRequest", {
    "starts_at": serializers.DateTimeField(help_text="ISO 8601 with a time zone, e.g. 2026-12-20T18:00:00+06:00."),
    "minutes": serializers.ChoiceField(list(rules.SLOT_MINUTES))})


class DoctorMeView(APIView):
    """The signed-in doctor's own profile, verification state and upcoming slots. 404 for non-doctors."""

    @extend_schema(responses={200: inline_serializer("DoctorMe", {"doctor": DOCTOR(), "verified": serializers.BooleanField(),
                                                                  "bmdc_number": serializers.CharField(), "slots": serializers.ListField(child=SLOT())}),
                              404: OpenApiResponse(description="You are not a doctor.")})
    def get(self, request):
        doctor = own_doctor(request)
        return Response({"doctor": services.doctor_card(doctor), "verified": doctor.verified, "bmdc_number": doctor.bmdc_number,
                         "slots": [services.slot_card(s) for s in db_access.upcoming_slots(doctor)]})


class DoctorSlotCreateView(APIView):
    """Open a slot (doctor only)."""

    @extend_schema(request=SLOT_REQUEST, responses={201: SLOT(), 400: OpenApiResponse(description="{'errors': {...}}"),
                                                    404: OpenApiResponse(description="You are not a doctor.")})
    def post(self, request):
        doctor = own_doctor(request)
        data = request.data if isinstance(request.data, dict) else {}
        try:     # DR-1 review H1: parse_datetime raises ValueError on well-formed but impossible dates
            starts_at = parse_datetime(str(data.get("starts_at", ""))) if data.get("starts_at") else None
        except ValueError:
            starts_at = None
        minutes = data.get("minutes")
        minutes = minutes if isinstance(minutes, int) and not isinstance(minutes, bool) else 0
        if starts_at is None or starts_at.tzinfo is None:
            return Response({"errors": {"starts_at": ["An ISO 8601 time with a time zone is required."]}}, status=status.HTTP_400_BAD_REQUEST)
        slot, errors = services.add_slot(doctor, starts_at.replace(second=0, microsecond=0), minutes)
        if errors:
            return Response({"errors": {"slot": [services.slot_error_text(code) for code in errors], "codes": errors}},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(services.slot_card(slot), status=status.HTTP_201_CREATED)


class DoctorSlotView(APIView):
    """Remove one of your own future slots (doctor only)."""

    @extend_schema(request=None, responses={204: None, 404: OpenApiResponse(description="Not your slot, past, or not found.")})
    def delete(self, request, slot_id):
        doctor = own_doctor(request)
        if not services.delete_slot(doctor, slot_id):
            raise Http404
        return Response(status=status.HTTP_204_NO_CONTENT)
