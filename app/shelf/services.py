"""
F1 (My Shelf): data access and the analysis the pages show. The pure rules are in shelf.rules; content comes through
skin.db_access (the clash rules) and the ingredient checker (each product's profile and the personal verdict).
"""

import hashlib
import secrets

from django.utils import timezone, translation
from django.utils.translation import gettext

from skin.db_access import get_clash_rules
from skin.ingredients import service as checker
from skin.ingredients.verdict import active_groups

from . import rules
from .models import ROUTINES, STEPS, MyAvoidListEntry, PatchTest, Shelf, ShelfItem

# The My Shelf consent (D1, 13 Dec 2026): its own box on the shelf page, its own version. Bump the version whenever the wording
# in shelf/templates/shelf/shelf.html changes; the page then asks again and nothing new is stored until the user agrees.
SHELF_CONSENT_VERSION = "2026-12-6s"
MAX_ITEMS = 40
MAX_AVOID = 50
# F2: a reaction's shared ingredients leave out water (every list has it, so it says nothing).
NOT_A_SUSPECT = {"aqua"}
# F2: the patch-test tracker counts 7 days; the AAD says 7 to 10 days (a quarter-size spot on the underside of the arm or the bend
# of the elbow, twice a day; wash it off and don't use it again if you react). Page checked 13 Dec 2026, "Last updated: 8/10/21".
PATCH_DAYS = 7
PATCH_SOURCE = {"name": 'American Academy of Dermatology, "How to test skin care products"',
                "url": "https://www.aad.org/public/everyday-care/skin-care-secrets/prevent-skin-problems/test-skin-care-products",
                "date": "2021-08-10"}
NAME_MAX_CHARS = 120
STEP_KEYS = {key for key, _label in STEPS}
ROUTINE_KEYS = {key for key, _label in ROUTINES}
CATEGORY_STEPS = {"cleanser": "cleanser", "toner": "toner", "serum": "serum", "moisturiser": "moisturiser", "sunscreen": "sunscreen"}
# The personal-verdict reasons that are "points" for the whole shelf: pregnancy and reactive or sensitive skin.
POINT_CODES = ("pregnancy", "pregnancy_ask", "reactive_strong", "fragrance_sensitive", "strong_for_sensitive")


def get_shelf(user):
    return Shelf.objects.filter(user=user).first()


def has_consent(user):
    shelf = get_shelf(user)
    return bool(shelf and shelf.consent_version == SHELF_CONSENT_VERSION)


def give_consent(user):
    Shelf.objects.update_or_create(user=user, defaults={"consent_version": SHELF_CONSENT_VERSION, "consent_given_at": timezone.now()})


def product_name(product):
    return " ".join(part for part in (product.brand, product.name, product.variant) if part)[:200]


def item_profile(item):
    """The ingredient checker's profile of a shelf item (a catalogue product's list, or the pasted list)."""
    if item.product_id and item.product is not None:
        return checker.profile_for_product(item.product)
    return checker.profile_for_text(item.inci_text or "")


def _rule_texts(rule):
    bangla = translation.get_language() == "bn"
    return {"code": rule["code"], "level": rule["level"], "provisional": rule["provisional"],
            "title": (rule["title_bn"] if bangla and rule["title_bn"] else rule["title"]),
            "text": (rule["text_bn"] if bangla and rule["text_bn"] else rule["text"]),
            "source_name": rule["source_name"], "source_url": rule["source_url"], "source_date": rule["source_date"]}


def _slot_label(slot):
    return {rules.MORNING: gettext("morning"), rules.NIGHT: gettext("night")}.get(slot, slot)


def analyse(user, with_points=True):
    """
    Everything the shelf page shows, in the active language:
    {"items": [ShelfItem], "notes": [...], "fewer": {"names", "count"} | None, "order": {"morning": [names], "night": [names]},
     "order_source": {...}, "points": [{"name", "texts"}] | None (None: no saved skin profile)}.
    The shared page calls it with with_points=False: points come from the user's skin profile and are never shared.
    """
    items = list(ShelfItem.objects.filter(user=user).select_related("product"))
    rows = checker.tables()["rows"]
    profiles = {item.pk: item_profile(item) for item in items}
    plain = [{"id": item.pk, "routine": item.routine, "step": item.step, "groups": active_groups(profiles[item.pk], rows)}
             for item in items]
    names = {item.pk: item.name for item in items}
    rule_rows = get_clash_rules()
    by_code = {rule["code"]: rule for rule in rule_rows}
    found = rules.clash_notes(plain, rule_rows)
    notes = [{**_rule_texts(by_code[note["code"]]), "slots": [_slot_label(s) for s in note["slots"]],
              "products": [names[pk] for pk in note["item_ids"]]} for note in found]
    fewer = rules.fewer_actives(found)
    order = rules.suggested_order(plain)
    result = {"items": items, "notes": notes,
              "fewer": {"names": [names[pk] for pk in fewer["item_ids"]], "count": fewer["count"]} if fewer else None,
              "order": {slot: [names[pk] for pk in ids] for slot, ids in order.items()}, "order_source": rules.ORDER_SOURCE,
              "points": None}
    if with_points:
        # The owner's page only: points, reactions, the avoid list and patch tests are never on the shared page.
        result["points"] = _points(user, items, profiles)
        result["reactions"] = _reactions(items, profiles, rows)
        result["avoid"] = avoid_entries(user, rows)
        result["patch"] = _patch_tests(user)
        for item in items:
            item.patch = result["patch"].get(item.pk)        # for the page: this product's patch test, or None
    return result


def _item_keys(profile):
    """The recognised ingredient keys of a product, in list order, once each."""
    return list(dict.fromkeys(i["key"] for i in profile.get("items", []) if i.get("key")))


def _reactions(items, profiles, rows):
    """
    F2: the products the user reacted to and the ingredients that two or more of them share, as facts (never a cause):
    {"products": [names], "shared": [{"key", "label", "products": [names]}]}.
    """
    reacted = [item for item in items if item.reacted]
    seen = {}
    for item in reacted:
        for key in _item_keys(profiles[item.pk]):
            if key not in NOT_A_SUSPECT:
                seen.setdefault(key, []).append(item.name)
    shared = [{"key": key, "label": checker.label_for(key, rows), "products": names} for key, names in seen.items() if len(names) > 1]
    return {"products": [item.name for item in reacted], "shared": shared}


def avoid_keys(user):
    """The keys on the user's avoid list, for the checker: only with the current My Shelf consent (none for anyone else)."""
    if not getattr(user, "is_authenticated", False) or not has_consent(user):
        return []
    return list(MyAvoidListEntry.objects.filter(user=user).values_list("ingredient_key", flat=True))


def avoid_entries(user, rows=None):
    rows = rows if rows is not None else checker.tables()["rows"]
    return [{"pk": e.pk, "key": e.ingredient_key, "label": checker.label_for(e.ingredient_key, rows)}
            for e in MyAvoidListEntry.objects.filter(user=user)]


def known_ingredient(key):
    return bool(key) and len(key) <= 120 and key in checker.tables()["rows"]


def _patch_tests(user):
    """{item pk: {"day": 1..PATCH_DAYS, or None once the days are over, "outcome", "started_on"}}."""
    today = timezone.localdate()
    out = {}
    for test in PatchTest.objects.filter(user=user):
        day = (today - test.started_on).days + 1
        out[test.item_id] = {"day": day if day <= PATCH_DAYS else None, "outcome": test.outcome, "started_on": test.started_on}
    return out


def _points(user, items, profiles):
    from skin.checker_views import user_facts        # local: the checker views import the skin views
    facts = user_facts(user)
    if facts is None:
        return None
    points = []
    for item in items:
        personal = checker.check(profiles[item.pk], facts)["personal"] or {}
        texts = [r["text"] for r in personal.get("reasons", []) if r["code"] in POINT_CODES]
        if texts:
            points.append({"name": item.name, "texts": list(dict.fromkeys(texts))})
    return points


def _hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def new_share_link(shelf):
    """Turn sharing on with a new unguessable link (the old one stops working). Only the link's SHA-256 is stored."""
    token = secrets.token_urlsafe(18)
    shelf.share_on, shelf.share_token_hash, shelf.share_created_at = True, _hash(token), timezone.now()
    shelf.save(update_fields=["share_on", "share_token_hash", "share_created_at"])
    return token


def share_off(shelf):
    shelf.share_on, shelf.share_token_hash, shelf.share_created_at = False, "", None
    shelf.save(update_fields=["share_on", "share_token_hash", "share_created_at"])


def shared_shelf(token):
    """The shelf a share link points to, or None (sharing off, a revoked link or a guess)."""
    if not token:
        return None
    return Shelf.objects.filter(share_on=True, share_token_hash=_hash(token)).select_related("user").first()


def delete_shelf_data(user):
    """
    Every My Shelf row of the user: items (with their patch tests), the avoid list, the shelf row with its consent and share
    link. Returns how many rows.
    """
    count = PatchTest.objects.filter(user=user).delete()[0]
    count += ShelfItem.objects.filter(user=user).delete()[0]
    count += MyAvoidListEntry.objects.filter(user=user).delete()[0]
    return count + Shelf.objects.filter(user=user).delete()[0]
