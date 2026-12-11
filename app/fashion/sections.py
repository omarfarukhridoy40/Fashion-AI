"""
FA-1: the Fashion sections, in the order the landing page and the API list them.

`url_name` is None until the item that builds the section lands, so no page
ever links to a route that doesn't exist.
"""

from django.utils.translation import gettext_lazy as _

SECTIONS = (
    {"key": "profile", "url_name": "fashion_profile", "api": "api_fashion_profile",
     "title": _("Your style profile"),
     "text": _("Body shape from your measurements or a picture, and the colours that suit your skin tone.")},
    {"key": "planner", "url_name": "fashion_planner", "api": "api_fashion_planner",
     "title": _("Needs Planner"),
     "text": _("Buy less, buy right: tick what you own and see the next three things worth buying this season.")},
    {"key": "suit", "url_name": "fashion_suit", "api": "api_fashion_suit",
     "title": _("Suit Studio"),
     "text": _("Design a suit for your shape, skin tone and budget, then print a sheet for your tailor.")},
    {"key": "shoes", "url_name": "fashion_shoes", "api": "api_fashion_shoes",
     "title": _("Shoes guide"),
     "text": _("Which shoes go with what, formal and casual, for your budget.")},
)


def sections():
    """The sections with `live` set; the URL names are resolved by the caller."""
    return [dict(section, live=section["url_name"] is not None) for section in SECTIONS]
