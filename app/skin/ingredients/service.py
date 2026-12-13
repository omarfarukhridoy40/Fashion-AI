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
from ..db_access import (INGREDIENT_KB_CACHE_KEY, get_ingredient_kb, get_medicine_index, get_product_categories, get_sunscreen_products,
                         search_product_rows)
from ..ingredient_data.functions import FUNCTIONS
from ..ingredient_data.safety import LEAVE_ON_BANNED
from ..logic import REACTIVE_REACTIONS, pregnancy_unsafe_keys
from ..rx_only import term_key
from . import sunscreen as ss
from .match import match_label
from .medicine import STEROID_MEDICINE, MEDICINE, brand_index, digits, is_steroid_name, match_medicines
from .parse import norm
from .verdict import BANNED, BRAND_ITEM, CARE, GOOD, GOOD_TO_KNOW, NONE, NOT_FOR_YOU, NOT_NEEDED, RESTRICTED, check as run_check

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
# OD-1 (owner decision N-18b): a finding on a SafetySubstance with not_suggested (mercury) reads "Not suggested", as the safety
# label and as the personal label, signed in or out. Amber, as "Caution". Precedence of personal labels:
# "Not suggested" > "Ask a doctor first" > "Use with care".
NOT_SUGGESTED = gettext_noop("Not suggested")
_memo = {"version": None, "kb": None}


def knowledge():
    """The kb plus a compiled whole-word regex of the safety terms; rebuilt only when the content version changes."""
    version = content_version()
    if _memo["version"] != version or _memo["kb"] is None:
        kb = dict(get_ingredient_kb())
        terms = sorted(kb["safety"], key=len, reverse=True)
        kb["safety_by_key"] = {term_key(t): row for t, row in kb["safety"].items()}
        # R-104: a safety term's Bangla name (mercury -> পারদ), shown in Bangla wherever the term is put into a sentence.
        kb["terms_bn"] = {row["term"]: row["term_bn"] for row in kb["safety"].values() if row.get("term_bn")}
        kb["medicine_brands"] = brand_index(get_medicine_index())      # OD-2 (N-19a)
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
        # A profile holds the knowledge base's banned-product row, so its key follows the knowledge base's (R-103, R-105).
        key = versioned_key(f"ic_paste:{INGREDIENT_KB_CACHE_KEY}:" + hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:32])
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
            "checked_on": product.checked_on.isoformat() if product.checked_on else "",
            "medicated_claim": product.medicated_claim}


def profile_for_product(product):
    key = versioned_key(f"ic_profile:{INGREDIENT_KB_CACHE_KEY}:{product.pk}")      # see profile_for_text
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


def both_sides(key, rows, shampoo=False):
    """
    IC-11 (N-16): what an active may do and what to know, in the active language, with its sources; None for an
    ingredient without these texts. A shampoo reads the rinse-off (dandruff shampoo) texts where there are some; other
    rinse-off products (a face or body wash) read the main texts (Sprint 11 healthcare review #3).
    """
    entry = (rows.get(key) or {}).get("both_sides")
    if not entry:
        return None
    rinse = entry.get("rinse_off")
    if shampoo and isinstance(rinse, dict) and rinse:
        entry = dict(rinse, sources=rinse.get("sources") or entry.get("sources"))
    bangla = _bangla()

    def text(name):
        value = (bangla and entry.get(f"{name}_bn")) or entry.get(name) or ""
        return value if isinstance(value, str) else ""
    # Security review: the sources are admin-editable JSON; a malformed entry, or a URL that isn't http(s), is left out.
    sources = entry.get("sources") if isinstance(entry.get("sources"), list) else []
    sources = [{"name": str(s.get("name") or s["url"]), "url": web_url(s["url"]), "checked": str(s.get("checked") or "")}
               for s in sources if isinstance(s, dict) and isinstance(s.get("url"), str)]
    return {"may_do": text("may_do"), "to_know": text("to_know"), "pregnancy": text("pregnancy"),
            "sources": [s for s in sources if s["url"]]}


def _arg(value, rows):
    from ..templatetags.skin_labels import skin_label
    if isinstance(value, list):
        return ", ".join(str(skin_label(v)) if v in _CONCERNS else _name(v, rows) for v in value)
    if value == "exfoliating acids":
        return gettext(value)
    return _name(value, rows)


def _name(value, rows):
    """An ingredient key's label; in Bangla, a safety term's Bangla name (R-104: পারদ, not "mercury"); else the value."""
    if value in rows:
        return label_for(value, rows)
    return (_bangla() and knowledge()["terms_bn"].get(value)) or value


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


def _not_suggested(findings):
    return any(f.get("not_suggested") for f in findings or ())


def verdict_label(verdict, reasons, findings=()):
    """IC-8c: the label shown for a personal verdict key (msgid; translate it with gettext). `findings`: the safety findings."""
    if verdict == NOT_FOR_YOU and _not_suggested(findings):
        return NOT_SUGGESTED
    if verdict == NOT_FOR_YOU:
        strong = {r["code"] for r in reasons if r["level"] == NOT_FOR_YOU}
        return ASK_DOCTOR if strong & ASK_DOCTOR_REASONS else VERDICT_LABELS[CARE]
    return VERDICT_LABELS[verdict]


def safety_label(level, findings):
    """IC-8c: the label shown for a safety level ("" for partial and no_list). A medicine alone reads "Caution: medicine"."""
    if _not_suggested(findings):
        return NOT_SUGGESTED
    if level == RESTRICTED and any(f["code"] in ("restricted_rx", "brand_medicine") for f in findings):
        return MEDICINE_LABEL
    return SAFETY_LABELS.get(level, "")


MY_AVOID = gettext_noop("On your avoid list: %(names)s")
# SC-3 (N-22): on a baby check the note is the adult's own list, kept apart from the children's result.
MY_AVOID_BABY = gettext_noop("On your avoid list: %(names)s (your own list)")
BABY_AUTO = {
    "category": gettext_noop("Checked as a baby product because of its product type."),
    "name": gettext_noop("Checked as a baby product because its name or label says baby, kids or infant."),
}
# Healthcare review M4: "me" on a product that looks like a baby product is said, never silent.
BABY_OFF = gettext_noop("This looks like a baby product. The children's rules are off because \u201cme\u201d is chosen.")


def _my_avoid_hits(ingredients, my_avoid):
    """F2: the avoid-list keys this list contains (an ingredient's key or its family), in avoid-list order."""
    found = {k for i in ingredients for k in (i.get("key"), i.get("family")) if k}
    return [key for key in dict.fromkeys(my_avoid) if key in found]


def check(profile, user, for_baby=False, my_avoid=(), me=False, label_text=""):
    """
    The verdict with every text in the active language, and each ingredient explained. IC-8: `for_baby` is a paste the
    user marked "for a baby" (a catalogue product's category says so itself): the children's rules apply and there is
    no personal verdict. F2 (owner choice D2): `my_avoid` is the signed-in user's own avoid list (ingredient keys). A hit is
    "On your avoid list: X": a "Use with care" reason inside the personal verdict, or a note of its own without one
    ("my_avoid": {"keys", "text", "in_verdict"}). SC-3 (N-22): it always shows to the owner; on a baby check it reads
    "(your own list)" and never changes the baby result. `me`: "Checking for: me" on a baby product; `label_text`: a pasted or
    scanned label, read for baby words (verdict.BABY_WORDS).
    """
    t = tables()
    found = run_check(profile, user, t, for_baby=for_baby, me=me, label_text=label_text)
    baby = found["for_baby"]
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
        label = verdict_label(personal["verdict"], personal["reasons"], safety["findings"])
        personal = {"verdict": personal["verdict"], "verdict_label": gettext(label),
                    "reasons": [{"level": r["level"], "code": r["code"], "text": _text(r["text"], r["args"], rows)}
                                for r in personal["reasons"]],
                    "good": [_text(g["text"], g["args"], rows) for g in personal["good"]]}
    hits = _my_avoid_hits(found["ingredients"], my_avoid)
    my_avoid_note = None
    if hits:
        text = gettext(MY_AVOID_BABY if baby else MY_AVOID) % {"names": ", ".join(label_for(k, rows) for k in hits)}
        my_avoid_note = {"keys": hits, "text": text, "in_verdict": bool(personal) and not found["face_only"] and not baby}
        if personal and not baby:
            personal["reasons"].append({"level": CARE, "code": "my_avoid", "text": text})
            if personal["verdict"] in (GOOD, NOT_NEEDED):
                personal["verdict"], personal["verdict_label"] = CARE, gettext(VERDICT_LABELS[CARE])
    product = profile.get("product") or {}
    shampoo = product.get("category") == "shampoo" or " shampoo" in f" {product.get('name_norm') or ''} "
    ingredients = [{**i, "label": label_for(i["key"], rows) if i["key"] else i["raw"],
                    "explain": (explain(i["key"], rows) if i["key"] else gettext(BRAND_ITEM) if i["how"] == "medicine_brand"
                                else gettext("We don't know this name yet.")),
                    "both_sides": both_sides(i["key"], rows, shampoo) if i["key"] else None,
                    "read_as": i["how"] == "fuzzy"} for i in found["ingredients"]]
    return {"safety": out_safety, "personal": personal, "ingredients": ingredients, "unknown": found["unknown"], "my_avoid": my_avoid_note,
            "truncated": found["truncated"], "count": found["count"],
            "face_only": found["face_only"], "face_only_note": gettext(FACE_ONLY) if found["face_only"] else "",
            "under_3": found["under_3"], "under_3_note": gettext(UNDER_3) if found["under_3"] else "",
            "for_baby": baby, "baby_detected": found["baby_detected"], "baby_auto": found["baby_auto"],
            "baby_auto_note": gettext(BABY_AUTO[found["baby_auto"]]) if found["baby_auto"] else "",
            "baby_off_note": gettext(BABY_OFF) if found["baby_detected"] and not baby else ""}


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


# IC-10: the sunscreen coach. Numbers and their sources in skin/ingredients/sunscreen.py (pure).
SUNSCREEN_CATEGORY = "sunscreen"


def _taka(value):
    """A taka amount with thousands commas, Bangla digits in Bangla."""
    return digits(f"{value:,}")


def sunscreen_coach():
    """How much, both sides (N-16) and the tips, in the active language, each with its sources."""
    def src(*keys):
        return [{"name": ss.SOURCES[k][0], "url": ss.SOURCES[k][1]} for k in keys]

    return {
        "title": gettext(ss.TITLE), "sources_label": gettext(ss.SOURCES_LABEL),
        "amount": gettext(ss.AMOUNT) % {"grams": digits(ss.GRAMS_SHOWN), "area": digits(ss.FACE_CM2 + ss.NECK_CM2)},
        "amount_sources": src("eu", "sccs"),
        "generous": gettext(ss.GENEROUS), "generous_sources": src("cancer_council"),
        "two_fingers": gettext(ss.TWO_FINGERS), "two_fingers_sources": src("aad", "bmj"), "drawing": gettext(ss.DRAWING),
        "may_do_title": gettext(ss.MAY_DO_TITLE), "may_do": [gettext(ss.MAY_DO), gettext(ss.MAY_DO_TINTED)], "may_do_sources": src("aad"),
        "to_know_title": gettext(ss.TO_KNOW_TITLE), "to_know": [gettext(ss.TOO_LITTLE), gettext(ss.NOT_ALL)],
        "to_know_sources": src("eu", "who"),
        "tips_title": gettext(ss.TIPS_TITLE), "tips": [gettext(ss.REAPPLY), gettext(ss.MIDDAY)], "tips_sources": src("who", "aad"),
    }


def sunscreen_cost(price_min, price_max, variant):
    """
    The cost per day of a sunscreen at the tested amount, in the active language, or None when its size or price isn't
    known (never estimated). {"days", "per_day", "line", "range", "basis"}
    """
    size = ss.parse_size(variant)
    cost = ss.cost_per_day(price_min, size)
    if cost is None:
        return None
    values = {"price": _taka(price_min), "size": digits(ss.amount_text(size[0])), "unit": size[1],
              "days": digits(cost["days"]), "per_day": _taka(cost["per_day"])}
    spread = price_max and price_max != price_min
    return {"days": cost["days"], "per_day": cost["per_day"], "size": ss.amount_text(size[0]), "unit": size[1],
            "line": gettext(ss.COST) % values,
            "range": gettext(ss.COST_RANGE) % {"low": _taka(price_min), "high": _taka(price_max)} if spread else "",
            "basis": gettext(ss.COST_BASIS) % {"grams": digits(ss.GRAMS_SHOWN)}}


def _sunscreen_rows():
    """
    The sunscreens with a known cost per day, cheapest per day first, with their safety level and profile. Built once per
    content version (a Product save bumps it) and shared by every visitor: nothing personal is cached.
    """
    key = versioned_key("ic_sunscreens:v1")
    cached = content_get(key)
    if cached is not None:
        return cached
    t = tables()
    rows = []
    for product in get_sunscreen_products():
        size = ss.parse_size(product.variant)
        cost = ss.cost_per_day(product.price_min_bdt, size)
        if cost is None:
            continue
        profile = profile_for_product(product)
        safety = run_check(profile, None, t)["safety"]
        rows.append({"pk": product.pk, "brand": product.brand, "name": product.name, "variant": product.variant,
                     "price_min": product.price_min_bdt, "price_max": product.price_max_bdt, "size": ss.amount_text(size[0]),
                     "unit": size[1], "days": cost["days"], "per_day": cost["per_day"], "level": safety["level"],
                     "level_label": safety_label(safety["level"], safety["findings"]), "profile": profile})
    rows.sort(key=lambda r: (r["per_day"], r["price_min"], r["brand"].casefold(), r["name"].casefold(), r["pk"]))
    content_set(key, rows)
    return rows


def sunscreen_list(user):
    """
    IC-10: the list page's rows in the active language. A list, not a suggestion. With the user's own facts (a signed-in
    user with a skin profile) each row carries the personal verdict, as on the product page; computed here per request.
    """
    t = tables() if user else None
    out = []
    for row in _sunscreen_rows():
        item = {"pk": row["pk"], "brand": row["brand"], "name": row["name"], "variant": row["variant"],
                "price_min": row["price_min"], "price_max": row["price_max"], "size": row["size"], "unit": row["unit"],
                "days": row["days"], "per_day": row["per_day"], "level": row["level"],
                "level_label": gettext(row["level_label"] or ss.ROW_LEVEL_LABELS.get(row["level"], "")) if row["level"] else "",
                "cost": gettext(ss.ROW_COST) % {"per_day": _taka(row["per_day"])},
                "detail": gettext(ss.ROW_DAYS) % {"price": _taka(row["price_min"]), "size": digits(row["size"]), "unit": row["unit"],
                                                  "days": digits(row["days"])},
                "personal": None}
        if user:
            found = run_check(row["profile"], user, t)
            personal = found["personal"]
            if personal and not found["face_only"]:
                item["personal"] = {"verdict": personal["verdict"],
                                    "verdict_label": gettext(verdict_label(personal["verdict"], personal["reasons"],
                                                                           found["safety"]["findings"]))}
        out.append(item)
    return out


def sunscreen_page_texts():
    """The list page's own texts."""
    return {"title": gettext(ss.LIST_TITLE), "intro": gettext(ss.LIST_INTRO), "prices": gettext(ss.LIST_PRICES),
            "empty": gettext(ss.LIST_EMPTY),
            "basis": gettext(ss.COST_BASIS) % {"grams": digits(ss.GRAMS_SHOWN)}, "link": gettext(ss.LIST_LINK)}
