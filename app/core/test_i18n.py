"""
I18N-1: English and বাংলা.

- every catalogue entry has a Bangla draft (never an empty string), with the
  same placeholders and HTML tags as the English;
- the committed .mo files match the .po sources (CI has no gettext to rebuild them);
- the switch sets the language, pages and the API answer in it, and the JS
  catalogue serves the quiz and camera text;
- anything not in the catalogue falls back to English.
"""

import json
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation

LOCALE_DIR = Path(settings.BASE_DIR) / "locale" / "bn" / "LC_MESSAGES"
PLACEHOLDER = re.compile(r"%\(\w+\)s")
TAG = re.compile(r"</?[a-z]+")


def _unquote(text):
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(nxt, nxt))
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def read_po(path):
    """Entries of a .po file as dicts: msgid, msgid_plural, msgstr (list). The header entry is skipped."""
    entries, current, key = [], None, None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r'^(msgid_plural|msgid|msgstr(?:\[(\d+)\])?)\s+"(.*)"$', line)
        if match:
            field, value = match.group(1), _unquote(match.group(3))
            if field == "msgid":
                current = {"msgid": value, "msgid_plural": None, "msgstr": []}
                entries.append(current)
                key = ("msgid", None)
            elif field == "msgid_plural":
                current["msgid_plural"] = value
                key = ("msgid_plural", None)
            else:
                current["msgstr"].append(value)
                key = ("msgstr", len(current["msgstr"]) - 1)
        elif line.startswith('"') and current is not None:
            value = _unquote(line[1:-1])
            if key[0] == "msgstr":
                current["msgstr"][key[1]] += value
            else:
                current[key[0]] += value
    return [e for e in entries if e["msgid"]]


class ResetLanguageMixin:
    """Leave no language active after a test.

    LocaleMiddleware activates the request's language (cookie or Accept-Language) on the
    test thread and never deactivates it, so a request in Bangla here leaked "bn" into
    later tests (e.g. skin.tests.test_camera.JsParityTests compares lazy strings).
    """

    def setUp(self):
        super().setUp()
        self.addCleanup(translation.deactivate)


class CatalogueTest(ResetLanguageMixin, TestCase):
    def test_every_entry_has_a_bangla_draft_with_the_same_placeholders_and_tags(self):
        for domain in ("django", "djangojs"):
            entries = read_po(LOCALE_DIR / f"{domain}.po")
            self.assertGreater(len(entries), 20, domain)
            for entry in entries:
                with self.subTest(domain=domain, msgid=entry["msgid"][:60]):
                    self.assertTrue(entry["msgstr"] and all(s.strip() for s in entry["msgstr"]), "empty translation")
                    source = entry["msgid"] + (entry["msgid_plural"] or "")
                    for text in entry["msgstr"]:
                        self.assertEqual(set(PLACEHOLDER.findall(text)), set(PLACEHOLDER.findall(source)))
                        self.assertEqual(sorted(TAG.findall(text)), sorted(TAG.findall(entry["msgid"])))

    def test_compiled_catalogue_matches_the_po_file(self):
        for entry in read_po(LOCALE_DIR / "django.po"):
            with self.subTest(msgid=entry["msgid"][:60]), translation.override("bn"):
                if entry["msgid_plural"]:
                    self.assertEqual(translation.ngettext(entry["msgid"], entry["msgid_plural"], 1), entry["msgstr"][0])
                    self.assertEqual(translation.ngettext(entry["msgid"], entry["msgid_plural"], 5), entry["msgstr"][1])
                else:
                    self.assertEqual(translation.gettext(entry["msgid"]), entry["msgstr"][0], "run compilemessages")

    def test_missing_strings_fall_back_to_english(self):
        with translation.override("bn"):
            self.assertEqual(translation.gettext("A sentence that is not in the catalogue."), "A sentence that is not in the catalogue.")


@override_settings(SECURE_SSL_REDIRECT=False)
class LanguageSwitchTest(ResetLanguageMixin, TestCase):
    def test_english_is_the_default(self):
        page = self.client.get(reverse("home"))
        self.assertContains(page, '<html lang="en"')
        self.assertContains(page, "How It Works")

    def test_switch_sets_the_cookie_and_pages_follow_it(self):
        response = self.client.post(reverse("set_language"), {"language": "bn", "next": reverse("home")})
        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)
        self.assertEqual(response.cookies[settings.LANGUAGE_COOKIE_NAME].value, "bn")
        page = self.client.get(reverse("home"))
        self.assertContains(page, '<html lang="bn"')
        self.assertContains(page, "কীভাবে কাজ করে")
        self.assertContains(page, 'data-testid="language-switch"')

    def test_switch_refuses_an_outside_next_url(self):
        response = self.client.post(reverse("set_language"), {"language": "bn", "next": "https://evil.example/"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")

    def test_js_catalogue_cache_is_per_language(self):
        url = reverse("javascript-catalog")
        english = self.client.get(url, HTTP_ACCEPT_LANGUAGE="en").content
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "bn"
        bangla = self.client.get(url).content
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        english_again = self.client.get(url).content
        self.assertNotEqual(english, bangla)
        self.assertIn(json.dumps("ক্যামেরা চেক").encode(), bangla)
        self.assertNotIn(json.dumps("ক্যামেরা চেক").encode(), english_again)

    def test_language_cookie_is_http_only(self):
        response = self.client.post(reverse("set_language"), {"language": "bn", "next": "/"})
        self.assertTrue(response.cookies[settings.LANGUAGE_COOKIE_NAME]["httponly"])

    def test_questionnaire_in_bangla_including_the_pregnancy_step(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "bn"
        page = self.client.get(reverse("skin_form"))
        self.assertContains(page, "আপনি কি এখন গর্ভবতী, অথবা শিশুকে বুকের দুধ খাওয়াচ্ছেন?")
        self.assertContains(page, 'data-testid="language-switch"')
        self.assertContains(page, reverse("javascript-catalog"))

    def test_js_catalogue_serves_quiz_and_camera_text(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "bn"
        catalogue = self.client.get(reverse("javascript-catalog"))
        self.assertEqual(catalogue.status_code, 200)
        text = catalogue.content.decode("utf-8")
        self.assertIn(json.dumps("ক্যামেরা চেক"), text)
        self.assertIn(json.dumps("%(total)sটির মধ্যে ধাপ %(n)s"), text)
        self.assertIn("max-age=3600", catalogue["Cache-Control"])

    def test_api_answers_in_the_accept_language(self):
        url = reverse("api_quiz_step")
        bangla = self.client.post(url, {"step": "not-a-step"}, content_type="application/json", HTTP_ACCEPT_LANGUAGE="bn")
        self.assertEqual(bangla.status_code, 400)
        self.assertEqual(bangla.json()["detail"], "অজানা ধাপ।")
        english = self.client.post(url, {"step": "not-a-step"}, content_type="application/json", HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(english.json()["detail"], "Unknown step.")


class ReviewFollowUpTest(ResetLanguageMixin, TestCase):
    """I18N-1 reviews: camera hints, placeholder, purge warning, switch only on GET pages."""

    def test_live_camera_hints_go_through_the_catalogue(self):
        source = (Path(settings.BASE_DIR) / "static" / "skin" / "camera" / "capture.js").read_text(encoding="utf-8")
        self.assertIn("qualityText(problems[0])", source)
        self.assertNotIn("M.QUALITY_MESSAGES[problems[0]]", source)
        entries = {e["msgid"] for e in read_po(LOCALE_DIR / "djangojs.po")}
        self.assertIn("The photo is too dark. Face a window or a bright light and try again.", entries)

    def test_free_text_placeholder_is_translated(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "bn"
        page = self.client.get(reverse("skin_form"))
        self.assertContains(page, "উদাহরণ: দুপুরের মধ্যে")

    def test_purge_warning_tells_the_user_when_to_stop(self):
        source = (Path(settings.BASE_DIR) / "templates" / "skin_profile" / "result.html").read_text(encoding="utf-8")
        # S8-11 C6 (owner decision 13) reworded it: new spots in new places, burning, redness, swelling or a rash mean stop.
        self.assertIn("stop the new product and let your skin settle", source)
        self.assertIn("See a doctor if your skin is still getting worse after 4 weeks", source)
        self.assertNotIn("It is normal. Do not stop.", source)

    def test_switch_is_hidden_on_pages_rendered_from_a_post(self):
        for name in ("confirm.html", "result.html"):
            source = (Path(settings.BASE_DIR) / "templates" / "skin_profile" / name).read_text(encoding="utf-8")
            self.assertIn("{% if request.method == 'GET' %}<div class=\"lang-switch-bar\">", source)
