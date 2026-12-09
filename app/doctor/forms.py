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


class BookingForm(forms.Form):
    reason = forms.CharField(label=_("What would you like help with? (optional)"), required=False, max_length=rules.REASON_MAX,
                             widget=forms.Textarea(attrs={"rows": 4}))
    share_result = forms.BooleanField(label=_("Share my latest skin result and routine with the doctor"), required=False)
    photos = forms.FileField(label=_("Photos of the area (optional, up to 3)"), required=False,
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
