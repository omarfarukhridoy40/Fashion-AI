"""
IC-5: validating one row of a product-ingredient CSV (docs/data/*.csv). Pure functions.

Columns: brand, name, variant, aliases ("a|b"), category, ingredients (as printed), source_url, source_kind,
confidence, bd_version, checked_on (YYYY-MM-DD), made_in, sold_at ("a; b"), price_bdt_range ("699-950" or "350"),
popularity_signal, notes. The research format (docs/data/SOURCES.md, addendum §1) is read as it is: its column names
map onto these. brand and name are required; source_url only when the row has a list; a row with no list must say
where it is sold (the evidence that it exists). No list is allowed but reported (flagged for whitening/beauty creams).
IC-8: the category column is a ProductCategory key or one of its research group names ("face wash", "night cream",
"makeup base: primer"); the rows are passed in (category_lookup), so this module stays free of models.
"""

import datetime
import re
from urllib.parse import urlsplit

from .parse import MAX_INCI_CHARS, norm
from .verdict import WHITENING_WORDS

CHECKER_COLUMNS = ("brand", "name", "variant", "aliases", "category", "ingredients", "source_url", "source_kind",
                   "confidence", "bd_version", "checked_on", "made_in", "sold_at", "price_bdt_range", "popularity_signal", "notes")
# The research format's column names (addendum §1) -> ours.
RESEARCH_COLUMNS = {"product_name": "name", "variant_or_size": "variant", "ingredients_exact": "ingredients",
                    "ingredients_source_url": "source_url", "source_type": "source_kind", "bangladesh_version": "bd_version",
                    "date_collected": "checked_on"}
BD_NAMES = {"yes": "bd", "no": "import"}
_PRICE = re.compile(r"^\s*(\d{1,6})(?:\s*-\s*(\d{1,6}))?\s*$")
_WEEKLY = re.compile(r"weekly sales\s+(\d{1,7})", re.IGNORECASE)
# IC-12: "medicated claim: anti-dandruff, antifungal." in the notes -> "anti-dandruff, antifungal" (up to "." or ";").
_MEDICATED = re.compile(r"medicated claim:\s*([^.;]*)", re.IGNORECASE)
MEDICATED_CLAIM_CHARS = 120
UNBRANDED = "Unbranded"       # the skincare file's own word for a product sold with no brand; never a guessed brand


def medicated_claim(notes):
    match = _MEDICATED.search(notes or "")
    return match.group(1).strip()[:MEDICATED_CLAIM_CHARS] if match else ""


SOURCE_KINDS = {"brand_site", "retailer", "label_photo", "user_suggestion"}
CONFIDENCE = {"high", "medium", "low"}
BD_VERSIONS = {"bd", "import", "unknown"}
MAX_ALIASES = 20


def is_checker_file(fieldnames):
    names = {RESEARCH_COLUMNS.get(name.strip(), name.strip()) for name in (fieldnames or [])}
    return "ingredients" in names and "brand" in names


def dedupe_key(brand, name, variant):
    return "|".join(norm(part) for part in (brand, name, variant))[:400]


def category_lookup(categories):
    """
    IC-8: ProductCategory rows (plain dicts with key, research_groups, whitening) -> what validate_checker_row reads:
    {"names": {group or key: key}, "prefixes": [(prefix, key)], "whitening": {keys}, "keys": [keys], "by_words": {group: [(words, key)]}}.
    A group name ending in "*" matches every group that starts with it ("makeup base:*"). IC-12: a row with name_words
    (baby powders) takes a product of its group only when the product's name has one of those words; the group's other
    row (without name words) takes the rest.
    """
    names, prefixes, by_words = {}, [], {}
    for row in sorted(categories, key=lambda r: bool(r.get("name_words"))):      # rows without name words claim a group first
        names[norm(row["key"])] = row["key"]
        words = tuple(norm(w) for w in row.get("name_words") or () if isinstance(w, str) and norm(w))
        for group in row.get("research_groups") or ():
            group = str(group).strip()
            if group.endswith("*"):
                prefixes.append((norm(group[:-1]), row["key"]))
            elif norm(group) and words:
                by_words.setdefault(norm(group), []).append((words, row["key"]))
                names.setdefault(norm(group), row["key"])
            elif norm(group):
                names.setdefault(norm(group), row["key"])
    return {"names": names, "prefixes": sorted(prefixes, key=lambda p: -len(p[0])), "by_words": by_words,
            "whitening": {row["key"] for row in categories if row.get("whitening")}, "keys": sorted(row["key"] for row in categories)}


def category_for(value, lookup, name=""):
    """A CSV's category or research group (and the product's name, IC-12) -> a category key, or None when no row names it."""
    value = norm(value) or "other"
    words = set(norm(name).split())
    for row_words, key in lookup.get("by_words", {}).get(value, ()):
        if words & set(row_words):
            return key
    if value in lookup["names"]:
        return lookup["names"][value]
    return next((key for prefix, key in lookup["prefixes"] if prefix and value.startswith(prefix)), None)


def looks_whitening(name, category, whitening_categories=()):
    text = f" {norm(name)} "
    return category in whitening_categories or any(word in text for word in WHITENING_WORDS)


def validate_checker_row(row, categories):
    """
    -> (clean fields for Product, [errors], [warnings]). Text is cut to the model's lengths; nothing is guessed.
    `categories` is category_lookup() of the ProductCategory rows (IC-8: the categories are data, not code).
    """
    errors, warnings = [], []
    row = {RESEARCH_COLUMNS.get(str(key).strip(), str(key).strip()): value for key, value in row.items() if key is not None}
    get = {key: str(row.get(key) or "").strip() for key in CHECKER_COLUMNS}
    get["bd_version"] = BD_NAMES.get(get["bd_version"].lower(), get["bd_version"])
    if not get["name"]:
        errors.append("name: required")
    if not get["brand"]:
        # IC-12: never guess a brand; the row imports under the skincare file's own word for it, with a warning.
        get["brand"] = UNBRANDED
        warnings.append(f"no brand: imported as \"{UNBRANDED}\"")
    sold_at = [shop.strip()[:60] for shop in get["sold_at"].split(";") if shop.strip()][:20]
    if get["ingredients"] and not get["source_url"]:
        errors.append("source_url: required when the row has an ingredient list")
    if not get["ingredients"] and not get["source_url"] and not sold_at:
        errors.append("sold_at: a row with no list and no source must say where it is sold")
    price_min = price_max = None
    if get["price_bdt_range"]:
        price = _PRICE.match(get["price_bdt_range"])
        if not price:
            errors.append("price_bdt_range: a number or a range like 699-950")
        else:
            price_min = int(price.group(1))
            price_max = int(price.group(2) or price.group(1))
            if price_max < price_min:
                errors.append("price_bdt_range: the second price is lower than the first")
    weekly = _WEEKLY.search(get["popularity_signal"])
    for column, limit in (("brand", 120), ("name", 200), ("variant", 120)):
        if len(get[column]) > limit:
            errors.append(f"{column}: longer than {limit} characters")
    url = get["source_url"]
    if url:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.netloc or len(url) > 500:
            errors.append("source_url: use an http(s) link with a host")
    category = category_for(get["category"], categories, get["name"])
    if category is None:
        errors.append(f"category: \"{get['category'][:60]}\" is not a product category; use one of {', '.join(categories['keys'])}, "
                      "or add the group to a category's research groups in the admin")
        category = "other"
    for column, allowed, default in (("source_kind", SOURCE_KINDS, ""), ("confidence", CONFIDENCE, ""), ("bd_version", BD_VERSIONS, "unknown")):
        value = get[column].lower() or default
        if value and value not in allowed:
            errors.append(f"{column}: one of {', '.join(sorted(allowed))}")
        get[column] = value
    checked_on = None
    if get["checked_on"]:
        try:
            checked_on = datetime.date.fromisoformat(get["checked_on"])
        except ValueError:
            errors.append("checked_on: a date like 2026-12-11")
    if len(get["ingredients"]) > MAX_INCI_CHARS:
        errors.append(f"ingredients: longer than {MAX_INCI_CHARS} characters")
    aliases = [a.strip()[:200] for a in get["aliases"].split("|") if a.strip()]
    if len(aliases) > MAX_ALIASES:
        errors.append(f"aliases: at most {MAX_ALIASES}")
    if not get["ingredients"]:
        flagged = looks_whitening(get["name"], category, categories["whitening"]) or "FLAG:" in get["notes"]
        warnings.append("no ingredient list" + (" on a whitening/beauty cream" if flagged else ""))
    clean = {"brand": get["brand"], "name": get["name"], "variant": get["variant"], "aliases": aliases[:MAX_ALIASES],
             "category": category, "inci_raw": get["ingredients"], "source_url": url, "source_kind": get["source_kind"],
             "confidence": get["confidence"], "bd_version": get["bd_version"], "checked_on": checked_on,
             "made_in": get["made_in"][:80], "sold_at": sold_at, "price_min_bdt": price_min, "price_max_bdt": price_max,
             "popularity_signal": get["popularity_signal"][:300], "weekly_sales": int(weekly.group(1)) if weekly else None,
             "import_notes": get["notes"][:2000], "medicated_claim": medicated_claim(get["notes"])}
    return clean, errors, warnings
