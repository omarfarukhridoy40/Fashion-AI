"""
BIZ-1 (owner decision N-21): checked catalogue products under a routine step or a goal, fed to the pure rules in
skin/suggestions.py. The rules' docstring lists them; invariant R3 (docs/design/invariants.md) is their property test.

candidate_index()      products passing the rules that don't depend on the user (cached per content version; shared)
suggestions_for(...)   the groups for one result: each routine step, then each goal that isn't waiting, at most 3 each
go_target(product)     the shop link a suggested product clicks out to, or "" (the /go/ view's gate)
"""

from django.conf import settings
from django.db.models import Q
from django.urls import reverse
from django.utils.translation import gettext, gettext_noop

from . import suggestions as rules
from .content_cache import content_get, content_set, versioned_key
from .db_access import INGREDIENT_KB_CACHE_KEY, get_ingredient_db
from .ingredients import service as checker
from .ingredients.verdict import EXFOLIANT_FAMILIES, STRONG_DEFAULT, STRONG_FLAGS, check as run_check
from .localize import localize_text
from .models import Product

TITLE = gettext_noop("Products that pass every check")
INTRO = gettext_noop("From our checked list, only products that pass every check: a full ingredient list we could read, the key "
                     "ingredient high in it, the right kind of product, nothing marked Caution, and a Good fit for you. Best fit "
                     "first, then the lower price. Never ordered by commission.")
COMMISSION = gettext_noop("We may earn a commission if you buy through these links. It never changes which products we show or "
                          "their order.")
RETAILER = gettext_noop("This list was copied from a shop's page; packs can differ, so the label on your pack is the one that "
                        "counts.")
EMPTY = gettext_noop("No product in our list passes every check for this yet.")
PREGNANT = gettext_noop("During pregnancy we only suggest products our team has also checked for pregnancy.")
GOAL = gettext_noop("For your goal: %(goal)s")
SEE_CHECK = gettext_noop("See the full check")
BUY = gettext_noop("View at the shop")
PREGNANCY_CODES = {"pregnancy", "pregnancy_ask", "pregnant_unchecked"}


STRONG_MIN_WEIGHT = 0.2       # a strong active counts from "after a line" up (match.position_weight), as the verdict's own


def _weights(profile):
    weights = {}
    for item in profile["items"]:
        for key in (item["key"], item["family"]):
            if key:
                weights[key] = max(weights.get(key, 0), item["weight"])
    return weights


def _strong(profile):
    """Healthcare review M2: the strong actives in a list (a retinoid, an exfoliating acid, a strong flag), not trace amounts."""
    flagged = {k for flag in STRONG_FLAGS for k in (profile.get("flags") or {}).get(flag, [])}
    found = []
    for item in profile["items"]:
        if item["weight"] < STRONG_MIN_WEIGHT:
            continue
        for key in (item["key"], item["family"]):
            if key and (key in STRONG_DEFAULT or key in EXFOLIANT_FAMILIES or key in flagged):
                found.append(key)
    return sorted(set(found))


def _price(product):
    return product.price_min_bdt or product.price_bdt


def shop_hosts():
    """Django review M3: the shops a suggestion may click out to (settings.SUGGEST_SHOP_HOSTS)."""
    return tuple(h.lower() for h in getattr(settings, "SUGGEST_SHOP_HOSTS", ()) if h)


def candidate_index():
    """
    {pk: candidate} for the products that pass the user-independent rules (list, safety, listed) in a suggestable category.
    Built once per content version (a Product save bumps it) and shared by everyone: nothing personal is in it.
    """
    key = versioned_key(f"biz1_candidates:v2:{INGREDIENT_KB_CACHE_KEY}:{','.join(shop_hosts())}")
    cached = content_get(key)
    if cached is not None:
        return cached
    t = checker.tables()
    rows = {}
    products = (Product.objects.filter(is_active=True, is_demo=False, suggest_hidden=False, has_inci=True,
                                       category_id__in=sorted(rules.SUGGEST_CATEGORIES))
                .filter(Q(price_min_bdt__gt=0) | Q(price_bdt__gt=0)))
    for product in products:
        link = rules.shop_link(product.buy_link, product.source_url, product.source_kind, shop_hosts())
        if not link:
            continue
        profile = checker.profile_for_product(product)
        safety = run_check(profile, None, t)["safety"]
        candidate = {
            "pk": product.pk, "brand": product.brand, "name": product.name, "variant": product.variant,
            "category": product.category_id, "has_list": bool(profile.get("has_list")),
            "unknown": len(profile.get("unknown") or []), "truncated": bool(profile.get("truncated")),
            "weights": _weights(profile), "strong": _strong(profile), "safety_level": safety["level"],
            "not_suggested": any(f.get("not_suggested") for f in safety["findings"]),
            "pregnancy_flag": any(f["code"] == "gtk_pregnancy" for f in safety["findings"]),
            "pregnancy_safe": product.pregnancy_safe, "active": product.is_active, "hidden": product.suggest_hidden,
            "price": _price(product), "price_max": product.price_max_bdt, "shop_url": link, "source_kind": product.source_kind,
        }
        if rules.full_list(candidate) and rules.safety_ok(candidate) and rules.listed(candidate):
            rows[product.pk] = candidate
    content_set(key, rows)
    return rows


def go_target(product):
    """The shop link of a suggestable imported product (it passes every user-independent rule), else ""."""
    candidate = candidate_index().get(product.pk)
    return candidate["shop_url"] if candidate else ""


def _without(keys, user):
    """
    The user's facts with this step's (goal's) own keys taken out of their routine: a suggestion fills that step, it is not an
    extra product on top of it (else every step's product would read "Not needed" or "already has"). Clashes with the
    routine's other steps still count.
    """
    drop = set(keys)
    return dict(user, **{part: [k for k in user.get(part) or [] if k not in drop] for part in ("routine_keys", "am", "pm")})


def _personal(candidate, product, user, drop, tables, my_avoid):
    found = run_check(checker.profile_for_product(product), _without(drop, user), tables)
    personal = found["personal"] or {}
    reasons = {r["code"] for r in personal.get("reasons", [])}
    return dict(candidate, verdict=personal.get("verdict"),
                avoid_hit=bool(checker._my_avoid_hits(found["ingredients"], my_avoid)),
                pregnancy_flag=candidate["pregnancy_flag"] or bool(reasons & PREGNANCY_CODES))


PROFILE_FIELDS = ("brand", "name", "variant", "aliases", "category", "inci_raw", "source_kind", "source_url", "checked_on",
                  "medicated_claim")
BATCH = 8


def evaluate(pool, keys, categories, user, my_avoid=(), exclude=(), limit=rules.MAX_PER_GROUP, fills_step=True):
    """
    `fills_step` (healthcare review H1): a step's (or a "cheaper fit"'s) product fills that slot, so its keys leave the routine
    for the verdict; a goal's product is used on top of the routine, so the verdict sees the whole routine.
    The suggestions (shown form) for one step, goal or "cheaper fits" list. Review H1: the pool is walked best first (the
    rules' own order: fit, then price) and the personal check runs only until `limit` products pass; rules.pick then re-checks
    every rule on those, so the answer equals pick() over the whole pool.
    """
    t = checker.tables()
    ordered = sorted((c for c in pool if c["pk"] not in exclude and c["category"] in categories
                      and rules.fit(c, keys) >= rules.KEY_MIN_WEIGHT), key=lambda c: rules.order_key(c, keys))
    passed, products = [], {}
    for start in range(0, len(ordered), BATCH):
        chunk = ordered[start:start + BATCH]
        products.update(Product.objects.only(*PROFILE_FIELDS).in_bulk([c["pk"] for c in chunk]))
        for c in chunk:
            if c["pk"] not in products:
                continue
            c = _personal(c, products[c["pk"]], user, keys if fills_step else (), t, my_avoid)
            if not rules.failed_rules(c, keys, categories, user["pregnant"]):
                passed.append(c)
        if len(passed) >= limit:
            break
    return [_show(c) for c in rules.pick(passed, keys, categories, pregnant=user["pregnant"], limit=limit, exclude=exclude)]


def _goal_keys(goal):
    keys = []
    for text in goal.get("phase3_ingredients") or []:
        keys += [k for k in checker.profile_for_text(text)["keys"] if k not in keys]
    return keys


def _show(candidate):
    return {"pk": candidate["pk"], "brand": candidate["brand"], "name": candidate["name"], "variant": candidate["variant"],
            "price_min": candidate["price"], "price_max": candidate["price_max"] if candidate["price_max"] != candidate["price"] else None,
            "shop": rules.shop_host(candidate["shop_url"]), "retailer": candidate["source_kind"] == "retailer",
            "go_url": reverse("product_go", args=[candidate["pk"]]), "check_url": reverse("product_check", args=[candidate["pk"]])}


def suggestions_for(result, answers, sensitive, my_avoid=()):
    """
    The BIZ-1 block for one engine result, or None (an error, or a red-flag result: a dermatologist first).
    {"groups": [{"kind": "step"|"goal", "key", "label", "products": [...]}], texts...}. Each product is shown once.
    """
    if not result or result.get("error") or result.get("red_flag"):
        return None
    user = checker.checker_user(result, answers, sensitive)
    if user is None:
        return None
    t = checker.tables()
    ingredient_db = get_ingredient_db()
    index = candidate_index()
    steps = [("step", key, [key], rules.categories_for((ingredient_db.get(key) or {}).get("product_type")),
              checker.label_for(key, t["rows"])) for key in (result.get("recommendation") or {}).get("ingredient_keys") or []]
    goals = []
    for goal in result.get("goal_roadmap") or []:
        keys = [] if goal.get("is_blocked") else _goal_keys(goal)
        if keys:
            cats = frozenset().union(*(rules.categories_for((ingredient_db.get(k) or {}).get("product_type")) for k in keys))
            goals.append(("goal", goal["goal_key"], keys, cats, gettext(GOAL) % {"goal": localize_text(goal["goal_label"])}))
    shown, groups = set(), []
    for kind, key, keys, cats, label in steps + goals:
        picked = evaluate(index.values(), keys, cats, user, my_avoid, exclude=shown, fills_step=kind == "step")
        shown.update(p["pk"] for p in picked)
        groups.append({"kind": kind, "key": key, "label": label, "products": picked})
    return {"groups": groups, "any": any(g["products"] for g in groups), "title": gettext(TITLE), "intro": gettext(INTRO),
            "commission": gettext(COMMISSION), "retailer_note": gettext(RETAILER), "empty": gettext(EMPTY),
            "pregnant_note": gettext(PREGNANT) if user["pregnant"] else "", "see_check": gettext(SEE_CHECK), "buy": gettext(BUY)}
