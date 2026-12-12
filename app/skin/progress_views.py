"""DF-2: "My skin progress", the signed-in user's own camera scans over time (skin.progress does the words and the chart)."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from . import progress
from .models import CameraScan


@login_required
def skin_progress(request):
    # One query: the user's own scans only (never a session's or another user's), newest first, capped.
    rows = list(CameraScan.objects.filter(user=request.user).order_by("-created_at")
                .values("measurement_version", "bands", "created_at")[:progress.MAX_SCANS])
    response = render(request, "skin_profile/progress.html", {
        "summary": progress.summarise(rows), "texts": progress.texts(), "signal_names": progress.signal_names(),
        "chart": {"width": progress.WIDTH, "height": progress.HEIGHT, "left": progress.PLOT_LEFT, "right": progress.PLOT_RIGHT,
                  "levels": [(progress.LEVEL_Y[n], label) for n, label in enumerate(progress.band_names())]},
    })
    response["Cache-Control"] = "no-store"         # personal
    return response
