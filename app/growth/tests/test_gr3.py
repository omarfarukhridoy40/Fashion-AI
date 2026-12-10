"""GR-3: occasion landing pages (en/bn), the owner's SEO rules, hreflang, Open Graph, schema.org, sitemap and robots."""

import json
import re

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from growth.occasions import BANNED_WORDS, OCCASIONS, TOOL_LINKS
from growth.seo import occasion_url


def all_text(page):
    parts = [page["title"], page["description"], page["h1"], page["intro"]]
    for heading, points in page["sections"]:
        parts += [heading, *points]
    return " ".join(parts)


class SeoRulesTest(SimpleTestCase):
    def test_three_pages_in_both_languages(self):
        self.assertEqual(set(OCCASIONS), {"eid-look", "wedding-guest", "winter-capsule"})
        for slug, page in OCCASIONS.items():
            self.assertEqual(set(page), {"en", "bn"}, slug)

    def test_titles_start_with_the_keyword(self):
        for slug, page in OCCASIONS.items():
            for lang, data in page.items():
                self.assertTrue(data["title"].lower().startswith(data["keyword"].lower()), (slug, lang))

    def test_descriptions_are_120_to_140_characters_without_the_brand(self):
        for slug, page in OCCASIONS.items():
            for lang, data in page.items():
                self.assertTrue(120 <= len(data["description"]) <= 140, (slug, lang, len(data["description"])))
                self.assertNotIn("fashion ai", data["description"].lower())

    def test_no_banned_words(self):
        for slug, page in OCCASIONS.items():
            text = all_text(page["en"]).lower()
            for word in BANNED_WORDS:
                self.assertIsNone(re.search(rf"\b{word}", text), (slug, word))


class OccasionPageTest(TestCase):
    def test_each_language_has_its_own_url_and_tags(self):
        for slug in OCCASIONS:
            for lang in ("en", "bn"):
                response = self.client.get(occasion_url(slug, lang))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response["Content-Language"], lang)
                html = response.content.decode()
                self.assertIn(f'<html lang="{lang}"', html)
                self.assertIn(OCCASIONS[slug][lang]["h1"], html)
                for code in ("en", "bn", "x-default"):
                    self.assertIn(f'hreflang="{code}"', html)
                self.assertIn('property="og:title"', html)
                self.assertIn(f'<meta name="description" content="{OCCASIONS[slug][lang]["description"]}">', html)
                for name, _labels in TOOL_LINKS:
                    self.assertIn(reverse(name), html)
                schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
                self.assertEqual((schema["@type"], schema["inLanguage"]), ("Article", lang))

    def test_the_url_language_wins_over_the_cookie(self):
        self.client.cookies["django_language"] = "en"
        self.assertContains(self.client.get(occasion_url("eid-look", "bn")), OCCASIONS["eid-look"]["bn"]["h1"])

    def test_unknown_page(self):
        self.assertEqual(self.client.get("/occasions/nope/").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/occasions/nope/").status_code, 404)


class SitemapRobotsTest(TestCase):
    def test_sitemap_lists_both_languages_with_alternates(self):
        body = self.client.get("/sitemap.xml").content.decode()
        for slug in OCCASIONS:
            self.assertIn(occasion_url(slug, "bn"), body)
        self.assertIn('hreflang="x-default"', body)
        self.assertIn(reverse("skin_form"), body)

    def test_robots(self):
        body = self.client.get("/robots.txt").content.decode()
        for path in ("/go/", "/admin/", "/api/", "/r/"):
            self.assertIn(f"Disallow: {path}", body)
        self.assertIn("Sitemap: ", body)


class OccasionApiTest(TestCase):
    def test_list_and_detail(self):
        items = self.client.get("/api/v1/occasions/", {"lang": "bn"}).json()["occasions"]
        self.assertEqual(len(items), 3)
        detail = self.client.get("/api/v1/occasions/winter-capsule/", {"lang": "bn"}).json()
        self.assertEqual(detail["lang"], "bn")
        self.assertEqual(len(detail["tools"]), 3)


class ReviewFollowUpTest(TestCase):
    """GR-3 review follow-up (H1, M2, M4, L2)."""

    def test_the_page_is_not_publicly_cached(self):
        from doctor.tests.helpers import make_user
        user = make_user(651)
        self.client.force_login(user)
        response = self.client.get(occasion_url("eid-look", "en"))
        self.assertNotIn("public", response.get("Cache-Control", ""))
        self.assertContains(response, f'href="{settings.SITE_URL}{occasion_url("eid-look", "bn")}" lang="bn"')   # switch: the other URL

    def test_json_ld_cannot_close_the_script(self):
        from growth.seo import _ld_json
        text = str(_ld_json({"x": "</script><b>&"}))
        self.assertNotIn("</script>", text)
        self.assertEqual(json.loads(text)["x"], "</script><b>&")

    def test_sitemap_is_well_formed_xml(self):
        from xml.etree import ElementTree
        root = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        self.assertEqual(len(root), 4 + 2 * len(OCCASIONS))
        self.assertEqual(self.client.get("/bn/occasions/nope/").status_code, 404)
