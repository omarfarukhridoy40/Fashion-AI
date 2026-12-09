from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from . import services
from .forms import FashionProfileForm
from .models import FashionProfile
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
        prefilled = bool(request.POST.get("depth_prefill"))
    else:
        initial = services.form_initial(profile, request.user)
        form = FashionProfileForm(initial=initial)
        prefilled = profile is None and bool(initial.get("depth_prefill"))
    return render(request, "fashion/profile_form.html", services.form_context(form, prefilled))


@login_required
def fashion_profile_result(request):
    profile = FashionProfile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("fashion_profile")
    return render(request, "fashion/profile_result.html", {"profile": profile, "result": services.profile_result(profile)})
