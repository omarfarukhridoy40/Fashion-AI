"""Sprint 5 web pages: the doctor list (public), a doctor's page, and the doctor dashboard (doctor role only)."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import db_access, services
from .forms import SlotForm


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
