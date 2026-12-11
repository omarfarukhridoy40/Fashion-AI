"""
IC-5: validating one row of a product-ingredient CSV (docs/data/*.csv). Pure functions.

Columns: brand, name, variant, aliases ("a|b"), category, ingredients (as printed), source_url, source_kind,
confidence, bd_version, checked_on (YYYY-MM-DD). brand, name and source_url are required; an empty ingredients cell
is allowed but reported (and flagged when the product looks like a whitening or beauty cream).
"""

import datetime
from urllib.parse import urlsplit

from .parse import MAX_INCI_CHARS, norm
from .verdict import WHITENING_WORDS

CHECKER_COLUMNS = ("brand", "name", "variant", "aliases", "category", "ingredients", "source_url", "source_kind",
                   "confidence", "bd_version", "checked_on")
REQUIRED = ("brand", "name", "ingredients", "source_url")
CATEGORIES = {"cleanser", "toner", "serum", "moisturiser", "sunscreen", "whitening_cream", "beauty_cream", "soap", "mask", "other"}
SOURCE_KINDS = {"brand_site", "retailer", "label_photo", "user_suggestion"}
CONFIDENCE = {"high", "medium", "low"}
BD_VERSIONS = {"bd", "import", "unknown"}
MAX_ALIASES = 20


def is_checker_file(fieldnames):
    return "ingredients" in (fieldnames or []) and "brand" in (fieldnames or [])


def dedupe_key(brand, name, variant):
    return "|".join(norm(part) for part in (brand, name, variant))[:400]


def looks_whitening(name, category):
    text = f" {norm(name)} "
    return category in {"whitening_cream", "beauty_cream"} or any(word in text for word in WHITENING_WORDS)


def validate_checker_row(row):
    """-> (clean fields for Product, [errors], [warnings]). Text is cut to the model's lengths; nothing is guessed."""
    errors, warnings = [], []
    get = {key: str(row.get(key) or "").strip() for key in CHECKER_COLUMNS}
    for column in REQUIRED:
        if column != "ingredients" and not get[column]:
            errors.append(f"{column}: required")
    for column, limit in (("brand", 120), ("name", 200), ("variant", 120)):
        if len(get[column]) > limit:
            errors.append(f"{column}: longer than {limit} characters")
    url = get["source_url"]
    if url:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.netloc or len(url) > 500:
            errors.append("source_url: use an http(s) link with a host")
    category = get["category"].lower() or "other"
    if category not in CATEGORIES:
        errors.append(f"category: one of {', '.join(sorted(CATEGORIES))}")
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
        warnings.append("no ingredient list" + (" on a whitening/beauty cream" if looks_whitening(get["name"], category) else ""))
    clean = {"brand": get["brand"], "name": get["name"], "variant": get["variant"], "aliases": aliases[:MAX_ALIASES],
             "category": category, "inci_raw": get["ingredients"], "source_url": url, "source_kind": get["source_kind"],
             "confidence": get["confidence"], "bd_version": get["bd_version"], "checked_on": checked_on}
    return clean, errors, warnings
