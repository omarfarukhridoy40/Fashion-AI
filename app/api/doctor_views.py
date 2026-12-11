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

from .throttles import WriteScopedThrottle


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

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "doctor_write"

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


# ── DR-2 booking ──────────────────────────────────────────────────────────

class BookingSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    status = serializers.ChoiceField(list(rules.STATUSES))
    status_text = serializers.CharField()
    doctor = inline_serializer("BookingDoctor", {"id": serializers.IntegerField(), "name": serializers.CharField()})
    starts_at = serializers.DateTimeField()
    local = serializers.CharField()
    minutes = serializers.IntegerField()
    fee_bdt = serializers.IntegerField()
    can_cancel = serializers.BooleanField()
    can_reschedule = serializers.BooleanField()
    details_visible = serializers.BooleanField()
    reason = serializers.CharField()
    shared_result = serializers.JSONField(allow_null=True)
    photos = serializers.ListField(child=inline_serializer("BookingPhoto", {"id": serializers.IntegerField(), "url": serializers.CharField()}))
    payment = inline_serializer("BookingPayment", {
        "bkash_number": serializers.CharField(), "txid": serializers.CharField(), "submitted_at": serializers.DateTimeField(allow_null=True),
        "confirmed_at": serializers.DateTimeField(allow_null=True), "pay_by": serializers.CharField(allow_null=True),
        "can_submit": serializers.BooleanField()}, required=False, help_text="Patient view only.")
    video_link = serializers.CharField(help_text="DR-4: the call link, once confirmed.")
    consultation = inline_serializer("BookingConsultation", {
        "notes": serializers.CharField(), "recommendations": serializers.CharField(),
        "follow_up_on": serializers.DateField(allow_null=True), "updated_at": serializers.DateTimeField()}, allow_null=True)
    can_write_notes = serializers.BooleanField(help_text="Doctor view: notes can be written now.")


def _errors(codes, status_code=status.HTTP_400_BAD_REQUEST):
    return Response({"errors": {"booking": [services.booking_error_text(c) for c in codes], "codes": codes}}, status=status_code)


def _too_large(request):
    from django.conf import settings

    try:
        return int(request.META.get("CONTENT_LENGTH") or 0) > settings.MAX_BOOKING_UPLOAD_BYTES
    except ValueError:
        return True


def _own_booking(request, pk):
    booking = db_access.patient_booking(request.user, pk)
    if booking is None:
        raise Http404
    return booking


BOOK_REQUEST = inline_serializer("BookingRequest", {
    "doctor_id": serializers.IntegerField(), "slot_id": serializers.IntegerField(),
    "reason": serializers.CharField(required=False, allow_blank=True),
    "share_result": serializers.BooleanField(required=False, help_text="Share your saved, consented skin result with the doctor."),
    "consent": serializers.BooleanField(help_text="Must be true: the doctor may see what you share; it is kept until you delete it.")})


class BookingListView(APIView):
    """Your consultation bookings (GET), or book an open slot (POST). Add photos with POST bookings/<id>/photos/."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "booking"

    @extend_schema(operation_id="bookings_list", responses=inline_serializer("BookingList", {"bookings": BookingSerializer(many=True)}))
    def get(self, request):
        return Response({"bookings": [services.booking_card(b) for b in db_access.patient_bookings(request.user)]})

    @extend_schema(request=BOOK_REQUEST, responses={201: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}"),
                                                    404: OpenApiResponse(description="No such verified doctor.")})
    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        try:
            doctor_id, slot_id = int(data.get("doctor_id")), int(data.get("slot_id"))
        except (TypeError, ValueError):
            return Response({"errors": {"slot_id": ["doctor_id and slot_id are required integers."]}}, status=status.HTTP_400_BAD_REQUEST)
        doctor = db_access.listed_doctor(doctor_id)
        if doctor is None:
            raise Http404
        reason = data.get("reason") if isinstance(data.get("reason"), str) else ""
        booking, errors = services.create_booking(request.user, doctor, slot_id, reason=reason, share_result=data.get("share_result") is True,
                                                  consent=data.get("consent") is True)
        if errors:
            return _errors(errors)
        return Response(services.booking_card(booking), status=status.HTTP_201_CREATED)


class BookingDetailView(APIView):
    """One of your bookings."""

    @extend_schema(responses={200: BookingSerializer, 404: OpenApiResponse(description="Not your booking.")})
    def get(self, request, pk):
        return Response(services.booking_card(_own_booking(request, pk)))


class BookingCancelView(APIView):
    """Cancel one of your active, future bookings."""

    @extend_schema(request=None, responses={200: BookingSerializer, 400: OpenApiResponse(description="Can't be cancelled now.")})
    def post(self, request, pk):
        booking = _own_booking(request, pk)
        if not services.cancel_booking(booking, by="patient"):
            return _errors(["not_allowed"])
        return Response(services.booking_card(_own_booking(request, pk)))


class BookingRescheduleView(APIView):
    """Move one of your active, future bookings to another open slot of the same doctor."""

    @extend_schema(request=inline_serializer("RescheduleRequest", {"slot_id": serializers.IntegerField()}),
                   responses={200: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        booking = _own_booking(request, pk)
        data = request.data if isinstance(request.data, dict) else {}
        try:
            slot_id = int(data.get("slot_id"))
        except (TypeError, ValueError):
            return Response({"errors": {"slot_id": ["slot_id is a required integer."]}}, status=status.HTTP_400_BAD_REQUEST)
        errors = services.reschedule_booking(booking, slot_id)
        if errors:
            return _errors(errors)
        return Response(services.booking_card(_own_booking(request, pk)))


class BookingPhotosView(APIView):
    """Attach photos (multipart, field `photos`, up to 3 per booking) to one of your active bookings."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "photo"

    from rest_framework.parsers import MultiPartParser
    parser_classes = [MultiPartParser]

    PHOTOS_SCHEMA = {"type": "object", "properties": {"photos": {"type": "array", "items": {"type": "string", "format": "binary"}}}}

    @extend_schema(request={"multipart/form-data": PHOTOS_SCHEMA},
                   responses={200: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        if _too_large(request):        # security review M2: refused before the body is parsed
            return Response({"errors": {"booking": [services.booking_error_text("photo_size")], "codes": ["photo_size"]}},
                            status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        booking = _own_booking(request, pk)
        errors = services.add_photos(booking, request.FILES.getlist("photos"))
        if errors:
            return _errors(errors)
        return Response(services.booking_card(_own_booking(request, pk)))


class BookingPhotoView(APIView):
    """A booking photo (JPEG): for the patient, or the booking's doctor once confirmed."""

    @extend_schema(responses={(200, "image/jpeg"): OpenApiResponse(description="The photo."), 404: OpenApiResponse(description="Not found.")})
    def get(self, request, pk, photo_id):
        from doctor.views import photo_response
        return photo_response(request.user, pk, photo_id)


class DoctorBookingListView(APIView):
    """The signed-in doctor's bookings. Patient details show once a booking is confirmed."""

    @extend_schema(operation_id="doctor_bookings_list",
                   responses={200: inline_serializer("DoctorBookingList", {"bookings": BookingSerializer(many=True)}),
                              404: OpenApiResponse(description="You are not a doctor.")})
    def get(self, request):
        doctor = own_doctor(request)
        return Response({"bookings": [services.booking_card(b, for_doctor=True) for b in db_access.doctor_bookings(doctor)]})


def own_doctor_booking(request, pk):
    booking = db_access.doctor_booking(own_doctor(request), pk)
    if booking is None:
        raise Http404
    return booking


class DoctorBookingDetailView(APIView):
    """One of the signed-in doctor's bookings."""

    @extend_schema(responses={200: BookingSerializer, 404: OpenApiResponse(description="Not your booking, or not a doctor.")})
    def get(self, request, pk):
        return Response(services.booking_card(own_doctor_booking(request, pk), for_doctor=True))


class DoctorBookingCancelView(APIView):
    """The doctor cancels one of their active, future bookings; the patient is emailed."""

    @extend_schema(request=None, responses={200: BookingSerializer, 400: OpenApiResponse(description="Can't be cancelled now.")})
    def post(self, request, pk):
        booking = own_doctor_booking(request, pk)
        if not services.cancel_booking(booking, by="doctor"):
            return _errors(["not_allowed"])
        return Response(services.booking_card(own_doctor_booking(request, pk), for_doctor=True))


# ── DR-3 payment ──────────────────────────────────────────────────────────

class BookingPaymentView(APIView):
    """Enter (or correct, before the owner confirms) the bKash transaction ID for one of your bookings."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "payment"

    @extend_schema(request=inline_serializer("PaymentRequest", {"txid": serializers.CharField(help_text="The 10-character bKash TrxID.")}),
                   responses={200: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        booking = _own_booking(request, pk)
        data = request.data if isinstance(request.data, dict) else {}
        txid = data.get("txid") if isinstance(data.get("txid"), str) else ""
        errors = services.submit_payment(booking, txid)
        if errors:
            return Response({"errors": {"txid": [services.payment_error_text(c) for c in errors], "codes": errors}},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(services.booking_card(_own_booking(request, pk)))


# ── DR-4 consultation ─────────────────────────────────────────────────────

class ConsultationListSerializer(serializers.Serializer):
    booking_id = serializers.IntegerField()
    doctor = inline_serializer("ConsultationDoctor", {"id": serializers.IntegerField(), "name": serializers.CharField()})
    local = serializers.CharField()
    notes = serializers.CharField()
    recommendations = serializers.CharField()
    follow_up_on = serializers.DateField(allow_null=True)
    updated_at = serializers.DateTimeField()


def _consultation_errors(codes):
    return Response({"errors": {"consultation": [services.consultation_error_text(c) for c in codes], "codes": codes}},
                    status=status.HTTP_400_BAD_REQUEST)


class MyConsultationsView(APIView):
    """DR-4: the signed-in patient's doctor notes and recommendations, newest first."""

    @extend_schema(responses={200: inline_serializer("MyConsultations", {"consultations": ConsultationListSerializer(many=True)})})
    def get(self, request):
        return Response({"consultations": [services.consultation_list_card(n) for n in db_access.patient_consultations(request.user)]})


class DoctorBookingVideoView(APIView):
    """DR-4 / S8-5: the doctor sets the Google Meet link for one booking (empty: their default link, or none yet)."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "doctor_write"

    @extend_schema(request=inline_serializer("VideoLinkRequest", {"video_link": serializers.CharField(allow_blank=True)}),
                   responses={200: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        booking = own_doctor_booking(request, pk)
        data = request.data if isinstance(request.data, dict) else {}
        url = data.get("video_link") if isinstance(data.get("video_link"), str) else ""
        errors = services.set_video_link(booking, url)
        if errors:
            return _consultation_errors(errors)
        return Response(services.booking_card(own_doctor_booking(request, pk), for_doctor=True))


class DoctorBookingConsultationView(APIView):
    """DR-4: the doctor writes or edits notes and recommendations; the booking is marked completed."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "doctor_write"

    @extend_schema(request=inline_serializer("ConsultationRequest", {
        "notes": serializers.CharField(allow_blank=True, required=False), "recommendations": serializers.CharField(allow_blank=True, required=False),
        "follow_up_on": serializers.DateField(allow_null=True, required=False)}),
        responses={200: BookingSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        from django.utils.dateparse import parse_date

        booking = own_doctor_booking(request, pk)
        data = request.data if isinstance(request.data, dict) else {}
        text = {k: data.get(k) if isinstance(data.get(k), str) else "" for k in ("notes", "recommendations")}
        raw = data.get("follow_up_on")
        follow_up_on = None
        if raw not in (None, ""):
            try:
                follow_up_on = parse_date(raw) if isinstance(raw, str) else None
            except ValueError:
                follow_up_on = None
            if follow_up_on is None:
                return _consultation_errors(["follow_up"])
        errors = services.save_consultation(booking, text["notes"], text["recommendations"], follow_up_on)
        if errors:
            return _consultation_errors(errors)
        return Response(services.booking_card(own_doctor_booking(request, pk), for_doctor=True))


# ── DR-6 doctor control of the routine ────────────────────────────────────

class RoutineChangeSerializer(serializers.Serializer):
    part = serializers.ChoiceField(list(rules.ROUTINE_PARTS))
    step_type = serializers.CharField()
    action = serializers.ChoiceField(list(rules.CHANGE_ACTIONS))
    instruction = serializers.CharField()
    note = serializers.CharField()
    doctor_name = serializers.CharField()
    created_at = serializers.DateTimeField()
    prescription = serializers.BooleanField(required=False, help_text="S8-6: a prescription by a BMDC-verified doctor.")


class RoutineStepSerializer(serializers.Serializer):
    step = serializers.IntegerField()
    type = serializers.CharField()
    instruction = serializers.CharField()
    changed_by = serializers.CharField(required=False, help_text="Set on a doctor's step.")
    prescribed_by = serializers.CharField(required=False, help_text="S8-6: 'Dr. <name> (BMDC <no.>)' on a prescribed step.")


class PatientRoutineSerializer(serializers.Serializer):
    can_edit = serializers.BooleanField()
    routine = serializers.JSONField(allow_null=True, help_text="mode, morning, night, phases and doctor_removed, after the doctor's changes.")
    pregnant = serializers.BooleanField()
    pregnancy_ingredients = serializers.ListField(child=inline_serializer("PregnancyIngredient", {
        "key": serializers.CharField(), "label": serializers.CharField(), "pregnancy_safe": serializers.BooleanField(allow_null=True)}))
    history = RoutineChangeSerializer(many=True)


def _routine_errors(codes):
    return Response({"errors": {"routine": [services.routine_error_text(c) for c in codes], "codes": codes}},
                    status=status.HTTP_400_BAD_REQUEST)


class DoctorBookingRoutineView(APIView):
    """DR-6: the patient's routine (engine + doctor changes) for the booking's doctor; POST adds, changes, removes or reverts a step."""

    throttle_classes = [WriteScopedThrottle]
    throttle_scope = "doctor_write"

    def _booking(self, request, pk):
        booking = own_doctor_booking(request, pk)
        if not (services.doctor_sees_details(booking) and booking.share_result):
            raise Http404
        return booking

    @extend_schema(responses={200: PatientRoutineSerializer, 404: OpenApiResponse(description="Not your booking, not confirmed, or not shared.")})
    def get(self, request, pk):
        return Response(services.routine_card(self._booking(request, pk)))

    @extend_schema(request=inline_serializer("RoutineChangeRequest", {
        "part": serializers.ChoiceField(list(rules.ROUTINE_PARTS)), "action": serializers.ChoiceField(list(rules.CHANGE_ACTIONS)),
        "step_type": serializers.CharField(), "instruction": serializers.CharField(required=False, allow_blank=True),
        "note": serializers.CharField(required=False, allow_blank=True), "pregnancy_confirmed": serializers.BooleanField(required=False),
        "is_prescription": serializers.BooleanField(required=False, help_text="S8-6: a prescription (BMDC-verified doctors only).")}),
        responses={200: PatientRoutineSerializer, 400: OpenApiResponse(description="{'errors': {...}}")})
    def post(self, request, pk):
        booking = self._booking(request, pk)
        data = request.data if isinstance(request.data, dict) else {}
        text = {k: data.get(k) if isinstance(data.get(k), str) else "" for k in ("part", "action", "step_type", "instruction", "note")}
        errors = services.change_routine(booking, text["part"], text["step_type"], text["action"], text["instruction"], text["note"],
                                         data.get("pregnancy_confirmed") is True, data.get("is_prescription") is True)
        if errors:
            return _routine_errors(errors)
        return Response(services.routine_card(self._booking(request, pk)))


class MyRoutineChangesView(APIView):
    """DR-6: every change a doctor made to the signed-in patient's routine, newest first."""

    @extend_schema(responses={200: inline_serializer("MyRoutineChanges", {"changes": RoutineChangeSerializer(many=True)})})
    def get(self, request):
        return Response({"changes": services.patient_routine_history(request.user)})
