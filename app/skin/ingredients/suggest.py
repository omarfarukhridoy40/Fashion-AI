"""
IC-6: "suggest this product" (a product we don't have) and "this is wrong" (a correction). Signed-in users only, at
most SUGGEST_PER_DAY a day (PROVISIONAL). A suggestion goes to the admin review queue and is never shown or imported
as it is: an admin checks the label and adds or fixes the Product by hand.
"""

from django import forms
from django.utils.translation import gettext_lazy as _

from ..models import Product, ProductSuggestion
from ..throttles import rate_allowed
from .parse import MAX_INCI_CHARS

SUGGEST_PER_DAY = 10


class SuggestionForm(forms.Form):
    brand = forms.CharField(label=_("Brand"), max_length=120, required=False)
    name = forms.CharField(label=_("Product name"), max_length=200)
    inci_text = forms.CharField(label=_("Ingredient list (as printed, if you have it)"), max_length=MAX_INCI_CHARS,
                                required=False, widget=forms.Textarea(attrs={"rows": 5}))
    note = forms.CharField(label=_("Anything else? (where you bought it, what is wrong)"), max_length=500, required=False,
                           widget=forms.Textarea(attrs={"rows": 2}))


def suggestion_allowed(user):
    return rate_allowed(f"ic_suggest:{user.pk}", SUGGEST_PER_DAY, 24 * 3600)


def save_suggestion(user, data, product_pk=None):
    """Store one suggestion from cleaned form (or API) data. A product id makes it a correction of that product."""
    product = Product.objects.filter(pk=product_pk, is_active=True, is_demo=False).first() if product_pk else None
    return ProductSuggestion.objects.create(
        kind="correction" if product else "new", product=product, user=user,
        brand=(data.get("brand") or "").strip()[:120], name=(data.get("name") or "").strip()[:200],
        inci_text=(data.get("inci_text") or "").strip()[:MAX_INCI_CHARS], note=(data.get("note") or "").strip()[:500])
