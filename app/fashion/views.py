from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.translation import gettext
from django.views.decorators.http import require_POST
from django.urls import reverse

from . import labels, logic, services, shoe_services, shoes, suit_services
from .forms import FashionProfileForm
from .models import FashionProfile, SuitDesign
from .sections import sections


def fashion_home(request):
    """FA-1: the Fashion landing page (open to everyone, like the skin form)."""
    return render(request, "fashion/home.html", {"sections": sections()})


@login_required
def fashion_profile(request):
    """FA-2: build or edit the style profile (signed-in users; PROVISIONAL, no anonymous profiles)."""
    profile = FashionProfile.objects.filter(user=request.user).first()
    if request.method == "POST":
        form = FashionProfileForm(request.POST)
        if form.is_valid():
            services.save_profile(request.user, form.cleaned_data)
            return redirect("fashion_profile_result")
    else:
        form = FashionProfileForm(initial=services.form_initial(profile, request.user))
    prefilled = profile is None and services.camera_depth(request.user) is not None
    return render(request, "fashion/profile_form.html", services.form_context(form, prefilled))


@login_required
def fashion_planner(request):
    """FA-9: the season's capsule, what the user owns, and the next 3 things worth buying."""
    profile = FashionProfile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("fashion_profile")
    season = request.GET.get("season")
    if season not in logic.SEASONS:
        season = services.current_season()
    errors = {}
    if request.method == "POST":
        # A cleared number input posts "": that means none (review M1).
        raw = {key[len("owned_"):]: request.POST.get(key).strip() or 0 for key in request.POST if key.startswith("owned_")}
        errors = services.save_owned(profile, raw)
        if not errors:
            return redirect(f"{reverse('fashion_planner')}?season={season}#next")
    context = services.planner(profile, season)
    context.update(seasons=[{"key": key, "label": labels.SEASON[key]} for key in logic.SEASONS], errors=errors,
                   max_owned=logic.MAX_OWNED)
    return render(request, "fashion/planner.html", context, status=400 if errors else 200)


@login_required
@require_POST
def fashion_profile_delete(request):
    """Delete-my-data for fashion (security review H1): style profile and suit design. CSRF-protected, confirmed in the browser."""
    if services.delete_fashion_data(request.user):
        messages.success(request, gettext("Your style profile and suit design have been deleted."))
    else:
        messages.info(request, gettext("There was no fashion data to delete."))
    return redirect("fashion_home")


@login_required
def fashion_shoes(request):
    """FA-11: which shoes go with what, formal and casual, for the user's budget. The style profile is optional."""
    profile = FashionProfile.objects.filter(user=request.user).first()
    chosen = shoe_services.options(profile, request.GET)
    context = shoe_services.guide(profile, chosen)
    context.update(
        has_profile=profile is not None,
        genders=[(key, labels.GENDER[key]) for key in shoe_services.GENDERS],
        budgets=[(key, labels.BUDGET[key]) for key in logic.BUDGETS],
        seasons=[(key, labels.SEASON[key]) for key in logic.SEASONS],
        kinds=[("", labels.SHOE_ALL)] + [(key, labels.SHOE_KIND[key]) for key in shoes.KINDS],
    )
    return render(request, "fashion/shoes.html", context)


@login_required
def fashion_suit(request):
    """FA-10: the Suit Studio. Guided suggestion, a clickable SVG picture, measurements, then the tailor sheet."""
    if request.method == "POST":
        form = suit_services.build_form(request.user, data=request.POST)
        if form.is_valid():
            suit_services.save(request.user, form.cleaned_data)
            return redirect("fashion_suit_sheet")
    else:
        occasion = request.GET.get("occasion")
        valid = occasion in suit_services.content()["rules"]["occasion"]
        form = suit_services.build_form(request.user, occasion=occasion if valid else None)
    status = 400 if form.is_bound else 200
    return render(request, "fashion/suit.html", suit_services.page_context(request.user, form), status=status)


@login_required
def fashion_suit_sheet(request):
    """FA-10: the printable tailor sheet, in English and Bangla."""
    design = SuitDesign.objects.filter(user=request.user).first()
    if design is None:
        return redirect("fashion_suit")
    return render(request, "fashion/tailor_sheet.html", {"sheet": suit_services.tailor_sheet(design)})


@login_required
def fashion_profile_result(request):
    profile = FashionProfile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("fashion_profile")
    return render(request, "fashion/profile_result.html", {"profile": profile, "result": services.profile_result(profile)})
