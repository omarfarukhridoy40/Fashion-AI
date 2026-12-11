"""
HD-5 (Sprint 7): friendly error pages, in English and Bangla, and JSON for the API.

The pages use one small standalone template (templates/errors/page.html) with no navigation and no user data, so
they still render when the database is down (the 500 page is drawn without context processors). Anything under
/api/ answers JSON in the API's error shape: {"detail": ..., "code": ...}.
"""

import logging

from django.http import HttpResponse, JsonResponse
from django.template import loader
from django.utils.html import escape
from django.utils.translation import get_language, gettext as _

logger = logging.getLogger(__name__)

API_PREFIX = "/api/"


def _is_api(request):
    return request is not None and request.path.startswith(API_PREFIX)


def _page(status, title, message, retry_after=None):
    lang = get_language() or "en"
    context = {"status": status, "title": title, "message": message, "LANGUAGE_CODE": lang}
    try:
        html = loader.get_template("errors/page.html").render(context)       # no request: no context processors, no DB
    except Exception:  # noqa: BLE001 - HD-5 review M5: the error page itself must never fail (e.g. a missing static manifest entry)
        logger.exception("error page template failed; plain fallback used")
        html = (f'<!DOCTYPE html><html lang="{escape(lang)}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, '
                f'initial-scale=1"><title>{escape(title)}</title></head><body><main id="main"><h1>{escape(title)}</h1><p>{escape(message)}</p>'
                f'<p><a href="/">Fashion AI</a></p></main></body></html>')
    response = HttpResponse(html, status=status, content_type="text/html; charset=utf-8")
    response["Cache-Control"] = "no-store"
    if retry_after:
        response["Retry-After"] = str(retry_after)
    return response


def _json(status, detail, code):
    return JsonResponse({"detail": detail, "code": code}, status=status)


def page_not_found(request, exception=None):
    if _is_api(request):
        return _json(404, "Not found.", "not_found")
    return _page(404, _("We can't find that page"),
                 _("The link may be old or mistyped. Start again from the home page."))


def permission_denied(request, exception=None):
    if _is_api(request):
        return _json(403, "You do not have permission to perform this action.", "permission_denied")
    return _page(403, _("You don't have access to this page"),
                 _("If you think you should, log in with the right account and try again."))


def bad_request(request, exception=None):
    if _is_api(request):
        return _json(400, "Bad request.", "bad_request")
    return _page(400, _("Something about that request wasn't right"), _("Go back and try again."))


def server_error(request):
    if _is_api(request):
        return _json(500, "Something went wrong on our side. Please try again.", "server_error")
    return _page(500, _("Something went wrong"),
                 _("It's our fault, not yours. Please try again in a minute."))


def csrf_failure(request, reason=""):
    if _is_api(request):
        return _json(403, "CSRF check failed. Reload and try again.", "csrf_failed")
    return _page(403, _("This form has expired"),
                 _("For your safety, forms stop working after a while. Go back, reload the page and send it again."))


def too_many_requests(request, retry_after=None):
    """A friendly 429 for the web forms' own limits (login, sign-up, booking, payment). retry_after: seconds (HD-5 review L7)."""
    if _is_api(request):
        response = _json(429, "Request was throttled.", "throttled")
        if retry_after:
            response["Retry-After"] = str(retry_after)
        return response
    return _page(429, _("Too many attempts. Please wait a while and try again."),
                 _("Try again in a few minutes. This limit protects your account."), retry_after)
