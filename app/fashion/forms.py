"""FA-2: the style-profile form. The web page and PUT /api/v1/fashion/profile/ both validate with it."""

from django import forms
from django.utils.translation import gettext_lazy as _

from . import labels, logic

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
                                         "It is deleted when I delete my account."))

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
