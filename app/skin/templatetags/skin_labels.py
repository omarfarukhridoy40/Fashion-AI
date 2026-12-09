"""
I18N-2: labels for the engine's codes in templates ({{ skin_type|skin_label }}).

Codes (skin type, concern keys, budget tier) get a translated label; any other
text (a state name saved in English) goes through skin.localize.localize_text.
"""

from django import template
from django.utils.translation import gettext_lazy as _

from skin.localize import localize_text

register = template.Library()

LABELS = {
    "Oily": _("Oily"), "Dry": _("Dry"), "Combination": _("Combination"), "Normal": _("Normal"),
    "acne": _("Acne"), "pigmentation": _("Dark spots"), "dullness": _("Dullness"), "dryness": _("Dryness"),
    "oiliness": _("Oiliness"), "excess_oil": _("Oiliness"), "sensitivity": _("Sensitivity"),
    "dark_circles": _("Dark circles"), "comedones": _("Blackheads and clogged pores"), "aging": _("Ageing"),
    "dehydration": _("Dehydration"), "barrier_damage_acne": _("Breakouts from a damaged barrier"),
    "low": _("Low"), "medium": _("Medium"), "high": _("High"),
}


@register.filter
def skin_label(value):
    if value in LABELS:
        return LABELS[value]
    if isinstance(value, str) and "_" in value and " " not in value:
        return value.replace("_", " ").capitalize()
    return localize_text(value) if isinstance(value, str) else value
