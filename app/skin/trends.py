"""
TR-1: Trend Picks. Since IC-4 (Sprint 9) the ingredient list and the verdict come from the one checker engine,
skin/ingredients/ (match.py, verdict.py, service.py); this module keeps only the curated items' fit rule.

Wording rule: a product is never said to treat, cure or fix anything.
"""

from .ingredients.parse import MAX_INCI_CHARS, MAX_TOKENS          # noqa: F401  (the trend pages' limits)
from .ingredients.verdict import CARE, GOOD, NOT_FOR_YOU, NOT_NEEDED  # noqa: F401  (re-exported for trend_views and tests)


def item_fits(item, user):
    """
    Whether a curated trend item fits this user: every condition the owner set must match (an empty condition
    matches everyone). -> (fits, [(condition, matched value), ...] for the reason line)
    item: {"concerns", "skin_types", "personas", "seasons", "budgets"} lists; user: "concerns", "skin_type",
    "persona", "season", "budget".
    """
    matched = []
    concerns = set(item.get("concerns") or [])
    if concerns:
        hit = sorted(concerns & set(user.get("concerns") or []))
        if not hit:
            return False, []
        matched.append(("concerns", hit))
    for field, value_key in (("skin_types", "skin_type"), ("personas", "persona"), ("seasons", "season"), ("budgets", "budget")):
        wanted = item.get(field) or []
        if wanted:
            if user.get(value_key) not in wanted:
                return False, []
            matched.append((value_key, user.get(value_key)))
    return True, matched
