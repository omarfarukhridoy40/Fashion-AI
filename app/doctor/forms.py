from datetime import datetime

from django import forms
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
        return datetime.combine(data["date"], data["time"]).replace(second=0, microsecond=0, tzinfo=rules.DHAKA)
