from django.shortcuts import render

from .sections import sections


def fashion_home(request):
    """FA-1: the Fashion landing page (open to everyone, like the skin form)."""
    return render(request, "fashion/home.html", {"sections": sections()})
