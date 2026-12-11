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
                    if model_name == "Ingredient" and field == "label" and not row.is_routine:
                        # IC-1: a checker row's label is its INCI name, printed in Latin script on Bangla packs too,
                        # so it is shown as printed (its "what it does" text is still translated).
                        continue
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


class BanglaSafetyWordsTest(SeededTestCase):
    """Healthcare review of I18N-2 (M1, M2): Bangla words reach the same safety paths as English."""

    def _run(self, text):
        result = _run_full_analysis(qd(**STANDARD, plain_text_input=text))
        self.assertFalse(result.get("error"), result)
        return result

    def test_bangla_red_flag_words_land_in_their_family(self):
        from skin.logic import RED_FLAG_ADVICE, SWOLLEN_FACE_ADVICE
        cases = {
            "ব্রণে পুজ জমে আছে": "infection",
            "গালে দাদ হয়েছে": "fungal",
            "আমার একজিমা আছে": "skin_condition",
            "বড় ফোঁড়া উঠেছে": "severe_acne",
            "স্টেরয়েড ক্রিম লাগাই": "prescription",
        }
        for text, family in cases.items():
            red_flag = self._run(text)["red_flag"]
            self.assertIsNotNone(red_flag, text)
            self.assertIn(family, red_flag["families"], text)
            self.assertNotIn("other", red_flag["families"], text)
            self.assertIn(RED_FLAG_ADVICE[family], red_flag["advice"], text)
        swollen = self._run("হঠাৎ মুখ ফুলে গেছে")["red_flag"]
        self.assertEqual(swollen["advice"][0], SWOLLEN_FACE_ADVICE)

    def test_bangla_case_endings_still_match(self):
        result = self._run("গর্ভাবস্থায় কী ব্যবহার করব")
        self.assertTrue(result["pregnancy_filter"])
        self.assertEqual(result["pregnancy_sources"], ["text"])
        self.assertIsNotNone(self._run("একজিমার সমস্যা আছে")["red_flag"])
        matched = [item["maps_to"] for item in self._run("ব্রণের দাগগুলো যায় না")["matched_keywords"]]
        self.assertIn("pigmentation", matched)

    def test_new_pregnancy_and_breastfeeding_words(self):
        for text in ("আমি পোয়াতি", "বাচ্চাকে বুকের দুধ খাওয়াই", "ami gorvoboti", "সন্তান নেওয়ার চেষ্টা করছি"):
            self.assertTrue(self._run(text)["pregnancy_filter"], text)

    def test_ordinary_eye_puffiness_is_not_a_red_flag(self):
        self.assertIsNone(self._run("চোখ ফোলা লাগে সকালে")["red_flag"])

    def test_codes_inside_sentences_are_translated(self):
        bangla = localize(_run_full_analysis(qd(**STANDARD)), "bn")
        pores = [line for line in bangla["reasoning"] if line.startswith("লোমকূপ")]
        self.assertTrue(pores)
        self.assertNotRegex(pores[0], r"[a-z]{4}")


class LocalizeInvariantTest(SeededTestCase):
    """django review M1/H1: codes never change, and every Bangla field is editable in the admin."""

    def test_skipped_keys_keep_their_english_values(self):
        from skin.localize import SKIP_KEYS

        def pairs(english, bangla, key=""):
            if isinstance(english, dict):
                for item_key in english:
                    yield from pairs(english[item_key], bangla[item_key], item_key)
            elif isinstance(english, list):
                for left, right in zip(english, bangla):
                    yield from pairs(left, right, key)
            elif key in SKIP_KEYS:
                yield key, english, bangla

        for profile in (STANDARD, PHASED):
            result = _run_full_analysis(qd(**profile))
            changed = [(key, a, b) for key, a, b in pairs(result, localize(result, "bn")) if a != b]
            self.assertEqual(changed, [])

    def test_every_bangla_field_is_in_its_admin_form(self):
        from django.contrib import admin
        from django.contrib.auth import get_user_model
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        request.user = get_user_model()(is_superuser=True, is_staff=True)
        inline_fields = {}
        for model_admin in admin.site._registry.values():
            for inline in model_admin.get_inline_instances(request):
                inline_fields.setdefault(inline.model.__name__, set()).update(inline.get_fields(request))
        missing = []
        for model_name, fields in BANGLA_FIELDS:
            model = getattr(skin_models, model_name)
            if model in admin.site._registry:
                shown = set(admin.site._registry[model].get_fields(request))
            else:
                shown = inline_fields.get(model_name, set())
            missing += [f"{model_name}.{field}_bn" for field in fields if f"{field}_bn" not in shown]
        self.assertEqual(missing, [])

    def test_changing_english_blanks_stale_bangla(self):
        ingredient = skin_models.Ingredient.objects.get(key="spf")
        self.assertTrue(ingredient.caution_bn)
        ingredient.caution = "A new caution."
        ingredient.save()
        ingredient.refresh_from_db()
        self.assertEqual(ingredient.caution_bn, "")
        self.assertEqual(localize_text("A new caution.", "bn"), "A new caution.")
        # Editing both together keeps the new Bangla.
        ingredient.caution, ingredient.caution_bn = "Another caution.", "নতুন সতর্কতা।"
        ingredient.save()
        ingredient.refresh_from_db()
        self.assertEqual(ingredient.caution_bn, "নতুন সতর্কতা।")
