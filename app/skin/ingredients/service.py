"""
IC-3 / IC-4: the ingredient checker's only link to the database and the cache (docs/design/ingredient-checker.md §2.3).

knowledge()                 the matcher's knowledge base, with the safety regex compiled once per content version
profile_for_text(text)      a pasted list -> its profile (cached by the text's hash)
profile_for_product(p)      a catalogue product -> its profile (cached per product and content version)
checker_user(result, raw)   the user's own facts from their engine result (no new questions)
check(profile, user)        the verdict, translated into the active language
"""

import hashlib
import re

from .urls import web_url
from django.core.cache import cache
from django.utils import translation
from django.utils.translation import gettext, gettext_noop

from ..content_cache import content_get, content_set, content_version, versioned_key
from ..db_access import get_ingredient_kb, get_medicine_index, get_product_categories, search_product_rows
from ..ingredient_data.functions import FUNCTIONS
from ..ingredient_data.safety import LEAVE_ON_BANNED
from ..logic import REACTIVE_REACTIONS, pregnancy_unsafe_keys
from ..rx_only import term_key
from .match import match_label
from .medicine import STEROID_MEDICINE, MEDICINE, is_steroid_name, match_medicines
from .parse import norm
from .verdict import BANNED, CARE, GOOD, GOOD_TO_KNOW, NONE, NOT_FOR_YOU, NOT_NEEDED, RESTRICTED, check as run_check

PASTE_CACHE_SECONDS = 3600
# IC-8c (owner decision N-15, 12 Dec 2026): the engine keys are unchanged; only the label shown for them changes.
# "not_for_you" reads "Ask a doctor first" (pregnancy, a prescription medicine, a red flag) or "Use with care" (any other reason).
VERDICT_LABELS = {GOOD: gettext_noop("Good fit"), NOT_NEEDED: gettext_noop("Not needed"), CARE: gettext_noop("Use with care")}
ASK_DOCTOR = gettext_noop("Ask a doctor first")
ASK_DOCTOR_REASONS = {"pregnancy", "medicine_only", "red_flag"}
# Safety levels: amber "Caution" for banned and restricted, neutral for the rest; partial and no_list keep only their headline.
SAFETY_LABELS = {BANNED: gettext_noop("Caution"), RESTRICTED: gettext_noop("Caution"), GOOD_TO_KNOW: gettext_noop("Good to know"),
                 NONE: gettext_noop("Nothing flagged")}
MEDICINE_LABEL = gettext_noop("Caution: medicine")
_memo = {"version": None, "kb": None}


def knowledge():
    """The kb plus a compiled whole-word regex of the safety terms; rebuilt only when the content version changes."""
    version = content_version()
    if _memo["version"] != version or _memo["kb"] is None:
        kb = dict(get_ingredient_kb())
        terms = sorted(kb["safety"], key=len, reverse=True)
        kb["safety_by_key"] = {term_key(t): row for t, row in kb["safety"].items()}
        kb["safety_pattern"] = re.compile(
            r"(?<![\w])(" + "|".join(re.escape(t).replace("\\ ", "[\\s-]+") for t in terms) + r")(?![\w])") if terms else None
        _memo.update(version=version, kb=kb)
    return _memo["kb"]


def tables():
    """What the pure verdict engine reads besides the profile. IC-8: the category sets come from ProductCategory rows."""
    kb = knowledge()
    data = get_product_categories()
    categories = data["categories"]

    def keys(test):
        return {key for key, row in categories.items() if test(row)}

    return {"rows": kb["rows"], "unsafe_keys": set(pregnancy_unsafe_keys()), "leave_on": LEAVE_ON_BANNED,
            "categories": categories,
            "leave_on_categories": keys(lambda row: row["application"] == "leave_on"),
            "rinse_off_categories": keys(lambda row: row["application"] == "rinse_off"),
            "whitening_categories": keys(lambda row: row["whitening"]),
            "child_rules": data["child_rules"]}


def category_label(key):
    """A category's name in the active language ("" for none)."""
    row = get_product_categories()["categories"].get(key or "")
    if not row:
        return ""
    return (_bangla() and row["name_bn"]) or row["name_en"]


PASTE_CACHE_MAX_CHARS = 1500     # review M5: long pastes are rare; caching each one would let anyone fill the cache


def profile_for_text(text, product=None, extra_keys=()):
    """The profile of a pasted list (or a curated trend item's list plus its keys). Nothing personal is cached."""
    text = str(text or "")
    key = None
    if product is None and not extra_keys and len(text) <= PASTE_CACHE_MAX_CHARS:
        key = versioned_key("ic_paste:" + hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:32])
        cached = cache.get(key)
        if cached is not None:
            return cached
    profile = match_label(text, knowledge(), product)
    for extra in extra_keys:            # a curated trend item's main ingredients count as top of its list
        if extra and extra not in profile["keys"]:
            profile["keys"].append(extra)
            profile["has_list"] = True
            profile["items"].insert(0, {"raw": extra, "key": extra, "family": extra, "position": 0, "weight": 1.0,
                                        "how": "curated", "may_contain": False, "strength": ""})
    if key:
        cache.set(key, profile, PASTE_CACHE_SECONDS)
    return profile


def product_facts(product):
    return {"name_norm": norm(f"{product.brand} {product.name} {product.variant}"), "category": product.category_id or "",
            "aliases": [norm(a) for a in (product.aliases or [])] + [norm(product.name)],
            "source_kind": product.source_kind, "source_url": web_url(product.source_url),
            "checked_on": product.checked_on.isoformat() if product.checked_on else ""}


def profile_for_product(product):
    key = versioned_key(f"ic_profile:{product.pk}")
    cached = content_get(key)
    if cached is not None:
        return cached
    profile = match_label(product.inci_raw or "", knowledge(), product_facts(product))
    content_set(key, profile)
    return profile


def checker_user(result, raw_input, sensitive):
    """The user's own facts for the checker, from their saved engine result. None without a usable result."""
    if not result or result.get("error"):
        return None
    answers = raw_input if isinstance(raw_input, dict) else {}
    reaction = answers.get("reaction")
    reaction = (reaction or [""])[0] if isinstance(reaction, list) else reaction
    rec = result.get("recommendation") or {}
    phases = rec.get("phases") or []
    am = list(rec.get("morning_keys") or []) + [k for p in phases for k in p.get("morning_keys", [])]
    pm = list(rec.get("night_keys") or []) + [k for p in phases for k in p.get("night_keys", [])]
    return {
        "skin_type": result.get("skin_type", ""), "concerns": list(result.get("top_concerns") or []),
        # S8-11 review H1: the result's flag, so an unsure reaction answer counts as reactive here too.
        "pregnant": bool(result.get("pregnancy_filter")), "reactive": bool(result.get("reactive_filter")) or reaction in REACTIVE_REACTIONS,
        "sensitive": bool(sensitive), "red_flag": bool(result.get("red_flag")), "phased": result.get("phased_reason"),
        "routine_keys": list(rec.get("ingredient_keys") or []), "am": list(dict.fromkeys(am)), "pm": list(dict.fromkeys(pm)),
    }


def _bangla():
    return translation.get_language() == "bn"


def label_for(key, rows):
    row = rows.get(key) or {}
    if not row:
        return key
    return (_bangla() and row.get("label_bn")) or row.get("label") or row.get("inci") or key


def explain(key, rows):
    """A plain explanation of one ingredient: its own text, else its functions."""
    row = rows.get(key) or {}
    bangla = _bangla()
    text = (bangla and row.get("what_bn")) or row.get("what")
    if text:
        return text
    parts = [FUNCTIONS[f][1 if bangla else 0] for f in row.get("functions", []) if f in FUNCTIONS]
    return " ".join(parts[:2])


def _arg(value, rows):
    from ..templatetags.skin_labels import skin_label
    if isinstance(value, list):
        return ", ".join(str(skin_label(v)) if v in _CONCERNS else label_for(v, rows) for v in value)
    if value == "exfoliating acids":
        return gettext(value)
    return label_for(value, rows) if value in rows else value


_CONCERNS = {"acne", "pigmentation", "dullness", "dryness", "excess_oil", "sensitivity", "aging", "comedones", "dark_circles"}


def _text(message, args, rows, extra=None):
    message = " ".join(gettext(part) for part in _split_msg(message))
    values = {k: _arg(v, rows) for k, v in (args or {}).items()}
    if extra and _bangla() and extra.get("reason_bn"):
        values["reason"] = extra["reason_bn"]
    if values.get("where"):
        values["where"] = gettext(values["where"])
    if "slot" in values:
        values["slot"], values["other_slot"] = gettext(values["slot"]), gettext(values["other_slot"])
    return message % values if values else message


def _split_msg(message):
    """A msgid joined from two (e.g. 'We think ...' + reason text) is translated part by part."""
    if message.startswith("We think this says") and "Check the label. " in message:
        first, rest = message.split("Check the label. ", 1)
        return [first + "Check the label.", rest]
    if message.endswith(" (low in the list)"):
        return [message[:-len(" (low in the list)")], "(low in the list)"]
    return [message]


FACE_ONLY = gettext_noop("Personal fit is worked out for face skincare only.")
UNDER_3 = gettext_noop("Checked against the EU rules for children under 3.")


def verdict_label(verdict, reasons):
    """IC-8c: the label shown for a personal verdict key (msgid; translate it with gettext)."""
    if verdict == NOT_FOR_YOU:
        strong = {r["code"] for r in reasons if r["level"] == NOT_FOR_YOU}
        return ASK_DOCTOR if strong & ASK_DOCTOR_REASONS else VERDICT_LABELS[CARE]
    return VERDICT_LABELS[verdict]


def safety_label(level, findings):
    """IC-8c: the label shown for a safety level ("" for partial and no_list). A medicine alone reads "Caution: medicine"."""
    if level == RESTRICTED and any(f["code"] == "restricted_rx" for f in findings):
        return MEDICINE_LABEL
    return SAFETY_LABELS.get(level, "")


def check(profile, user, for_baby=False):
    """
    The verdict with every text in the active language, and each ingredient explained. IC-8: `for_baby` is a paste the
    user marked "for a baby" (a catalogue product's category says so itself): the children's rules apply and there is
    no personal verdict.
    """
    t = tables()
    found = run_check(profile, user, t, for_baby=for_baby)
    rows = t["rows"]
    safety = found["safety"]
    level_label = safety_label(safety["level"], safety["findings"])
    out_safety = {
        "level": safety["level"], "level_label": gettext(level_label) if level_label else "",
        "label_note": gettext(safety["label_note"]),
        "headline": _text(safety["headline"], safety["headline_args"], rows) if safety["headline"] else "",
        "findings": [{"level": f["level"], "code": f["code"], "text": _text(f["text"], f["args"], rows, f),
                      "source_name": f["source_name"], "source_url": web_url(f["source_url"]), "source_date": f["source_date"],
                      "possible": f["possible"]} for f in safety["findings"]],
    }
    personal = found["personal"]
    if personal:
        personal = {"verdict": personal["verdict"], "verdict_label": gettext(verdict_label(personal["verdict"], personal["reasons"])),
                    "reasons": [{"level": r["level"], "code": r["code"], "text": _text(r["text"], r["args"], rows)}
                                for r in personal["reasons"]],
                    "good": [_text(g["text"], g["args"], rows) for g in personal["good"]]}
    ingredients = [{**i, "label": label_for(i["key"], rows) if i["key"] else i["raw"],
                    "explain": explain(i["key"], rows) if i["key"] else gettext("We don't know this name yet."),
                    "read_as": i["how"] == "fuzzy"} for i in found["ingredients"]]
    return {"safety": out_safety, "personal": personal, "ingredients": ingredients, "unknown": found["unknown"],
            "truncated": found["truncated"], "count": found["count"],
            "face_only": found["face_only"], "face_only_note": gettext(FACE_ONLY) if found["face_only"] else "",
            "under_3": found["under_3"], "under_3_note": gettext(UNDER_3) if found["under_3"] else ""}


SEARCH_MIN_CHARS, SEARCH_MAX_CHARS = 2, 80
SEARCH_CACHE_SECONDS = 600


_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def search_products(q):
    """
    IC-6: {"query", "products": [...], "banned": [...]} for a product search (brand, name, Bangla or Banglish).
    IC-9: plus "medicines" (an exact brand, or a steroid's generic name), "medicine_total" and "did_you_mean" (close brand
    names only, never a medicine result). Fewer than 2 characters is no query. Results are cached 10 minutes per normalised
    query and content version.
    """
    q = norm(_CONTROL.sub(" ", str(q or "")))[:SEARCH_MAX_CHARS].strip()     # security review: no NUL to Postgres
    if len(q) < SEARCH_MIN_CHARS:
        return {"query": q, "products": [], "banned": [], "medicines": [], "medicine_total": 0, "did_you_mean": []}
    key = versioned_key("ic_search:v2:" + hashlib.sha1(q.encode("utf-8")).hexdigest())
    cached = cache.get(key)
    if cached is None:
        cached = {**search_product_rows(q), **match_medicines(q, get_medicine_index())}
        cache.set(key, cached, SEARCH_CACHE_SECONDS)
    medicines = [{"kind": "medicine", "pk": m["pk"], "brand": m["brand"], "form": m["form"], "strength": m["strength"],
                  "company": m["company"], "generics": list(m["generics"]),
                  "kind_label": gettext(STEROID_MEDICINE if any(is_steroid_name(g) for g in m["generics"]) else MEDICINE)}
                 for m in cached["medicines"]]
    return {"query": q, **cached, "medicines": medicines}
