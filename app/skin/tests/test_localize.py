"""
I18N-2: the skin result in Bangla. The engine stays English (the corpus checks
it); skin/localize.py translates a copy at the view and API layer, from the
gettext catalogue (engine sentences) and the `*_bn` content columns.
"""

import re
import unicodedata

from django.test import Client
from django.urls import reverse
from django.utils import translation
from django.utils.translation import trans_real

from skin.content_sync import BANGLA_FIELDS
from skin.engine_msgids import PATTERNS, PHRASES
from skin.localize import localize, localize_text
from skin.management.commands.sync_engine_text import OUTPUT, build_engine_text, render_module
from skin import models as skin_models
from skin.views import _run_full_analysis

from .helpers import SeededTestCase, qd, with_consent

BENGALI = re.compile(r"[ঀ-৿]")
PLACEHOLDER = re.compile(r"%\(\w+\)s")
STANDARD = dict(after_wash="oily", after_hours="very_oily", pores="very_visible", flaky="no", reaction="fine",
                age_group="adult_28_35", experience="basic", sun_exposure="high_sun",
                concerns=["acne", "pigmentation"], skin_goals=["even_tone"])
PHASED = dict(STANDARD, reaction="burning", flaky="yes")
# Display text in the result. Codes (skin_type, mode, keys) are left out on purpose.
DISPLAY_PATHS = ("skin_story", "reasoning", "issues", "notes", "confidence.reasons")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)


def _get(result, path):
    for part in path.split("."):
        result = result.get(part) if isinstance(result, dict) else None
    return result


class EngineMsgidsTest(SeededTestCase):
    def test_generated_msgids_match_the_engine(self):
        phrases, patterns = build_engine_text()
        self.assertEqual(OUTPUT.read_text(encoding="utf-8"), render_module(phrases, patterns),
                         "engine wording changed: run `python manage.py sync_engine_text` and add the Bangla")

    def test_every_engine_sentence_has_bangla(self):
        # Ingredient names stay in English script, so "translated" means "in the catalogue".
        catalogue = trans_real.translation("bn")._catalog
        missing = [text for text in list(PHRASES) + [msgid for msgid, _regex in PATTERNS] if not catalogue.get(text)]
        self.assertEqual(missing, [])

    def test_pattern_placeholders_survive_translation(self):
        with translation.override("bn"):
            for msgid, _regex in PATTERNS:
                self.assertEqual(sorted(PLACEHOLDER.findall(translation.gettext(msgid))), sorted(PLACEHOLDER.findall(msgid)), msgid)


class BanglaContentTest(SeededTestCase):
    def test_every_seeded_content_text_has_bangla(self):
        missing = []
        for model_name, fields in BANGLA_FIELDS:
            for row in getattr(skin_models, model_name).objects.all():
                for field in fields:
                    if (getattr(row, field) or "").strip() and not getattr(row, f"{field}_bn").strip():
                        missing.append(f"{model_name}.{field}: {getattr(row, field)[:50]}")
        self.assertEqual(missing, [])

    def test_admin_edit_of_bangla_is_used_at_once(self):
        ingredient = skin_models.Ingredient.objects.get(key="niacinamide")
        ingredient.why_bn = "পরীক্ষার লেখা"
        ingredient.save()
        self.assertEqual(localize_text(ingredient.why, "bn"), "পরীক্ষার লেখা")


class LocalizeResultTest(SeededTestCase):
    def _result(self, **fields):
        result = _run_full_analysis(qd(**fields))
        self.assertFalse(result.get("error"), result)
        return result

    def test_english_returns_the_result_unchanged(self):
        result = self._result(**STANDARD)
        self.assertIs(localize(result, "en"), result)

    def test_bangla_translates_display_text_and_keeps_codes(self):
        result = self._result(**STANDARD)
        story = result["skin_story"]
        bangla = localize(result, "bn")
        self.assertEqual(result["skin_story"], story, "the saved English result must not change")
        self.assertRegex(bangla["skin_story"], BENGALI)
        self.assertEqual(bangla["skin_type"], result["skin_type"])
        self.assertEqual(bangla["recommendation"]["mode"], result["recommendation"]["mode"])
        self.assertEqual(bangla["recommendation"].get("ingredient_keys"), result["recommendation"].get("ingredient_keys"))

    def test_display_text_is_all_bangla_for_standard_and_phased_plans(self):
        for profile in (STANDARD, PHASED):
            bangla = localize(self._result(**profile), "bn")
            english = [text for path in DISPLAY_PATHS for text in _strings(_get(bangla, path)) if text.strip() and not BENGALI.search(text)]
            self.assertEqual(english, [], profile)

    def test_routine_steps_are_translated(self):
        bangla = localize(self._result(**STANDARD), "bn")
        steps = [step for key in ("morning", "night") for step in bangla["recommendation"].get(key, [])]
        self.assertTrue(steps)
        for step in steps:
            self.assertRegex(step["instruction"], BENGALI, step)


class BanglaKeywordTest(SeededTestCase):
    def _run(self, text):
        result = _run_full_analysis(qd(**STANDARD, plain_text_input=text))
        self.assertFalse(result.get("error"), result)
        return result

    def test_bangla_pregnancy_word_switches_on_the_filter(self):
        for text in ("আমি এখন গর্ভবতী", "ami gorbhoboti", "I am trying to conceive"):
            result = self._run(text)
            self.assertTrue(result["pregnancy_filter"], text)
            self.assertEqual(result["pregnancy_sources"], ["text"], text)

    def test_bangla_red_flag_word_routes_to_a_doctor(self):
        self.assertIsNotNone(self._run("ব্রণে পুঁজ জমে আছে")["red_flag"])

    def test_decomposed_bangla_still_matches(self):
        # The precomposed letter U+09DF (য়) normalises to য + nukta, as the keyword is stored.
        typed = "মুখ খুব চুলকায়"
        self.assertNotEqual(typed, unicodedata.normalize("NFC", typed))
        matched = [item["maps_to"] for item in self._run(typed)["matched_keywords"]]
        self.assertIn("sensitivity", matched)


class BanglaPagesTest(SeededTestCase):
    def test_confirm_and_result_pages_in_bangla(self):
        client = Client()
        client.cookies["django_language"] = "bn"
        data = with_consent(qd(**STANDARD))
        confirm = client.post(reverse("skin_form"), data)
        self.assertEqual(confirm.status_code, 200)
        english_story = _run_full_analysis(qd(**STANDARD))["skin_story"]
        self.assertNotContains(confirm, english_story)
        data["confirmed"] = "true"
        page = client.post(reverse("confirm_result"), data)
        self.assertEqual(page.status_code, 200)
        self.assertRegex(page.content.decode(), BENGALI)
        self.assertNotContains(page, english_story)

    def test_api_result_follows_accept_language(self):
        client = Client()
        payload = dict(STANDARD, consent=True)
        url = reverse("api_skin_analyze")
        bangla = client.post(url, payload, content_type="application/json", HTTP_ACCEPT_LANGUAGE="bn").json()["result"]
        english = client.post(url, payload, content_type="application/json", HTTP_ACCEPT_LANGUAGE="en").json()["result"]
        self.assertRegex(bangla["skin_story"], BENGALI)
        self.assertNotRegex(english["skin_story"], BENGALI)
        self.assertEqual(bangla["skin_type"], english["skin_type"])


class SkinLabelFilterTest(SeededTestCase):
    def test_codes_get_labels_in_both_languages(self):
        from skin.templatetags.skin_labels import skin_label
        with translation.override("en"):
            self.assertEqual(str(skin_label("dark_circles")), "Dark circles")
            self.assertEqual(str(skin_label("Oily")), "Oily")
        with translation.override("bn"):
            self.assertEqual(str(skin_label("Oily")), "তৈলাক্ত")
            self.assertRegex(str(skin_label("Compromised Barrier")), BENGALI)
            self.assertEqual(str(skin_label("unknown_code")), "Unknown code")


class CorpusCoverageTest(SeededTestCase):
    """Every 10th corpus case: no English display text left except ingredient names."""

    def test_corpus_sample_is_all_bangla_apart_from_ingredient_names(self):
        import json
        from pathlib import Path

        from skin.db_access import get_bn_content_map, get_ingredient_db
        from skin.localize import SKIP_KEYS

        corpus = json.loads((Path(__file__).parent / "fixtures" / "engine_corpus.json").read_text(encoding="utf-8"))
        cases = corpus if isinstance(corpus, list) else corpus.get("cases", [])
        # Names kept in English script on purpose: ingredient labels, and content whose Bangla is the same text.
        names = {row["label"] for row in get_ingredient_db().values()}
        names |= {english for english, bangla in get_bn_content_map().items() if english == bangla}
        left = []

        def walk(value, key=""):
            if isinstance(value, str):
                if " " in value.strip() and re.search(r"[a-z]{3}", value) and not BENGALI.search(value) \
                        and key not in SKIP_KEYS and value not in names and "(" not in value:
                    left.append((key, value[:80]))
            elif isinstance(value, dict):
                for item_key, item in value.items():
                    walk(item, item_key)
            elif isinstance(value, list):
                for item in value:
                    walk(item, key)

        for case in cases[::10]:
            result = _run_full_analysis(qd(**case["input"]))
            if not result.get("error"):
                walk(localize(result, "bn"))
        self.assertEqual(left, [])
