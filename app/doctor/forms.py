from datetime import datetime

from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from . import rules


class SlotForm(forms.Form):
    """A new slot, entered in Bangladesh time."""

    date = forms.DateField(label=_("Date"), widget=forms.DateInput(attrs={"type": "date"}))
    time = forms.TimeField(label=_("Start time (Bangladesh)"), widget=forms.TimeInput(attrs={"type": "time"}))
    minutes = forms.TypedChoiceField(label=_("Length"), coerce=int, initial=20,
                                     choices=[(m, _("%(m)s minutes") % {"m": m}) for m in rules.SLOT_MINUTES])

    def starts_at(self):
        data = self.cleaned_data
        # Asia/Dhaka has no daylight saving (fixed UTC+6), so every local time exists exactly once.
        return timezone.make_aware(datetime.combine(data["date"], data["time"]).replace(second=0, microsecond=0), rules.DHAKA)


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """DR-2 review H1: the Django-documented multi-file field (a plain FileField rejects the widget's list)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single = super().clean
        if isinstance(data, (list, tuple)):
            return [single(item, initial) for item in data]
        return [single(data, initial)] if data else []


class BookingForm(forms.Form):
    reason = forms.CharField(label=_("What would you like help with? (optional)"), required=False, max_length=rules.REASON_MAX,
                             widget=forms.Textarea(attrs={"rows": 4}))
    share_result = forms.BooleanField(label=_("Share my latest skin result and routine with the doctor"), required=False)
    photos = MultipleFileField(label=_("Photos of the area (optional, up to 3)"), required=False,
                               widget=MultipleFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}))
    consent = forms.BooleanField(label=_("I agree that this doctor can see what I share here (my note, and my skin result and photos if I "
                                         "add them), and that it is kept with my account until I delete it."), required=True)


class PaymentForm(forms.Form):
    txid = forms.CharField(label=_("bKash transaction ID (TrxID)"), max_length=20,
                           widget=forms.TextInput(attrs={"autocomplete": "off", "autocapitalize": "characters", "spellcheck": "false"}))


class RescheduleForm(forms.Form):
    slot = forms.TypedChoiceField(label=_("New time"), coerce=int)

    def __init__(self, *args, slots=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slot"].choices = [(s["id"], s["local"]) for s in slots]


class VideoLinkForm(forms.Form):
    """DR-4 / S8-5: the doctor's Google Meet link for one booking (empty: their default link, or none yet)."""

    video_link = forms.CharField(label=_("Video call link (https)"), required=False, max_length=300)


class ConsultationForm(forms.Form):
    """DR-4: the doctor's notes after the consultation."""

    notes = forms.CharField(label=_("Notes"), required=False, max_length=5000, widget=forms.Textarea(attrs={"rows": 5}))
    recommendations = forms.CharField(label=_("Recommendations for the patient"), required=False, max_length=5000,
                                      widget=forms.Textarea(attrs={"rows": 5}))
    follow_up_on = forms.DateField(label=_("Follow-up date (optional)"), required=False, widget=forms.DateInput(attrs={"type": "date"}))


class RoutineChangeForm(forms.Form):
    """DR-6: the doctor adds, changes or removes one step of the patient's routine."""

    part = forms.ChoiceField(label=_("Routine"), choices=[("morning", _("Morning")), ("night", _("Night"))])
    action = forms.ChoiceField(label=_("What to do"), choices=[
        ("change", _("Change a step")), ("add", _("Add a step")), ("remove", _("Remove a step")), ("revert", _("Back to the app's step"))])
    step_type = forms.CharField(label=_("Step (for example Cleanser, Serum, Moisturizer, SPF)"), max_length=40)
    instruction = forms.CharField(label=_("Product or instruction"), required=False, max_length=300)
    note = forms.CharField(label=_("Why (shown to the patient; needed to change or remove a step)"), required=False, max_length=300)
    pregnancy_confirmed = forms.BooleanField(label=_("I confirm this is safe in pregnancy"), required=False)
    is_prescription = forms.BooleanField(label=_("This is a prescription (a prescription-only medicine). I take responsibility for it."),
                                         required=False)
