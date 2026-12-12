"""F1 (My Shelf): the pages. Signed-in only, except the shared page and card (an unguessable, revocable link)."""

import datetime
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone, translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext
from django.views.decorators.http import require_POST

from skin.ingredients import service as checker
from skin.ingredients.parse import MAX_INCI_CHARS
from skin.throttles import client_ident, rate_allowed

from . import services
from .models import ROUTINES, STEPS, MyAvoidListEntry, PatchTest, Shelf, ShelfItem

TOKEN = re.compile(r"[A-Za-z0-9_-]{16,64}")
# Security L1: Postgres refuses NUL in text; control characters (not tab or newline) never reach the database.
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
SHARED_VIEWS_PER_HOUR = 120
CARDS_PER_HOUR = 60


def _consent_first(request):
    """None when the user agreed to the current My Shelf text; else a redirect back to the page with a message."""
    if services.has_consent(request.user):
        return None
    messages.error(request, gettext("Please read and agree to the My Shelf text first."))
    return redirect("shelf")


def _choice(value, allowed, default):
    return value if value in allowed else default


def _context(request, share_link=""):
    consent = services.has_consent(request.user)
    context = {"consent_needed": not consent, "consent_version": services.SHELF_CONSENT_VERSION, "steps": STEPS,
               "routines": ROUTINES, "share_link": share_link, "max_items": services.MAX_ITEMS,
               "today": timezone.localdate().isoformat(), "patch_days": services.PATCH_DAYS, "patch_source": services.PATCH_SOURCE}
    if consent:
        shelf = services.get_shelf(request.user)
        query = request.GET.get("q", "")
        context.update(analysis=services.analyse(request.user), share_on=shelf.share_on, query=query,
                       results=checker.search_products(query)["products"] if query else [])
    return context


@login_required
def shelf_page(request):
    return render(request, "shelf/shelf.html", _context(request))


@login_required
@require_POST
def shelf_consent(request):
    if request.POST.get("consent") == "yes" and request.POST.get("consent_version") == services.SHELF_CONSENT_VERSION:
        services.give_consent(request.user)
    elif request.POST.get("consent") == "yes":
        # SEC-1 LOW-1: the page showed an older text (a tab left open across a change): show the current text again.
        messages.error(request, gettext("The My Shelf text has changed since this page was opened. Please read it again."))
    else:
        messages.error(request, gettext("Please tick the box to agree to the My Shelf text."))
    return redirect("shelf")


def _lock_shelf(request):
    """Security L2, Django review L2: hold the user's shelf row so two posts at once can't both pass a limit (inside atomic)."""
    Shelf.objects.select_for_update().filter(user=request.user).first()


def _room_left(request):
    _lock_shelf(request)
    if ShelfItem.objects.filter(user=request.user).count() < services.MAX_ITEMS:
        return True
    messages.error(request, gettext("Your shelf is full (%(count)s products). Remove one to add another.") % {"count": services.MAX_ITEMS})
    return False


@login_required
@require_POST
def shelf_add_product(request):
    from skin.checker_views import visible_products    # local: the checker views import the skin views
    if (blocked := _consent_first(request)) is not None:
        return blocked
    try:
        pk = int(request.POST.get("product", ""))
    except ValueError:
        raise Http404
    product = get_object_or_404(visible_products(), pk=pk)
    with transaction.atomic():
        added = _room_left(request) and ShelfItem.objects.create(
            user=request.user, product=product, name=services.product_name(product),
            step=services.CATEGORY_STEPS.get(product.category_id, "other"),
            routine=_choice(request.POST.get("routine"), services.ROUTINE_KEYS, "both"))
    if added:
        messages.success(request, gettext("Added to My Shelf."))
    return redirect("shelf")


@login_required
@require_POST
def shelf_add_list(request):
    if (blocked := _consent_first(request)) is not None:
        return blocked
    name, inci = (CONTROL.sub("", request.POST.get(field, "")).strip() for field in ("name", "inci"))
    if not (0 < len(name) <= services.NAME_MAX_CHARS and 0 < len(inci) <= MAX_INCI_CHARS):
        messages.error(request, gettext("Give the product a name (up to %(name)s characters) and paste its ingredient list "
                                        "(up to %(inci)s characters).") % {"name": services.NAME_MAX_CHARS, "inci": MAX_INCI_CHARS})
        return redirect("shelf")
    with transaction.atomic():
        added = _room_left(request) and ShelfItem.objects.create(
            user=request.user, name=name, inci_text=inci, step=_choice(request.POST.get("step"), services.STEP_KEYS, "other"),
            routine=_choice(request.POST.get("routine"), services.ROUTINE_KEYS, "both"))
    if added:
        messages.success(request, gettext("Added to My Shelf."))
    return redirect("shelf")


@login_required
@require_POST
def shelf_item(request, pk):
    item = get_object_or_404(ShelfItem, pk=pk, user=request.user)
    if (blocked := _consent_first(request)) is not None:
        return blocked
    item.routine = _choice(request.POST.get("routine"), services.ROUTINE_KEYS, item.routine)
    item.step = _choice(request.POST.get("step"), services.STEP_KEYS, item.step)
    opened = request.POST.get("opened_on", "").strip()
    if not opened:
        item.opened_on = None
    else:
        try:
            day = datetime.date.fromisoformat(opened)
        except ValueError:
            day = None
        if day is None or day > timezone.localdate() or day.year < 2000:
            messages.error(request, gettext("The opened date must be a real date, not in the future."))
        else:
            item.opened_on = day
    item.save(update_fields=["routine", "step", "opened_on", "updated_at"])
    return redirect("shelf")


@login_required
@require_POST
def shelf_item_remove(request, pk):
    get_object_or_404(ShelfItem, pk=pk, user=request.user).delete()
    messages.success(request, gettext("Removed from My Shelf."))
    return redirect("shelf")


@login_required
@require_POST
def shelf_item_reacted(request, pk):
    """F2: "I reacted to this" (or undo it)."""
    item = get_object_or_404(ShelfItem, pk=pk, user=request.user)
    if (blocked := _consent_first(request)) is not None:
        return blocked
    item.reacted = request.POST.get("reacted") == "yes"
    item.save(update_fields=["reacted", "updated_at"])
    return redirect("shelf")


def _back(request, default="shelf"):
    """Back to the page the form was on (the ingredient page or the shelf), only within this site."""
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(target)
    return redirect(default)


@login_required
@require_POST
def shelf_avoid_add(request):
    """F2: add an ingredient (a known key) to my avoid list."""
    if (blocked := _consent_first(request)) is not None:
        return blocked
    key = request.POST.get("key", "").strip()
    if not services.known_ingredient(key):
        messages.error(request, gettext("We don't know that ingredient."))
        return _back(request)
    with transaction.atomic():
        _lock_shelf(request)
        full = MyAvoidListEntry.objects.filter(user=request.user).count() >= services.MAX_AVOID
        if not full:
            MyAvoidListEntry.objects.get_or_create(user=request.user, ingredient_key=key)
    if full:
        messages.error(request, gettext("Your avoid list is full (%(count)s ingredients). Remove one to add another.")
                       % {"count": services.MAX_AVOID})
    else:
        messages.success(request, gettext("Added to your avoid list. The checker will show it as “Use with care”."))
    return _back(request)


@login_required
@require_POST
def shelf_avoid_remove(request, pk):
    get_object_or_404(MyAvoidListEntry, pk=pk, user=request.user).delete()
    messages.success(request, gettext("Removed from your avoid list."))
    return redirect("shelf")


@login_required
@require_POST
def shelf_patch(request, pk):
    """F2: the patch-test tracker: start, record the outcome, or clear it. No reminders."""
    item = get_object_or_404(ShelfItem, pk=pk, user=request.user)
    if (blocked := _consent_first(request)) is not None:
        return blocked
    action = request.POST.get("action")
    test = PatchTest.objects.filter(user=request.user, item=item).first()
    if action == "start":
        if services.has_safety_warning(item):
            # Healthcare review H1: never a patch test of a banned or medicine-level product.
            messages.error(request, gettext("This product has a safety warning, so we don't offer a patch test for it."))
        elif test is None:
            PatchTest.objects.create(user=request.user, item=item, started_on=timezone.localdate())
    elif action == "fine" and test is not None and services.patch_day(test) >= services.PATCH_DAYS:
        # Healthcare review L2: "No reaction" only once the days are done.
        PatchTest.objects.filter(pk=test.pk).update(outcome="fine")
    elif action == "reacted" and test is not None:
        # Security I1: only a patch test that exists marks the product.
        PatchTest.objects.filter(pk=test.pk).update(outcome="reacted")
        item.reacted = True
        item.save(update_fields=["reacted", "updated_at"])
    elif action == "clear":
        PatchTest.objects.filter(user=request.user, item=item).delete()
    return redirect("shelf")


@login_required
@require_POST
def shelf_delete(request):
    services.delete_shelf_data(request.user)
    messages.success(request, gettext("Everything on My Shelf has been deleted."))
    return redirect("shelf")


@login_required
@require_POST
def shelf_share(request):
    if request.POST.get("action") == "off":
        shelf = services.get_shelf(request.user)
        if shelf is not None:
            services.share_off(shelf)
        messages.success(request, gettext("Sharing is off. The old link no longer works."))
        return redirect("shelf")
    if (blocked := _consent_first(request)) is not None:
        return blocked
    token = services.new_share_link(services.get_shelf(request.user))
    # Only the link's fingerprint is stored, so the link is shown once, on this answer.
    return render(request, "shelf/shelf.html", _context(request, share_link=request.build_absolute_uri(f"/shelf/s/{token}/")))


def _shared_or_404(request, token, scope, limit):
    if not TOKEN.fullmatch(token or ""):
        raise Http404
    if not rate_allowed(f"{scope}:{client_ident(request)}", limit, 3600):
        response = HttpResponse(gettext("Too many requests. Try again later."), status=429, content_type="text/plain; charset=utf-8")
        response["Retry-After"] = "3600"
        return None, response
    shelf = services.shared_shelf(token)
    if shelf is None:
        raise Http404
    return shelf, None


def _private_headers(response):
    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    response["Referrer-Policy"] = "no-referrer"        # the link never leaks to a source page through Referer
    return response


def shelf_shared(request, token):
    """The shared routine: product names, the suggested order and the clash notes. Never profile data, dates or reactions."""
    shelf, limited = _shared_or_404(request, token, "shelf-shared", SHARED_VIEWS_PER_HOUR)
    if limited:
        return limited
    context = {**services.shared_analysis(shelf), "token": token}
    return _private_headers(render(request, "shelf/shared.html", context))


def shelf_shared_card(request, token):
    from growth import cards               # local: Pillow only loads when a card is drawn
    shelf, limited = _shared_or_404(request, token, "shelf-card", CARDS_PER_HOUR)
    if limited:
        return limited
    lang = translation.get_language()
    if lang == "bn" and not cards.bangla_supported():
        lang = "en"                        # no shaping engine: an English card, never broken Bangla
    with translation.override(lang):
        analysis = services.shared_analysis(shelf)
        lines = [(gettext("Morning"), " → ".join(analysis["order"]["morning"]) or "—"),
                 (gettext("Night"), " → ".join(analysis["order"]["night"]) or "—"),
                 (gettext("Clash notes"), "; ".join(n["title"] for n in analysis["notes"]) or gettext("none found"))]
        # Healthcare review L4: the card keeps "provisional, not medical advice" with it.
        png = cards.render("skin", "wide", gettext("My routine"), lines, "Fashion AI · " + gettext("Provisional notes, not medical advice"))
    response = HttpResponse(png, content_type="image/png")
    response["Content-Language"] = lang
    return _private_headers(response)
