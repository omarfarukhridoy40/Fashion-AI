"""
IC-3: map a split label to known ingredients, in order (docs/design/ingredient-checker.md §2.2, §3.2). Pure.

kb (built by skin.ingredients.service from db_access.get_ingredient_kb()):
    {"names": {norm: key}, "rows": {key: {...}}, "buckets": {(first letter, len // 4): [names]},
     "safety_pattern": compiled regex or None, "safety": {term: row}, "banned_products": {norm: row}}
"""

import difflib
import re

from ..rx_only import STEROID_BRAND_TERMS, rx_terms_in, term_key
from .medicine import brand_alone
from .parse import MAX_INCI_CHARS, blend_part, norm, plain_name, split_label

FUZZY_CUTOFF = 0.88         # PROVISIONAL (design §2.2): tuned on the corpus
SAFETY_FUZZY_CUTOFF = 0.92  # a "looks like" hit on a banned or restricted name
MAX_FUZZY = 40
MIN_FUZZY_LEN = 6
MAX_SAFETY_FUZZY = 60       # review H3: "looks like" checks per text, and the longest name they try
MAX_FUZZY_FORM = 60
# The TR-1 substring families (healthcare review 1): any spelling of a pregnancy-floor family counts as that family.
FAMILIES = (("retin", "retinol"), ("trifarotene", "retinol"), ("tazarotene", "retinol"), ("adapalene", "retinol"),
            ("salicyl", "salicylic_acid"), ("arbutin", "alpha_arbutin"), ("tranexam", "tranexamic_acid"),
            # Healthcare review 5: the same families spelt in Bangla (রেটিন also covers ট্রেটিনয়িন and আইসোট্রেটিনয়িন)
            # (matched with the ya-phala "্য" removed, so স্যালিসিলিক and অ্যাডাপ্যালিন are found too)
            ("রেটিন", "retinol"), ("ডাপালিন", "retinol"), ("টাজারোটিন", "retinol"), ("সালিসাইল", "salicylic_acid"),
            ("সালিসিল", "salicylic_acid"), ("আরবুটিন", "alpha_arbutin"), ("ট্রানেক্সাম", "tranexamic_acid"))
_YA_PHALA = "\u09cd\u09af"
# Healthcare review 2.1: "Mercury-Free", "Hydroquinone Free", "No Parabens", "পারদমুক্ত" are claims, not ingredients.
# Security review: each alternative starts only at a word start and has one separator, so it is linear (no ReDoS).
_FREE_CLAIM = re.compile(r"(?<![\w-])\w+(?:-\w+)*(?: ?- ?| )(?:free|মুক্ত)\b|(?<![\u0980-\u09ff])[\u0980-\u09ff]+মুক্ত|"
                         r"(?:\b(?:no|without)|(?<![\d.,])0\s?%)\s+[\w-]+", re.IGNORECASE)     # one word only
NOT_A_FAMILY = {"benzyl salicylate", "ethylhexyl salicylate", "homosalate", "octisalate", "trolamine salicylate"}
PREFIXES = (("ceramide", "ceramides"),)
CONTAINS = (("peptide", "peptides"),)
# The "1 % line" (design §3.2, PROVISIONAL): after the first of these, names are usually below 1 %.
ONE_PERCENT_NAMES = {"phenoxyethanol", "parfum", "fragrance", "ethylhexylglycerin"}


def position_weight(position, after_line, may_contain):
    if may_contain:
        return 0.1
    if after_line:
        return 0.2
    return 1.0 if position <= 5 else 0.7 if position <= 10 else 0.4


def _family(form):
    if form in NOT_A_FAMILY:
        return None
    for prefix, key in PREFIXES:
        if form.startswith(prefix):
            return key
    plain = form.replace(_YA_PHALA, "")
    for part, key in CONTAINS + FAMILIES:
        if part in form or part in plain:
            return key
    return None


def _whole_name_known(item, names):
    """QA-3 (B5): the whole listed name is a known name, not only a bracketed part, a slash part or a CI number inside it."""
    whole = plain_name(item["raw"])
    return any(form in names for form in (item["forms"][0] if item["forms"] else "", whole, norm(re.sub(r"[()\[\]]", " ", whole))))


def _fuzzy(form, kb):
    bucket = kb.get("buckets", {})
    candidates = []
    for size in (len(form) // 4 - 1, len(form) // 4, len(form) // 4 + 1):
        candidates += bucket.get((form[:1], size), [])
    hit = difflib.get_close_matches(form, candidates, n=1, cutoff=FUZZY_CUTOFF)
    return hit[0] if hit else None


def _terms_in(text, kb):
    pattern = kb.get("safety_pattern")
    lowered = _FREE_CLAIM.sub(" ", norm(text))
    # IC-9 (owner rule d): generic names only; a brand word in a list or a product name is never a steroid finding.
    return ([term_key(m.group(0)) for m in pattern.finditer(lowered)] if pattern else []) + rx_terms_in(lowered, brands=False)


def _safety_row(term, kb):
    rows = kb.get("safety", {})
    by_key = kb.get("safety_by_key") or {term_key(t): r for t, r in rows.items()}
    # term_key folds hyphens into spaces, so "4-methylbenzylidene camphor" is found under its folded key too.
    return rows.get(term) or rows.get(norm(term)) or by_key.get(term_key(term))


def _safety_hits(text, kb, unknown_forms, matched=(), product=None, brand=None):
    """
    Banned or restricted names anywhere in the text (whole words); names the matcher resolved to a banned or restricted
    ingredient (addendum B2; "possible" when the match was fuzzy); "looks like" hits on unknown names; and terms in the
    product's own name (addendum B4).
    """
    hits, seen = [], set()
    rows = kb.get("safety", {})
    for term in _terms_in(text, kb):
        row = _safety_row(term, kb)
        if row and row["term"] not in seen:
            seen.add(row["term"])
            hits.append({**row, "raw": term, "possible": False})
    for name, raw, fuzzy in matched:
        row = _safety_row(name, kb)
        if row and row["term"] not in seen:
            seen.add(row["term"])
            hits.append({**row, "raw": raw, "possible": fuzzy})
    names = list(rows)
    for form in unknown_forms[:MAX_SAFETY_FUZZY]:
        if not MIN_FUZZY_LEN <= len(form) <= MAX_FUZZY_FORM:
            continue
        close = difflib.get_close_matches(form, names, n=1, cutoff=SAFETY_FUZZY_CUTOFF)
        if close and rows[close[0]]["term"] not in seen:
            seen.add(rows[close[0]]["term"])
            hits.append({**rows[close[0]], "raw": form, "possible": True})
    if product:
        name = " ".join(dict.fromkeys([product.get("name_norm", ""), *product.get("aliases", ())]))
        for term in _terms_in(name, kb):
            row = _safety_row(term, kb)
            if row and row["term"] not in seen:
                seen.add(row["term"])
                hits.append({**row, "raw": term, "possible": False, "in_name": True})
    if brand:
        # OD-2 (N-19a): the medicine a brand pasted alone contains reads as if its generic names had been pasted.
        # Healthcare review H1 (13 Dec 2026): a steroid brand of the rx_only list with no sourced generic (Betnovate,
        # Diprosone) still reads as a steroid, so the steroid note follows (no new text).
        generics = brand["generics"] or (["steroid"] if brand.get("key") in STEROID_BRAND_TERMS else [])
        for term in _terms_in(", ".join(generics), kb):
            row = _safety_row(term, kb)
            if row and row["term"] not in seen:
                seen.add(row["term"])
                hits.append({**row, "raw": brand["brand"], "possible": False, "via_brand": brand["brand"]})
    order = {"banned": 0, "restricted": 1}
    return sorted(hits, key=lambda h: order.get(h["level"], 2))


def match_label(text, kb, product=None):
    """
    A label text -> the product profile: {"items": [{raw, key, family, position, weight, how, may_contain, strength}],
    "keys": family keys in order, "flags": {flag: [keys]}, "safety": [hits], "unknown": [raw], "count", "truncated",
    "has_list", "product", "banned_product"}.
    """
    text = str(text or "")
    cut = len(text) > MAX_INCI_CHARS     # review H3: the whole-text safety scan never reads more than the parser
    text = text[:MAX_INCI_CHARS]
    split = split_label(text)
    names, rows = kb.get("names", {}), kb.get("rows", {})
    items, keys, flags, unknown, unknown_forms = [], [], {}, [], []
    fuzzy_left, after_line, seen = MAX_FUZZY, False, set()
    matched = []
    pending = list(split["items"])
    while pending:
        item = pending.pop(0)
        if item.get("parts") and not _whole_name_known(item, names):
            # Addendum B5: a blend ("A (and) B", "A & B", "A and B") is read as its names, at one position. QA-3: unless the
            # whole name is itself known, it is split even when one part is known on its own: a CI number or a family word
            # (retin, arbutin, salicyl) in one name used to make the whole blend that one name, and the others were lost.
            pending[0:0] = [blend_part(part, item["position"], item["may_contain"]) for part in item["parts"]]
            continue
        key = family = how = None
        for form in item["forms"]:
            if form in names:
                key, how = names[form], "exact"
                break
        if key is None:
            for form in item["forms"]:
                family = _family(form)
                if family:
                    key, how = (family if family in rows else None), "family"
                    break
        if key is None and family is None:
            for form in item["forms"]:
                if fuzzy_left and len(form) >= MIN_FUZZY_LEN:
                    fuzzy_left -= 1
                    close = _fuzzy(form, kb)
                    if close:
                        key, how = names[close], "fuzzy"
                        break
        row = rows.get(key) or {}
        if key:
            matched.append((norm(row.get("inci", "")) or key.replace("_", " "), item["raw"], how == "fuzzy"))
        family = family or row.get("family") or None
        if key is None and family is None:
            unknown.append(item["raw"][:80])
            unknown_forms.extend(item["forms"])
        weight = position_weight(item["position"], after_line, item["may_contain"])
        items.append({"raw": item["raw"], "key": key, "family": family, "position": item["position"], "weight": weight,
                      "how": how, "may_contain": item["may_contain"], "strength": item["strength"]})
        if key and not after_line and (norm(row.get("inci", "")) in ONE_PERCENT_NAMES or key in ONE_PERCENT_NAMES):
            after_line = True
        for k in (family, key):
            if k and k not in seen and (k == family or not family):
                seen.add(k)
                keys.append(k)
        for flag in row.get("flags", ()):
            flags.setdefault(flag, [])
            if key not in flags[flag]:
                flags[flag].append(key)
        if family and family != key:
            for flag in (rows.get(family) or {}).get("flags", ()):
                flags.setdefault(flag, [])
                if family not in flags[flag]:
                    flags[flag].append(family)
    banned_product = None
    products = kb.get("banned_products", {})
    if product:
        for name in [product.get("name_norm", "")] + list(product.get("aliases", ())):
            if norm(name) in products:
                banned_product = products[norm(name)]
                break
    elif norm(text) in products:
        # LOW (PR #10 review): a paste that is exactly a BSTI-named product's name gets that product's finding. The whole
        # text, normalised, must equal the name: part of a name, or a name inside a list, is never a match.
        banned_product = products[norm(text)]
    # OD-2 (owner decision N-19a): a paste that is exactly one medicine brand (no list, no other words) shows that medicine.
    # Inside a list a brand never matches (N-18c): brand_alone needs the whole paste to be the brand.
    medicine_brand = brand_alone(text, kb.get("medicine_brands") or {}) if product is None and not banned_product else None
    if medicine_brand:
        unknown, unknown_forms = [], []
        for item in items:
            item["how"] = "medicine_brand"
    safety = _safety_hits(text, kb, unknown_forms, matched, product, medicine_brand)
    return {"items": items, "keys": keys, "flags": flags, "safety": safety, "unknown": unknown,
            "count": split["count"], "truncated": split["truncated"] or cut, "has_list": bool(split["items"]),
            "product": product, "banned_product": banned_product, "medicine_brand": medicine_brand}
