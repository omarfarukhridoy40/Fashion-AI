"""FA-2: the style-profile form. The web page and PUT /api/v1/fashion/profile/ both validate with it."""

import math

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from . import labels, logic, suit

PICKER_CHOICES = [(key, labels.SHAPE[key]) for gender in logic.GENDERS for key in logic.PICKER[gender]]

MEASUREMENT_MESSAGES = {
    "missing": _("Add this measurement, or pick a silhouette instead."),
    "range": _("This looks out of range. Check the number and the unit (inches or cm)."),
    "unit_check": _("Your bust and hip are more than 20 inches (51 cm) apart. Did you mix up inches and cm?"),
}


def _measurement_field(key):
    return forms.FloatField(label=labels.MEASUREMENT[key], help_text=labels.MEASUREMENT_HINT[key],
                            required=False, min_value=0.1, max_value=250)


class FashionProfileForm(forms.Form):
    gender = forms.ChoiceField(label=_("Which clothes should we suggest?"), choices=labels.choices(labels.GENDER), widget=forms.RadioSelect)
    persona = forms.ChoiceField(label=_("Which sounds most like you?"), choices=labels.choices(labels.PERSONA), widget=forms.RadioSelect)
    occasions = forms.MultipleChoiceField(label=_("What do you dress for?"), choices=labels.choices(labels.OCCASION),
                                          widget=forms.CheckboxSelectMultiple, required=False)
    budget = forms.ChoiceField(label=_("Your usual budget"), choices=labels.choices(labels.BUDGET), widget=forms.RadioSelect)
    modesty = forms.ChoiceField(label=_("Coverage"), choices=labels.choices(labels.MODESTY), widget=forms.RadioSelect)
    city = forms.ChoiceField(label=_("Where do you live?"), choices=labels.choices(labels.CITY))

    shape_method = forms.ChoiceField(label=_("Body shape"), choices=labels.choices(labels.SHAPE_METHOD), widget=forms.RadioSelect)
    # Optional: the pick path hides the unit radios (JS review H1); defaults to inches.
    measure_unit = forms.ChoiceField(label=_("Unit"), choices=labels.choices(labels.UNIT), widget=forms.RadioSelect,
                                     initial="in", required=False)
    bust = _measurement_field("bust")
    chest = _measurement_field("chest")
    waist = _measurement_field("waist")
    high_hip = _measurement_field("high_hip")
    hip = _measurement_field("hip")
    shoulder = _measurement_field("shoulder")
    picked_shape = forms.ChoiceField(label=_("The silhouette closest to you"), choices=PICKER_CHOICES, required=False, widget=forms.RadioSelect)

    skin_depth = forms.ChoiceField(label=_("Your skin tone"), choices=labels.choices(labels.DEPTH), widget=forms.RadioSelect)
    cloth_test = forms.ChoiceField(label=_("Hold a pure white cloth, then an off-white or cream one, under your chin in daylight."),
                                   choices=labels.choices(labels.CLOTH_TEST), widget=forms.RadioSelect)
    metal_test = forms.ChoiceField(label=_("Hold gold, then silver jewellery near your face."),
                                   choices=labels.choices(labels.METAL_TEST), widget=forms.RadioSelect)
    consent = forms.BooleanField(label=_("Save my style profile, including my measurements, to my account. "
                                         "I can delete it at any time from my style profile page."))

    def clean(self):
        cleaned = super().clean()
        cleaned["measure_unit"] = cleaned.get("measure_unit") or "in"
        gender = cleaned.get("gender")
        if not gender:
            return cleaned
        persona = cleaned.get("persona")
        if persona and not logic.persona_fits(persona, gender):
            self.add_error("persona", _("This one is for the other clothing set. Choose another."))
        if cleaned.get("shape_method") == "measure":
            values = {field: cleaned.get(field) for field in logic.MEASUREMENTS[gender]}
            inches, problems = logic.clean_measurements(gender, values, cleaned["measure_unit"])
            for field, code in problems.items():
                self.add_error(field, MEASUREMENT_MESSAGES[code])
            if not problems:
                cleaned["measurements"] = inches
                cleaned["body_shape"] = logic.body_shape(gender, inches)
                cleaned["shape_source"] = "measured"
        elif cleaned.get("shape_method") == "pick":
            picked = cleaned.get("picked_shape")
            if picked not in logic.PICKER[gender]:
                self.add_error("picked_shape", _("Pick the silhouette closest to you."))
            else:
                cleaned["measurements"] = {}
                cleaned["body_shape"] = picked
                cleaned["shape_source"] = "picked"
        return cleaned


SUIT_MESSAGES = {
    "double_needs_peak": _("A double-breasted jacket has a peak lapel (or a shawl collar for a groom's reception). Choose peak."),
    "range": _("This looks out of range. Check the number and the unit (inches or cm)."),
}


class MeasurementField(forms.FloatField):
    """A FloatField that refuses booleans and numbers too big for a float (review M2: a huge JSON integer was a 500)."""

    def to_python(self, value):
        if isinstance(value, bool):
            raise ValidationError(self.error_messages["invalid"], code="invalid")
        try:
            return super().to_python(value)
        except OverflowError:
            raise ValidationError(self.error_messages["invalid"], code="invalid")

    def validate(self, value):
        super().validate(value)
        if value is not None and not math.isfinite(value):
            raise ValidationError(self.error_messages["invalid"], code="invalid")


class SuitDesignForm(forms.Form):
    """
    FA-10: the Suit Studio. Its choices come from the content tables (RS-4c), so
    the form is built per request in the active language. The web page and
    PUT /api/v1/fashion/suit/ both validate with it.
    """

    measure_unit = forms.ChoiceField(label=_("Unit for lengths"), choices=labels.choices(labels.UNIT), widget=forms.RadioSelect,
                                     initial="in", required=False)

    def __init__(self, *args, content, bangla=False, saved_unit=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.content = content
        self.saved_unit = saved_unit
        if self.is_bound and self.data.get("pieces") != "three":
            # JS review H1: the waistcoat fields are hidden for a two-piece, so a stale value there is ignored, not validated.
            data = self.data.copy()
            for row in content["measurements"]:
                if row["garment"] == "waistcoat" and f"m_{row['key']}" in data:
                    data.pop(f"m_{row['key']}")
            self.data = data

        def label(row):
            return (row.get("label_bn") if bangla else None) or row["label"]

        for group in suit.GROUPS:
            self.fields[group] = forms.ChoiceField(label=labels.SUIT_GROUP[group], widget=forms.RadioSelect,
                                                   choices=[(row["key"], label(row)) for row in content["options"].get(group, [])])
        self.fields["colour"] = forms.ChoiceField(label=_("Cloth colour"), widget=forms.RadioSelect,
                                                  choices=[(row["key"], label(row)) for row in content["colours"]])
        self.fields["fabric"] = forms.ChoiceField(label=_("Cloth"), widget=forms.RadioSelect,
                                                  choices=[(row["key"], label(row)) for row in content["fabrics"]])
        occasions = content["rules"]["occasion"]
        self.fields["occasion"] = forms.ChoiceField(label=_("What is it for?"), required=False,
                                                    choices=[("", _("No particular occasion"))] + [(key, label(row)) for key, row in occasions.items()])
        for row in content["measurements"]:
            how_to = (row.get("how_to_bn") if bangla else None) or row["how_to"]
            self.fields[f"m_{row['key']}"] = MeasurementField(label=label(row), help_text=how_to, required=False, min_value=0.1, max_value=500)

    def clean(self):
        cleaned = super().clean()
        cleaned["measure_unit"] = cleaned.get("measure_unit") or self.saved_unit or "in"   # review L1
        for group, code in suit.constraint_errors(cleaned).items():
            self.add_error(group, SUIT_MESSAGES[code])
        keys = [row["key"] for row in self.content["measurements"]]
        values = {key: cleaned.get(f"m_{key}") for key in keys}
        measurements, problems = suit.clean_measurements(values, cleaned["measure_unit"], keys)
        for key in problems:
            self.add_error(f"m_{key}", SUIT_MESSAGES["range"])
        if cleaned.get("pieces") != "three":
            measurements = {key: value for key, value in measurements.items() if not key.startswith("waistcoat")}
        cleaned["measurements"] = measurements
        return cleaned
