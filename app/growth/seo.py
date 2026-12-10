"""GR-3: occasion landing pages, sitemap.xml and robots.txt."""

import json
from xml.sax.saxutils import escape, quoteattr

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.utils.safestring import mark_safe
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from .occasions import OCCASIONS, TOOL_LINKS

LANGS = ("en", "bn")
OG_LOCALE = {"en": "en_US", "bn": "bn_BD"}


def occasion_url(slug, lang):
    return reverse("occasion_bn" if lang == "bn" else "occasion", args=[slug])


def _ld_json(data):
    """JSON-LD for a <script type="application/ld+json"> block, safe inside HTML."""
    text = json.dumps(data, ensure_ascii=False)
    return mark_safe(text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def page_payload(slug, lang):
    page = OCCASIONS[slug][lang]
    return {"slug": slug, "lang": lang, "url": settings.SITE_URL + occasion_url(slug, lang), **page,
            "sections": [{"heading": h, "points": list(points)} for h, points in page["sections"]],
            "tools": [{"url": settings.SITE_URL + reverse(name), "label": labels[lang]} for name, labels in TOOL_LINKS],
            "alternates": {code: settings.SITE_URL + occasion_url(slug, code) for code in LANGS}}


@require_GET
def occasion(request, slug, lang="en"):
    """
    The page in the URL's language, whatever the language cookie says (one URL per language, for hreflang).
    Review H1: not publicly cacheable, because the nav shows the signed-in user's name.
    """
    if slug not in OCCASIONS:
        raise Http404
    payload = page_payload(slug, lang)
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": payload["title"], "description": payload["description"],
              "inLanguage": lang, "url": payload["url"], "mainEntityOfPage": payload["url"], "about": payload["keyword"]}
    with translation.override(lang):
        response = render(request, "growth/occasion.html", {
            "page": payload, "og_locale": OG_LOCALE[lang], "og_locale_alt": OG_LOCALE["bn" if lang == "en" else "en"],
            "schema": _ld_json(schema), "others": [{"slug": s, "title": OCCASIONS[s][lang]["h1"], "url": occasion_url(s, lang)}
                                                   for s in OCCASIONS if s != slug]})
    response["Content-Language"] = lang
    return response


@require_GET
@cache_control(public=True, max_age=3600)
def sitemap(request):
    pages = [reverse(name) for name in ("home", "skin_form", "fashion_home", "doctor_list")]
    site = settings.SITE_URL                    # review M2: everything is XML-escaped (SITE_URL comes from the environment)
    rows = [f"<url><loc>{escape(site + path)}</loc></url>" for path in pages]
    for slug in OCCASIONS:
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href={quoteattr(site + occasion_url(slug, code))}/>' for code in LANGS)
        links += f'<xhtml:link rel="alternate" hreflang="x-default" href={quoteattr(site + occasion_url(slug, "en"))}/>'
        rows += [f"<url><loc>{escape(site + occasion_url(slug, code))}</loc>{links}</url>" for code in LANGS]
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(rows) + "</urlset>\n")
    return HttpResponse(body, content_type="application/xml; charset=utf-8")


ROBOTS_DISALLOW = ("/admin/", "/api/", "/go/", "/r/", "/share/", "/challenge/", "/users/", "/bookings/", "/doctor/", "/skin/confirm/")


@require_GET
@cache_control(public=True, max_age=86400)
def robots(request):
    lines = ["User-agent: *"] + [f"Disallow: {path}" for path in ROBOTS_DISALLOW] + ["", f"Sitemap: {settings.SITE_URL}{reverse('sitemap')}", ""]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
