"""
L-4 + P-1: the product catalogue rules, as pure functions (no models, no settings).

The catalogue starts empty or holds demo rows. A product is only ever shown when a real row
matches the routine; nothing is generated. Matching uses ALL of a product's ingredient keys,
the user's skin type, sensitivity, and (decision 8) the product's own pregnancy_safe flag.
"""

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SHOPS = (("daraz", "Daraz"), ("brand_site", "Brand site"), ("facebook_verified", "Verified Facebook shop"))
SHOP_KEYS = tuple(key for key, _label in SHOPS)
# L-4 review M1: a shop's links must be on that shop's own hosts, so its affiliate tag never goes to another site.
# A brand site can be any https host (one per brand).
SHOP_HOSTS = {"daraz": ("daraz.com.bd",), "facebook_verified": ("facebook.com", "fb.com"), "brand_site": None}
SKIN_TYPES = ("Oily", "Dry", "Combination", "Normal")
BUDGET_TIERS = ("low", "medium", "high")
PRICE_MIN, PRICE_MAX = 1, 100_000
NAME_MAX, NOTE_MAX, URL_MAX = 300, 300, 1000
MAX_KEYS = 10
_PARAM = re.compile(r"^[A-Za-z0-9_.-]{1,40}$")


def product_keys(product):
    """Every ingredient key of a product, primary first, no repeats."""
    extra = getattr(product, "ingredient_keys", None)
    extra = extra if isinstance(extra, list) else []          # review M2: bad JSON in admin never breaks the page
    keys = [getattr(product, "ingredient_key", "")] + extra
    return list(dict.fromkeys(k for k in keys if isinstance(k, str) and k))


def skin_types_of(product):
    raw = getattr(product, "compatible_skin_types", "") or ""
    return [t.strip() for t in raw.split(",") if t.strip()]


def product_fits(product, skin_type, sensitive=False, pregnant=False, show_demo=False):
    """Whether a product may be shown to this user (the routine-key match is done by match_products)."""
    if not getattr(product, "is_active", False):
        return False
    if getattr(product, "is_demo", False) and not show_demo:
        return False                       # demo rows never reach real users (DEBUG off)
    if pregnant and not getattr(product, "pregnancy_safe", False):
        return False                       # decision 8: the product's own flag, not just its main ingredient
    if sensitive and not getattr(product, "sensitivity_safe", False):
        return False
    types = skin_types_of(product)
    return not types or skin_type in types


def match_products(routine_keys, products, skin_type, sensitive=False, pregnant=False, show_demo=False):
    """
    {routine key: [products]} in routine order. A product with several keys is listed once, under the first
    routine key it carries. Products are sorted cheapest tier first, then price, then name.
    """
    order = {"low": 0, "medium": 1, "high": 2}
    groups, placed = {}, set()
    for key in routine_keys:
        for product in products:
            if product.pk in placed or key not in product_keys(product):
                continue
            if product_fits(product, skin_type, sensitive, pregnant, show_demo):
                groups.setdefault(key, []).append(product)
                placed.add(product.pk)
    for group in groups.values():
        group.sort(key=lambda p: (order.get(p.budget_tier, 9), p.price_bdt or 10**9, p.name))
    return groups


def with_affiliate(url, param="", value=""):
    """The shop URL with the affiliate tag added (or replaced) as a query parameter; unchanged without one."""
    if not url or not param or not value or not _PARAM.match(param):
        return url
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != param] + [(param, value)]
    return urlunsplit(parts._replace(query=urlencode(query)))


def safe_shop_url(url):
    """Only https URLs with a host and no credentials are ever redirected to."""
    try:
        parts = urlsplit(url or "")
    except ValueError:
        return False
    return parts.scheme == "https" and bool(parts.hostname) and not parts.username and not parts.password and len(url) <= URL_MAX


def host_fits_shop(url, shop):
    """Whether an https URL is on one of the shop's own hosts (or its subdomains)."""
    if not safe_shop_url(url):
        return False
    hosts = SHOP_HOSTS.get(shop, ())
    if hosts is None:
        return True
    host = (urlsplit(url).hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in hosts)


def _flag(value, default=False):
    text = (value or "").strip().lower()
    if not text:
        return default, None
    if text in ("1", "yes", "true", "y"):
        return True, None
    if text in ("0", "no", "false", "n"):
        return False, None
    return default, f"not yes/no: {value!r}"


def validate_row(row, known_keys):
    """
    One CSV row -> (clean dict, [errors]). Columns: name, shop, url, price_bdt, ingredient_keys (separated by ';'),
    pregnancy_safe, skin_types (';'), sensitivity_safe, budget_tier, note, active, demo.
    """
    errors = []
    get = lambda name: (row.get(name) or "").strip()      # noqa: E731
    name, shop, url, note = get("name"), get("shop"), get("url"), get("note")
    if not name or len(name) > NAME_MAX:
        errors.append("name: required, at most 300 characters")
    if shop not in SHOP_KEYS:
        errors.append(f"shop: one of {', '.join(SHOP_KEYS)}")
    if not safe_shop_url(url):
        errors.append("url: an https link with a host")
    elif shop in SHOP_KEYS and not host_fits_shop(url, shop):
        errors.append(f"url: not a {shop} address")
    try:
        price = int(get("price_bdt"))
        if not PRICE_MIN <= price <= PRICE_MAX:
            raise ValueError
    except ValueError:
        price = None
        errors.append(f"price_bdt: a whole number from {PRICE_MIN} to {PRICE_MAX}")
    keys = list(dict.fromkeys(k.strip() for k in get("ingredient_keys").split(";") if k.strip()))
    if not keys or len(keys) > MAX_KEYS:
        errors.append(f"ingredient_keys: 1 to {MAX_KEYS}, separated by ';'")
    unknown = [k for k in keys if k not in known_keys]
    if unknown:
        errors.append(f"ingredient_keys: unknown {', '.join(unknown)}")
    types = list(dict.fromkeys(t.strip().title() for t in get("skin_types").split(";") if t.strip()))
    bad_types = [t for t in types if t not in SKIN_TYPES]
    if bad_types:
        errors.append(f"skin_types: unknown {', '.join(bad_types)} (use {', '.join(SKIN_TYPES)}; blank = all)")
    tier = get("budget_tier").lower() or "medium"
    if tier not in BUDGET_TIERS:
        errors.append("budget_tier: low, medium or high")
    if len(note) > NOTE_MAX:
        errors.append("note: at most 300 characters")
    flags = {}
    for column, default in (("pregnancy_safe", False), ("sensitivity_safe", False), ("active", True), ("demo", False)):
        flags[column], problem = _flag(row.get(column), default)
        if problem:
            errors.append(f"{column}: {problem}")
    clean = {"name": name, "shop": shop, "buy_link": url, "price_bdt": price, "ingredient_key": keys[0] if keys else "",
             "ingredient_keys": keys, "compatible_skin_types": ",".join(types), "budget_tier": tier, "note": note,
             "pregnancy_safe": flags["pregnancy_safe"], "sensitivity_safe": flags["sensitivity_safe"],
             "is_active": flags["active"], "is_demo": flags["demo"]}
    return clean, errors
