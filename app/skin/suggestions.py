"""
BIZ-1 (owner decision N-21, 13 Dec 2026): which checked catalogue products may appear under a routine step or a goal.
Pure functions over plain dicts: no models, no settings, no cache (skin/product_suggestions.py feeds them).

A product is suggested for a step (or a goal) only if ALL of these hold (RULES, in this order):
  list      a checked, full ingredient list: a list we read, no name we could not recognise, not cut short
  key       the step's (goal's) key ingredient is in it, not low in the list (position weight >= KEY_MIN_WEIGHT)
  strong    every strong active in it belongs to the step (goal): no acid or retinoid the plan didn't choose (review M2)
  category  the right kind of product for the step (STEP_CATEGORIES)
  safety    no "Caution", "Caution: medicine" or "Not suggested" finding (safety level banned / restricted, or not_suggested)
  verdict   the personal verdict is "Good fit", and nothing on the user's own avoid list
  pregnancy for a pregnant user: no pregnancy flag, and (decision 8) the product's own pregnancy_safe flag set by an admin
  listed    active, not hidden by an admin, with a price and an https link to an allowed shop
At most MAX_PER_GROUP per step or goal, ordered by fit (how high the key ingredient is in the list), then price, then id.
Commission never counts: a candidate's "commission" is never read.
"""

from urllib.parse import urlsplit

MAX_PER_GROUP = 3
KEY_MIN_WEIGHT = 0.4            # match.position_weight: 1.0 in the first 5 names, 0.7 to 10, 0.4 after; lower = after a line
CAUTION_LEVELS = frozenset({"banned", "restricted"})
GOOD_FIT = "good_fit"
RULES = ("list", "key", "strong", "category", "safety", "verdict", "pregnancy", "listed")
URL_MAX = 1000

# A routine step's product type (Ingredient.product_type, e.g. "serum/cream") -> the catalogue categories that fill it.
# A type with no entry here ("eye cream") gets no suggestion: an honest empty step, never a guess.
STEP_CATEGORIES = {
    "serum": ("serum",), "gel": ("serum",), "oil": ("serum",),
    "cream": ("moisturiser",), "moisturizer": ("moisturiser",), "moisturiser": ("moisturiser",),
    "toner": ("toner",), "cleanser": ("cleanser", "soap"), "sunscreen": ("sunscreen",),
    "all": ("serum", "moisturiser", "toner"),
}
SUGGEST_CATEGORIES = frozenset(c for cats in STEP_CATEGORIES.values() for c in cats)


def categories_for(product_type):
    """The categories that fill a step of this product type (a frozenset; empty when none)."""
    parts = [p.strip().lower() for p in str(product_type or "").split("/")]
    return frozenset(c for p in parts for c in STEP_CATEGORIES.get(p, ()))


def safe_link(url):
    """An https link with a host and no credentials."""
    try:
        parts = urlsplit(url or "")
    except ValueError:
        return False
    return (parts.scheme == "https" and bool(parts.hostname) and not parts.username and not parts.password
            and len(url) <= URL_MAX)


def on_hosts(url, hosts):
    """Whether an https link is on one of `hosts` or their subdomains (None: any host)."""
    if not safe_link(url):
        return False
    if hosts is None:
        return True
    host = (urlsplit(url).hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in hosts)


def shop_link(buy_link, source_url, source_kind, hosts=None):
    """
    The shop link of a product: its buy link, or the shop page its list was copied from (a retailer). "" when none.
    `hosts` (Django review M3): only links on these shops (None: any https host).
    """
    if on_hosts(buy_link, hosts):
        return buy_link
    if source_kind == "retailer" and on_hosts(source_url, hosts):
        return source_url
    return ""


def shop_host(url):
    """The shop's host for display and the staff counts ("www." dropped); "" for no link."""
    host = (urlsplit(url).hostname or "") if safe_link(url) else ""
    return host[4:] if host.startswith("www.") else host


def fit(candidate, keys):
    """How well a product fills a step or goal: the highest position weight of its key ingredients (0 when absent)."""
    weights = candidate.get("weights") or {}
    return max((weights.get(k, 0) for k in keys), default=0)


def listed(candidate):
    """The rules that don't depend on the user: active, not hidden, a price, a shop link (rule "listed")."""
    price = candidate.get("price")
    return (bool(candidate.get("active")) and not candidate.get("hidden") and isinstance(price, int) and price > 0
            and safe_link(candidate.get("shop_url")))


def full_list(candidate):
    """Rule "list": a list we read in full, every name recognised."""
    return bool(candidate.get("has_list")) and not candidate.get("unknown") and not candidate.get("truncated")


def safety_ok(candidate):
    """Rule "safety": no "Caution", "Caution: medicine" or "Not suggested" finding."""
    return candidate.get("safety_level") not in CAUTION_LEVELS and not candidate.get("not_suggested")


def failed_rules(candidate, keys, categories, pregnant=False):
    """The rules (RULES order) a candidate breaks for a step or goal whose key ingredients are `keys`; [] = may be suggested."""
    failed = []
    if not full_list(candidate):
        failed.append("list")
    if fit(candidate, keys) < KEY_MIN_WEIGHT:
        failed.append("key")
    if not set(candidate.get("strong") or ()) <= set(keys):
        failed.append("strong")
    if candidate.get("category") not in categories:
        failed.append("category")
    if not safety_ok(candidate):
        failed.append("safety")
    if candidate.get("verdict") != GOOD_FIT or candidate.get("avoid_hit"):
        failed.append("verdict")
    if pregnant and (candidate.get("pregnancy_flag") or not candidate.get("pregnancy_safe")):
        failed.append("pregnancy")
    if not listed(candidate):
        failed.append("listed")
    return failed


def order_key(candidate, keys):
    """Fit first (higher first), then price (lower first), then id: never commission."""
    return (-fit(candidate, keys), candidate.get("price") or 0, candidate.get("pk") or 0)


def pick(candidates, keys, categories, pregnant=False, limit=MAX_PER_GROUP, exclude=()):
    """The suggestions for one step or goal: those breaking no rule, best fit first, then cheapest, at most `limit`."""
    seen, ok = set(exclude), []
    for c in candidates:
        if c.get("pk") in seen or failed_rules(c, keys, categories, pregnant):
            continue
        seen.add(c.get("pk"))
        ok.append(c)
    return sorted(ok, key=lambda c: order_key(c, keys))[:max(0, limit)]
