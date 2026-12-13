"""
IC-7: the ingredient checker's web pages (docs/design/ingredient-checker.md §6). Search, product, paste and ingredient
pages are open to everyone; the personal verdict appears only for a signed-in user with a saved skin profile. The API
(api/ingredient_views.py) calls the same functions. We judge only what's printed on the label.
"""

from skin.ingredients.urls import web_url
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils.cache import patch_vary_headers
from django.utils.translation import gettext

from metrics.models import record

from .answer_card import answer_card
from .ingredient_data.functions import FUNCTIONS
from .ingredients import medicine as medicines
from .ingredients import service as checker
from .ingredients.parse import MAX_INCI_CHARS
from .ingredients.suggest import SuggestionForm, save_suggestion, suggestion_allowed
from .models import Ingredient, IngredientFlag, MedicineProduct, Product
from .throttles import client_ident, rate_allowed

SEARCHES_PER_HOUR = 120
CHECKS_PER_HOUR = 60
COSING_URL = "https://ec.europa.eu/growth/tools-databases/cosing/"


def visitor_key(request, scope):
    who = f"u{request.user.pk}" if request.user.is_authenticated else f"ip{client_ident(request)}"
    return f"{scope}:{who}"


def user_facts(user):
    """The user's own facts for the personal verdict, or None (signed out, or no saved skin profile)."""
    if not user.is_authenticated:
        return None
    from .trend_views import trend_user
    return trend_user(user)


def visible_products():
    return Product.objects.filter(is_active=True, is_demo=False)


def for_baby_value(value):
    """IC-8: the paste page's optional "for a baby" box (and the API's for_baby): true only when clearly ticked."""
    return value is True or (isinstance(value, str) and value.strip().lower() in ("1", "true", "on", "yes"))


def for_baby_choice(value):
    """SC-3: "Checking for: me / a baby". True (a baby), False (me) or None (not chosen: decided by the product or label)."""
    if isinstance(value, bool):
        return value
    text = value.strip().lower() if isinstance(value, str) else ""
    return True if text in ("1", "true", "on", "yes", "baby") else False if text in ("0", "false", "off", "no", "me") else None


def _baby_args(choice):
    """The check's arguments for a "Checking for" choice (None: decided by category, name or label words)."""
    return {"for_baby": choice is True, "me": choice is False}


def product_info(product):
    """What the product page and the API show about a product besides the verdict. Facts only, as collected."""
    return {
        "pk": product.pk, "brand": product.brand, "name": product.name, "variant": product.variant,
        "category": product.category_id or "", "category_label": checker.category_label(product.category_id),
        "has_inci": product.has_inci, "inci_raw": product.inci_raw, "made_in": product.made_in,
        "sold_at": list(product.sold_at or []), "price_min_bdt": product.price_min_bdt, "price_max_bdt": product.price_max_bdt,
        "source_url": web_url(product.source_url), "source_kind": product.source_kind,
        "source_kind_label": product.get_source_kind_display() if product.source_kind else "",
        "bd_version": product.bd_version, "checked_on": product.checked_on.isoformat() if product.checked_on else "",
        "confidence": product.confidence,
    }


def my_avoid_keys(request_user):
    """F2: the signed-in user's avoid list for the checker (empty for anyone else, or without the current My Shelf consent)."""
    if not getattr(request_user, "is_authenticated", False):
        return []
    from shelf.services import avoid_keys          # local: shelf imports the checker
    return avoid_keys(request_user)


def product_result(product, user, my_avoid=(), request_user=None, for_baby=None):
    """The check of a catalogue product, with SC-1's answer card as "answer". `for_baby`: SC-3's choice (for_baby_choice)."""
    profile = checker.profile_for_product(product)
    found = checker.check(profile, user, my_avoid=my_avoid, **_baby_args(for_baby))
    record("ic_check")                  # a count only: never the list or the verdict
    return dict(found, answer=answer_card(found, profile, user, request_user, product))


def text_result(text, user, for_baby=None, my_avoid=(), request_user=None):
    """
    The check of a pasted (or scanned) list, with SC-1's answer card as "answer". `for_baby`: True / False (SC-3's choice) or
    None, when baby words on the label decide.
    """
    profile = checker.profile_for_text(text[:MAX_INCI_CHARS])
    found = checker.check(profile, user, my_avoid=my_avoid, label_text=text[:MAX_INCI_CHARS], **_baby_args(for_baby))
    record("ic_check")
    return dict(found, answer=answer_card(found, profile, user, request_user))


def ingredient_info(key):
    """One ingredient: its names, what it does, its functions and its flags with sources. None when unknown."""
    ingredient = Ingredient.objects.filter(key=key, is_active=True).first()
    if ingredient is None:
        return None
    rows = checker.tables()["rows"]
    flags = IngredientFlag.objects.filter(ingredient=ingredient, is_active=True).order_by("flag")
    return {
        "key": ingredient.key, "label": checker.label_for(ingredient.key, rows), "inci_name": ingredient.inci_name or ingredient.label,
        "explain": checker.explain(ingredient.key, rows),
        "both_sides": checker.both_sides(ingredient.key, rows),        # IC-11
        "functions": [FUNCTIONS[f][1 if checker._bangla() else 0] for f in (ingredient.functions or []) if f in FUNCTIONS],
        "aliases": list(ingredient.aliases.filter(is_active=True).order_by("alias").values_list("alias", flat=True)[:30]),
        "flags": [{"flag": f.flag, "label": gettext(f.get_flag_display()), "note": f.note, "source_name": f.source_name,
                   "source_url": web_url(f.source_url), "checked_on": f.checked_on.isoformat() if f.checked_on else ""} for f in flags],
    }


def booking_url():
    """The doctor booking page, or None if the route doesn't exist (never {% url %} a missing route)."""
    try:
        return reverse("book_dermatologist")
    except NoReverseMatch:
        return None


def visible_medicines():
    return MedicineProduct.objects.filter(is_active=True)


def medicine_info(entry):
    """IC-9: a medicine entry's facts (as listed on its source page) and what the app says about it, in the active language."""
    host = web_url(entry.source_url).split("/")[2] if web_url(entry.source_url) else ""
    return {
        "pk": entry.pk, "brand": entry.brand, "generics": list(entry.generics or []), "generics_label": " + ".join(entry.generics or []),
        "form": entry.form, "strength": medicines.digits(entry.strength), "company": entry.company,
        "source_url": web_url(entry.source_url), "source_host": host, "checked_on": medicines.digits(entry.checked_on.isoformat()),
    }


def red_flag_answer(value):
    """A yes / no answer from the form or the API: True, False or None (not answered or not understood)."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return {"yes": True, "true": True, "1": True, "no": False, "false": False, "0": False}.get(value.strip().lower())
    return None


def red_flag_result(answers):
    """The red-flag check's answer: {"outcome", "lines", "booking_url"}. Counted, never stored (IC-9)."""
    outcome = medicines.red_flag_outcome(answers)
    if outcome:
        record("ic_red_flag")               # a count only: never the answers
    return {"outcome": outcome, "lines": medicines.red_flag_text(outcome),
            "booking_url": booking_url() if outcome == medicines.SEE_DOCTOR else None}


def medicine_check(request, pk):
    """IC-9: one medicine entry (a steroid cream) with its facts, the steroid texts and the optional red-flag check."""
    entry = get_object_or_404(visible_medicines(), pk=pk)
    context = {"medicine": medicine_info(entry), "about": medicines.describe(entry.generics or []),
               "red_flag": medicines.red_flag_questions(), "red_flag_result": None,
               "book_label": gettext(medicines.RF_BOOK)}
    status = 200
    if request.method == "POST":
        answers = {key: red_flag_answer(request.POST.get(key, "")) for key, _text in medicines.RF_QUESTIONS}
        for question in context["red_flag"]["questions"]:          # the form shows what was answered
            value = answers.get(question["key"])
            question["answer"] = "" if value is None else "yes" if value else "no"
        if not rate_allowed(visitor_key(request, "ic-red-flag"), CHECKS_PER_HOUR, 3600):
            context["error"] = gettext("You have checked a lot of products this hour. Please try again later.")
            status = 429
        else:
            context["red_flag_result"] = red_flag_result(answers)
        response = render(request, "skin_profile/checker_medicine.html", context, status=status)
        response["Cache-Control"] = "no-store"          # the answers are on the page
        return response
    return _cache_header(render(request, "skin_profile/checker_medicine.html", context), request.user.is_authenticated)


def _cache_header(response, signed_in):
    """IC-8b: never store a signed-in page (the nav names the user; a shared phone keeps it after logout)."""
    response["Cache-Control"] = "no-store" if signed_in else "private, max-age=300"
    patch_vary_headers(response, ["Cookie"])            # security review S6: the header depends on the session cookie
    return response


def ingredient_search(request):
    q = request.GET.get("q", "")[:200]
    context = {"q": q, "results": None}
    if q.strip():
        if not rate_allowed(visitor_key(request, "ic-search"), SEARCHES_PER_HOUR, 3600):
            context["error"] = gettext("You have searched a lot this hour. Please try again later.")
            return _cache_header(render(request, "skin_profile/checker_search.html", context, status=429), True)
        context["results"] = results = checker.search_products(q)
        record("ic_search")                 # a count only: never the query
        if results["medicine_total"] > len(results["medicines"]):
            context["medicines_more"] = gettext("Showing %(shown)s of %(total)s medicines. Search the brand name to find one.") % {
                "shown": medicines.digits(len(results["medicines"])), "total": medicines.digits(results["medicine_total"])}
    return _cache_header(render(request, "skin_profile/checker_search.html", context), request.user.is_authenticated)


def product_check(request, pk):
    product = get_object_or_404(visible_products(), pk=pk)
    user = user_facts(request.user)
    choice = for_baby_choice(request.GET.get("for"))
    result = product_result(product, user, my_avoid_keys(request.user), request.user, choice)
    context = {"product": product_info(product), "result": result, "answer": result["answer"],
               "checking_for": result["baby_detected"] != "category" and (result["for_baby"] or bool(result["baby_detected"]) or choice is not None),
               "signed_in": request.user.is_authenticated,
               "has_profile": user is not None, "cosing_url": COSING_URL}
    if product.category_id == checker.SUNSCREEN_CATEGORY:          # IC-10: the sunscreen coach and the cost per day
        context.update(coach=checker.sunscreen_coach(), sunscreen_cost=sunscreen_cost(product),
                       sunscreen_link=gettext(checker.ss.LIST_LINK))
    return _cache_header(render(request, "skin_profile/checker_product.html", context), request.user.is_authenticated)


def sunscreen_cost(product):
    """IC-10: a sunscreen's cost per day at the tested amount, or None (no size or no price: never estimated)."""
    return checker.sunscreen_cost(product.price_min_bdt, product.price_max_bdt, product.variant)


def sunscreen_list(request):
    """
    IC-10: sunscreens with a known cost per day, cheapest first, each with its safety label; a signed-in user with a skin
    profile sees the personal verdict on each row. A list, not a suggestion.
    """
    user = user_facts(request.user)
    context = {"rows": checker.sunscreen_list(user), "texts": checker.sunscreen_page_texts(), "coach": checker.sunscreen_coach(),
               "signed_in": request.user.is_authenticated, "has_profile": user is not None}
    return _cache_header(render(request, "skin_profile/checker_sunscreens.html", context), request.user.is_authenticated)


def ingredient_paste(request):
    user = user_facts(request.user)
    context = {"max_chars": MAX_INCI_CHARS, "inci": "", "signed_in": request.user.is_authenticated, "has_profile": user is not None,
               "cosing_url": COSING_URL, "for_baby": None}
    if request.method == "POST":
        inci = request.POST.get("inci", "")[:MAX_INCI_CHARS]
        context["inci"] = inci
        context["for_baby"] = for_baby_choice(request.POST.get("for_baby", ""))
        if not rate_allowed(visitor_key(request, "ic-check"), CHECKS_PER_HOUR, 3600):
            context["error"] = gettext("You have checked a lot of products this hour. Please try again later.")
            return render(request, "skin_profile/checker_paste.html", context, status=429)
        if inci.strip():
            context["result"] = text_result(inci, user, context["for_baby"], my_avoid_keys(request.user), request.user)
            context["answer"] = context["result"]["answer"]
            # Healthcare review H1: the radios keep only the user's own choice, never the last result ("me" pre-ticked would
            # skip the children's check on the next baby label). How it was checked is said in the result.
        else:
            context["error"] = gettext("Paste the ingredient list from the pack.")
    response = render(request, "skin_profile/checker_paste.html", context)
    response["Cache-Control"] = "no-store"
    return response


def ingredient_detail(request, key):
    info = ingredient_info(key)
    if info is None:
        raise Http404
    response = render(request, "skin_profile/checker_ingredient.html", {"ingredient": info, "cosing_url": COSING_URL})
    return _cache_header(response, request.user.is_authenticated)


@login_required
def product_suggest(request):
    product_pk = request.GET.get("product") or request.POST.get("product") or ""
    product = visible_products().filter(pk=int(product_pk)).first() if str(product_pk).isascii() and str(product_pk).isdecimal() else None
    initial = {"brand": product.brand, "name": product.name} if product else {}
    form = SuggestionForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        if not suggestion_allowed(request.user):
            form.add_error(None, gettext("You have sent a lot of suggestions today. Please try again tomorrow."))
        else:
            save_suggestion(request.user, form.cleaned_data, product.pk if product else None)
            messages.success(request, gettext("Thank you. We will check the label and add it."))
            return redirect(reverse("product_check", args=[product.pk]) if product else reverse("ingredient_search"))
    return render(request, "skin_profile/checker_suggest.html", {"form": form, "product": product})
