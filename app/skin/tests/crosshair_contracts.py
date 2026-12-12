"""
QA-2: contracts for CrossHair (symbolic checking, Z3), around the real pure functions. Not a test module (no test_ prefix);
run with `crosshair check skin.tests.crosshair_contracts` in a glibc Python (z3-solver has no wheel for the Alpine app
image). Results are "checked within CrossHair's bounds", never a full proof (docs/design/invariants.md).
"""

from django.conf import settings

if not settings.configured:          # outside the app (CrossHair's own container): gettext_noop needs settings
    settings.configure(USE_I18N=True)

from skin.ingredients.importer import dedupe_key, medicated_claim  # noqa: E402
from skin.ingredients.parse import norm  # noqa: E402
from skin.rx_only import term_key  # noqa: E402


def norm_is_idempotent(text: str) -> str:
    """
    P1
    post: norm(__return__) == __return__
    post: __return__ == __return__.strip()
    """
    return norm(text)


def dedupe_key_ignores_case_and_outer_spaces(brand: str, name: str, variant: str) -> bool:
    """
    I3
    post: __return__
    """
    return dedupe_key(f" {brand.upper()}  ", name.casefold(), variant) == dedupe_key(brand.casefold(), f"{name.upper()} ", variant)


def term_key_is_idempotent(term: str) -> str:
    """
    Q1
    post: term_key(__return__) == __return__
    """
    return term_key(term)


def medicated_claim_is_bounded(notes: str) -> str:
    """
    I6
    post: len(__return__) <= 120
    post: "." not in __return__ and ";" not in __return__
    post: __return__ == __return__.strip()
    """
    return medicated_claim(notes)


def price_range_is_ordered(text: str) -> bool:
    """
    I5: a price that validates has low <= high, and no price text means no price (never estimated).
    post: __return__
    """
    from skin.ingredients.importer import validate_checker_row
    lookup = {"names": {"other": "other"}, "prefixes": [], "whitening": set(), "keys": ["other"]}
    clean, errors, _ = validate_checker_row({"brand": "B", "product_name": "N", "sold_at": "S", "price_bdt_range": text}, lookup)
    if not text.strip():
        return clean["price_min_bdt"] is None and clean["price_max_bdt"] is None
    if any(e.startswith("price") for e in errors):
        return True
    return clean["price_min_bdt"] <= clean["price_max_bdt"]
