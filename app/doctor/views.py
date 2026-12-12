"""Sprint 5 web pages: the doctor list (public), a doctor's page, and the doctor dashboard (doctor role only)."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from datetime import timedelta

from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from core.errors import too_many_requests

from . import db_access, rules, services
from user.booking_signup import account_for_booking
from user.forms import BookingAccountForm, MarketingOptInForm
from user.marketing import opt_in as marketing_opt_in

from .forms import BookingForm, ConsultationForm, PaymentForm, RescheduleForm, RoutineChangeForm, SlotForm, VideoLinkForm


def doctor_list(request):
    doctors = [services.doctor_card(d) for d in db_access.listed_doctors()]
    return render(request, "doctor/list.html", {"doctors": doctors})


def doctor_detail(request, pk):
    doctor = db_access.listed_doctor(pk)
    if doctor is None:
        raise Http404
    slots = [services.slot_card(s) for s in db_access.open_slots(doctor)]
    return render(request, "doctor/detail.html", {"doctor": services.doctor_card(doctor), "slots": slots})


def _own_doctor(request):
    doctor = db_access.doctor_for(request.user)
    if doctor is None:          # not a doctor: the page doesn't exist for them
        raise Http404
    return doctor


@login_required
def doctor_dashboard(request):
    doctor = _own_doctor(request)
    form = SlotForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        slot, errors = services.add_slot(doctor, form.starts_at(), form.cleaned_data["minutes"])
        if slot:
            messages.success(request, _("Slot added: %(when)s.") % {"when": services.local_text(slot.starts_at)})
            return redirect("doctor_dashboard")
        for code in errors:
            form.add_error(None, services.slot_error_text(code))
    context = {
        "doctor": doctor,
        "card": services.doctor_card(doctor),
        "slots": [services.slot_card(s) for s in db_access.upcoming_slots(doctor)],
        "bookings": [services.booking_card(b, for_doctor=True) for b in db_access.doctor_bookings(doctor)
                     if b.status != rules.CANCELLED and b.slot.starts_at >= timezone.now() - timedelta(days=7)],
        "form": form,
    }
    return render(request, "doctor/dashboard.html", context)


@login_required
@require_POST
def doctor_slot_delete(request, slot_id):
    doctor = _own_doctor(request)
    if services.delete_slot(doctor, slot_id):
        messages.success(request, _("Slot removed."))
    else:
        messages.error(request, _("That slot can't be removed."))
    return redirect("doctor_dashboard")


# ── DR-2 booking ──────────────────────────────────────────────────────────

def _web_limit(request, name, default):
    """HD-4 (Sprint 7, M5): per-user limits on the web booking and payment forms, as the API has (booking 20/day, payment 10/hour)."""
    from django.conf import settings

    from skin.throttles import rate_allowed

    from skin.throttles import client_ident

    limit, window = getattr(settings, name, default)
    who = request.user.pk if request.user.is_authenticated else f"ip:{client_ident(request)}"
    return rate_allowed(f"{name}:{who}", limit, window)


def _anonymous_result(request):
    """S8-2: a consented skin result saved in this browsing session (it joins the account made at booking)."""
    from skin.models import UserSkinProfile

    key = request.session.session_key
    if not key:
        return False
    profile = UserSkinProfile.objects.filter(linked_user__isnull=True, session_key=key).first()
    return profile is not None and profile.has_consent


def book(request, pk, slot_id):
    # S8-2 (owner decision 2): no account is needed until here. A visitor who isn't signed in gets the shortest
    # sign-up inside this form; the account is made (or signed in), the anonymous result claimed, then the booking.
    doctor = db_access.listed_doctor(pk)
    if doctor is None:
        raise Http404
    slot = db_access.open_slots(doctor).filter(pk=slot_id).first()
    if slot is None:
        messages.error(request, services.booking_error_text("taken"))
        return redirect("doctor_detail", pk=pk)
    if request.method == "POST" and not _web_limit(request, "WEB_BOOKING_LIMIT", (20, 86400)):
        return too_many_requests(request, retry_after=3600)          # HD-5: a friendly 429 page
    form = BookingForm(request.POST or None, request.FILES or None)
    anonymous = not request.user.is_authenticated
    account_form = BookingAccountForm(request.POST or None, prefix="account") if anonymous else None
    # DF-4 (N-7): the marketing box, for a new sign-up and for a signed-in patient who hasn't opted in.
    marketing_form = None if (not anonymous and request.user.marketing_opt_in) else MarketingOptInForm(request.POST or None, prefix="marketing")
    if request.method == "POST" and form.is_valid() and (account_form is None or account_form.is_valid()):
        if anonymous:
            user, problem = account_for_booking(request, account_form.cleaned_data)
            if problem == "limited":
                return too_many_requests(request, retry_after=3600)
            if problem:
                account_form.add_error(None, _("We couldn't sign you in with this email and password. If it's your account, check "
                                               "the password, or log in first."))
    if request.method == "POST" and form.is_valid() and request.user.is_authenticated:
        data = form.cleaned_data
        booking, errors = services.create_booking(request.user, doctor, slot.pk, reason=data["reason"], share_result=data["share_result"],
                                                  consent=data["consent"], photos=request.FILES.getlist("photos"))
        if booking:
            if marketing_form is not None and marketing_form.is_valid() and marketing_form.cleaned_data["opt_in"]:
                marketing_opt_in(request.user)          # DF-4: only once signed in (a wrong password never gets here)
            messages.success(request, _("Booked. Next: pay the fee so we can confirm it."))
            return redirect("booking_detail", pk=booking.pk)
        for code in errors:
            form.add_error(None, services.booking_error_text(code))
        if anonymous:
            # S8-2 review L4: the account was made (or signed in) but the booking wasn't: say so, the form now shows without it.
            messages.info(request, _("Your account is ready and you're signed in. The booking wasn't made yet: see below, then try again."))
    from .checks import photos_enabled

    if not photos_enabled():
        form.fields.pop("photos", None)
    has_result = (db_access.consented_skin_profile(request.user) is not None) if request.user.is_authenticated else _anonymous_result(request)
    context = {"doctor": services.doctor_card(doctor), "slot": services.slot_card(slot), "form": form,
               "account_form": account_form if not request.user.is_authenticated else None, "has_result": has_result,
               "marketing_form": None if request.user.is_authenticated and request.user.marketing_opt_in else marketing_form}
    return render(request, "doctor/book.html", context)


@login_required
def my_bookings(request):
    bookings = [services.booking_card(b) for b in db_access.patient_bookings(request.user)]
    consultations = [services.consultation_list_card(n) for n in db_access.patient_consultations(request.user)]    # DR-4
    return render(request, "doctor/my_bookings.html", {"bookings": bookings, "consultations": consultations,
                                                       "routine_changes": services.patient_routine_history(request.user)})


def _own_booking(request, pk):
    booking = db_access.patient_booking(request.user, pk)
    if booking is None:
        raise Http404
    return booking


@login_required
def booking_detail(request, pk):
    booking = _own_booking(request, pk)
    if request.method == "POST" and not _web_limit(request, "WEB_PAYMENT_LIMIT", (10, 3600)):
        return too_many_requests(request, retry_after=600)
    form = PaymentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        errors = services.submit_payment(booking, form.cleaned_data["txid"])
        if not errors:
            messages.success(request, _("Thank you. We will check the payment and confirm your booking."))
            return redirect("booking_detail", pk=pk)
        for code in errors:
            form.add_error("txid", services.payment_error_text(code))
    return render(request, "doctor/booking.html", {"booking": services.booking_card(booking), "obj": booking, "payment_form": form})


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = _own_booking(request, pk)
    if services.cancel_booking(booking, by="patient"):
        messages.success(request, _("Your booking is cancelled."))
    else:
        messages.error(request, services.booking_error_text("not_allowed"))
    return redirect("booking_detail", pk=pk)


@login_required
def booking_reschedule(request, pk):
    booking = _own_booking(request, pk)
    if not rules.can_reschedule(booking.status, booking.slot.starts_at, timezone.now()):
        messages.error(request, services.booking_error_text("not_allowed"))
        return redirect("booking_detail", pk=pk)
    slots = [services.slot_card(s) for s in db_access.open_slots(booking.doctor)]
    form = RescheduleForm(request.POST or None, slots=slots)
    if request.method == "POST" and form.is_valid():
        errors = services.reschedule_booking(booking, form.cleaned_data["slot"])
        if not errors:
            messages.success(request, _("Your booking is moved."))
            return redirect("booking_detail", pk=pk)
        for code in errors:
            form.add_error(None, services.booking_error_text(code))
    return render(request, "doctor/reschedule.html", {"booking": services.booking_card(booking), "form": form, "slots": slots})


def photo_response(user, booking_id, photo_id):
    """A booking photo, only for the patient or (once confirmed) the booking's doctor. Shared with the API."""
    from .models import BookingPhoto

    photo = BookingPhoto.objects.select_related("booking__doctor").filter(pk=photo_id, booking_id=booking_id).first()
    if photo is None:
        raise Http404
    booking = photo.booking
    is_patient = booking.patient_id == user.pk
    is_doctor = booking.doctor.user_id == user.pk and services.doctor_sees_details(booking)
    if not (is_patient or is_doctor):
        raise Http404
    try:
        handle = photo.image.open("rb")
    except (FileNotFoundError, OSError):   # DR-2 review M7: e.g. a wiped disk; never a 500
        raise Http404
    response = FileResponse(handle, content_type="image/jpeg")
    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Disposition"] = "inline"
    return response


@login_required
def booking_photo(request, pk, photo_id):
    return photo_response(request.user, pk, photo_id)


@login_required
def doctor_booking(request, pk):
    doctor = _own_doctor(request)
    booking = db_access.doctor_booking(doctor, pk)
    if booking is None:
        raise Http404
    note = services.consultation_card(booking) or {}
    card = services.booking_card(booking, for_doctor=True)
    return render(request, "doctor/doctor_booking.html", {
        "booking": card, "obj": booking,
        # DR-6: the patient's routine, only once the details are visible and the result was shared.
        "routine": services.routine_card(booking) if card["details_visible"] and booking.share_result else None,
        "routine_form": RoutineChangeForm(),
        "video_form": VideoLinkForm(initial={"video_link": booking.video_link}),
        "notes_form": ConsultationForm(initial={k: note.get(k) for k in ("notes", "recommendations", "follow_up_on")})})


@login_required
@require_POST
def doctor_booking_cancel(request, pk):
    doctor = _own_doctor(request)
    booking = db_access.doctor_booking(doctor, pk)
    if booking is None:
        raise Http404
    if services.cancel_booking(booking, by="doctor"):
        messages.success(request, _("The booking is cancelled and the patient has been told."))
    else:
        messages.error(request, services.booking_error_text("not_allowed"))
    return redirect("doctor_booking", pk=pk)


# ── DR-4 consultation ─────────────────────────────────────────────────────

@login_required
@require_POST
def doctor_booking_video(request, pk):
    booking = db_access.doctor_booking(_own_doctor(request), pk)
    if booking is None:
        raise Http404
    form = VideoLinkForm(request.POST)
    errors = services.set_video_link(booking, form.data.get("video_link", ""))
    if errors:
        messages.error(request, services.consultation_error_text(errors[0]))
    else:
        messages.success(request, _("The call link is saved."))
    return redirect("doctor_booking", pk=pk)


@login_required
@require_POST
def doctor_booking_notes(request, pk):
    booking = db_access.doctor_booking(_own_doctor(request), pk)
    if booking is None:
        raise Http404
    form = ConsultationForm(request.POST)
    if not form.is_valid():
        messages.error(request, services.consultation_error_text("follow_up" if "follow_up_on" in form.errors else "notes"))
        return redirect("doctor_booking", pk=pk)
    errors = services.save_consultation(booking, form.cleaned_data["notes"], form.cleaned_data["recommendations"],
                                        form.cleaned_data["follow_up_on"])
    if errors:
        messages.error(request, services.consultation_error_text(errors[0]))
    else:
        messages.success(request, _("Your notes are saved and the patient can read them."))
    return redirect("doctor_booking", pk=pk)


# ── DR-6 doctor control of the routine ────────────────────────────────────

@login_required
@require_POST
def doctor_booking_routine(request, pk):
    booking = db_access.doctor_booking(_own_doctor(request), pk)
    if booking is None:
        raise Http404
    form = RoutineChangeForm(request.POST)
    if not form.is_valid():
        messages.error(request, services.routine_error_text(next(iter(form.errors))))
        return redirect("doctor_booking", pk=pk)
    data = form.cleaned_data
    errors = services.change_routine(booking, data["part"], data["step_type"], data["action"], data["instruction"], data["note"],
                                     data["pregnancy_confirmed"], data["is_prescription"])
    if errors:
        messages.error(request, services.routine_error_text(errors[0]))
    else:
        messages.success(request, _("The routine is changed and the patient has been told."))
    return redirect("doctor_booking", pk=pk)
