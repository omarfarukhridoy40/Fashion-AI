"""
HD-5 (Sprint 7): friendly error pages, in English and Bangla, and JSON for the API.

The pages use one small standalone template (templates/errors/page.html) with no navigation and no user data, so
they still render when the database is down (the 500 page is drawn without context processors). Anything under
/api/ answers JSON in the API's error shape: {"detail": ..., "code": ...}.
"""

from django.http import JsonResponse
from django.template import loader
from django.utils.translation import get_language, gettext as _

API_PREFIX = "/api/"


def _is_api(request):
    return request is not None and request.path.startswith(API_PREFIX)


def _page(status, title, message, request=None):
    context = {"status": status, "title": title, "message": message, "LANGUAGE_CODE": get_language() or "en"}
    html = loader.get_template("errors/page.html").render(context)       # no request: no context processors, no DB
    response = _html(html, status)
    response["Cache-Control"] = "no-store"
    return response


def _html(html, status):
    from django.http import HttpResponse

    return HttpResponse(html, status=status, content_type="text/html; charset=utf-8")


def _json(status, detail, code):
    return JsonResponse({"detail": detail, "code": code}, status=status)


def page_not_found(request, exception=None):
    if _is_api(request):
        return _json(404, "Not found.", "not_found")
    return _page(404, _("We can't find that page"),
                 _("The link may be old or mistyped. Start again from the home page."), request)


def permission_denied(request, exception=None):
    if _is_api(request):
        return _json(403, "You do not have permission to perform this action.", "permission_denied")
    return _page(403, _("You don't have access to this page"),
                 _("If you think you should, log in with the right account and try again."), request)


def bad_request(request, exception=None):
    if _is_api(request):
        return _json(400, "Bad request.", "bad_request")
    return _page(400, _("Something about that request wasn't right"), _("Go back and try again."), request)


def server_error(request):
    if _is_api(request):
        return _json(500, "Something went wrong on our side. Please try again.", "server_error")
    return _page(500, _("Something went wrong"),
                 _("It's our fault, not yours. Please try again in a minute."), request)


def csrf_failure(request, reason=""):
    if _is_api(request):
        return _json(403, "CSRF check failed. Reload and try again.", "csrf_failed")
    return _page(403, _("This form has expired"),
                 _("For your safety, forms stop working after a while. Go back, reload the page and send it again."), request)


def too_many_requests(request):
    """A friendly 429 for the web forms' own limits (login, sign-up, booking, payment)."""
    if _is_api(request):
        return _json(429, "Request was throttled.", "throttled")
    return _page(429, _("Too many attempts. Please wait a while and try again."),
                 _("Try again in a few minutes. This limit protects your account."), request)
