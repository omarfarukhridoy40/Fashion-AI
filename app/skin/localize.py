"""
I18N-2: show the skin engine's output in the user's language.

The engine (logic.py, routine.py, goals.py, masks.py) stays pure and English,
and the corpus tests check that English. This module runs only at the view and
API layer, after the result is saved, and returns a translated copy:

1. content text from the database -> its `*_bn` column (db_access.get_bn_content_map);
2. engine sentences -> the gettext catalogue (msgids listed in engine_msgids.py,
   generated from the engine by `manage.py sync_engine_text`);
3. engine f-strings -> their %(name)s msgid, with each value translated too;
4. text the engine joined from known sentences (the skin story) -> each sentence.

Anything else stays English rather than half-translated. Code values (skin type,
mode, signal, band, keys, the user's own keywords, links) are never touched, so
template comparisons and form values keep working.
"""

import re
import threading

from django.utils import translation
from django.utils.translation import gettext_noop

from .content_cache import content_version
from .db_access import get_bn_content_map
from .engine_msgids import PATTERNS, PHRASES

# Values that are codes, the user's own words or links, never display text.
SKIP_KEYS = frozenset({
    "skin_type", "mode", "phased_reason", "level", "signal", "band", "field", "suggested",
    "key", "keys", "maps_to", "keyword", "concern", "concerns", "time", "product_type",
    "raw_input", "answers", "plain_text", "url", "search_url", "shop_url", "slug",
    "top_concerns", "ingredient_keys", "morning_keys", "night_keys", "budget_tier", "goal_key",
    "type", "plain_text_signals", "id", "families", "pregnancy_sources", "buy_link",
    "primary_concern", "concern_key", "goal", "goals", "skin_goals", "state_key",
})
# Pieces the engine glues onto other text, so they are never a whole engine string.
EXTRA_PHRASES = (
    gettext_noop("(a little more at night)"),
    gettext_noop("(provisional readings)"),
    gettext_noop("shine none"), gettext_noop("shine mild"), gettext_noop("shine marked"),
    gettext_noop("redness none"), gettext_noop("redness mild"), gettext_noop("redness marked"),
    gettext_noop("under-eye darkness none"), gettext_noop("under-eye darkness mild"), gettext_noop("under-eye darkness marked"),
    gettext_noop("uneven tone none"), gettext_noop("uneven tone mild"), gettext_noop("uneven tone marked"),
    # Answer and concern codes the engine puts inside sentences ("Pores are very visible", "'acne' in top concerns").
    gettext_noop("visible"), gettext_noop("very visible"), gettext_noop("not visible"),
    gettext_noop("slight"), gettext_noop("redness"), gettext_noop("burning"),
    gettext_noop("acne"), gettext_noop("pigmentation"), gettext_noop("dullness"), gettext_noop("dryness"), gettext_noop("oiliness"),
    gettext_noop("sensitivity"), gettext_noop("dark_circles"), gettext_noop("comedones"), gettext_noop("aging"),
    gettext_noop("dehydration"), gettext_noop("barrier_damage_acne"),
)
_EN_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_BN_SENTENCE_END = re.compile(r"(?<=[।.!?])\s+")
_ONLY_SEPARATORS = re.compile(r"^[\s.,;:!?—–\-()'\"]*$")
_LIST_SEPARATOR = ", "


def _is_english(language):
    return not language or language.split("-")[0] == "en"


_tables = {}
_tables_lock = threading.Lock()


def _table(language, version):
    """
    The lookup tables for one language and content version, built once per
    process under a lock (no rebuild stampede); only the newest two are kept,
    since a content save changes the version.
    """
    key = (language, version)
    table = _tables.get(key)
    if table is None:
        with _tables_lock:
            table = _tables.get(key)
            if table is None:
                table = _build_table(language)
                while len(_tables) >= 2:
                    _tables.pop(next(iter(_tables)))
                _tables[key] = table
    return table


def _build_table(language):
    """Exact texts, f-string patterns, and one regex over all known texts for joined text."""
    with translation.override(language):
        exact = {}
        for phrase in PHRASES + EXTRA_PHRASES:
            translated = translation.gettext(phrase)
            if translated != phrase:
                exact[phrase] = translated
        patterns = []
        for msgid, regex in PATTERNS:
            translated = translation.gettext(msgid)
            if translated != msgid:
                patterns.append((re.compile(rf"^{regex}$", re.S), translated))
    if language.split("-")[0] == "bn":
        exact.update(get_bn_content_map())
    _add_sentences(exact)
    parts = sorted(exact, key=len, reverse=True)
    joined = re.compile("|".join(re.escape(part) for part in parts)) if parts else None
    return exact, patterns, joined


def _add_sentences(exact):
    """
    Each sentence of a translated text, when both sides have the same number
    of sentences: the engine sometimes drops a sentence (the pregnancy filter)
    and the rest must still translate.
    """
    for english, translated in list(exact.items()):
        english_parts = _EN_SENTENCE_END.split(english.strip())
        translated_parts = _BN_SENTENCE_END.split(translated.strip())
        if 1 < len(english_parts) == len(translated_parts):
            for english_part, translated_part in zip(english_parts, translated_parts):
                exact.setdefault(english_part, translated_part)


def translate_text(text, table):
    """One string in the table's language, or the string unchanged."""
    exact, patterns, joined = table
    stripped = text.strip()
    if not stripped:
        return text
    if stripped in exact:
        return exact[stripped]
    for regex, template in patterns:
        match = regex.match(stripped)
        if match:
            values = {name: _translate_value(value, table) for name, value in match.groupdict().items()}
            try:
                return template % values
            except (KeyError, ValueError, TypeError):
                return text
    if joined is not None and _ONLY_SEPARATORS.match(joined.sub("", stripped)):
        return joined.sub(lambda found: exact[found.group(0)], stripped)
    return text


def _translate_value(value, table):
    """A value inside an f-string: a text, a list of texts, or a code."""
    pieces = value.split(_LIST_SEPARATOR)
    return _LIST_SEPARATOR.join(translate_text(piece, table) for piece in pieces)


def _walk(value, table):
    if isinstance(value, str):
        return translate_text(value, table)
    if isinstance(value, dict):
        return {key: item if key in SKIP_KEYS or str(key).endswith("_url") else _walk(item, table) for key, item in value.items()}
    if isinstance(value, list):
        return [_walk(item, table) for item in value]
    if isinstance(value, tuple):
        return tuple(_walk(item, table) for item in value)
    return value


def localize(result, language=None):
    """
    The engine result with its display text in `language` (default: the active
    language). English returns the same object; any other language a new one,
    so the saved result is never changed.
    """
    language = language or translation.get_language()
    if _is_english(language) or not isinstance(result, dict):
        return result
    return _walk(result, _table(language, content_version()))


def localize_text(text, language=None):
    """One engine or content string in `language` (default: the active language)."""
    language = language or translation.get_language()
    if _is_english(language) or not isinstance(text, str):
        return text
    return translate_text(text, _table(language, content_version()))
