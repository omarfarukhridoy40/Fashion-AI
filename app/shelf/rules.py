"""
F1 (My Shelf): the pure rules. Never imports models (like skin/logic.py): items and rules come in as plain data from
shelf.services (the rules through skin.db_access.get_clash_rules).

An item: {"id", "routine": am | pm | both | none, "groups": [...], "step"}. A rule: a skin.ClashRule row as db_access gives it.
"""

MORNING, NIGHT = "morning", "night"
_IN_SLOT = {MORNING: {"am", "both"}, NIGHT: {"pm", "both"}}

# The usual order, thinnest to thickest (Cleveland Clinic): cleanser, toner, serum (at night a retinoid instead), face oil just
# before the moisturiser, moisturiser, and sunscreen as the last morning step (not used at night). "Other" has no sourced place
# (healthcare review M7): it is listed apart as "not placed", never guessed into the order.
STEP_ORDER = ("cleanser", "toner", "serum", "treatment", "oil", "moisturiser", "sunscreen")
ORDER_SOURCE = {"name": 'Cleveland Clinic, "The Correct Order for Skin Care Products"',
                "url": "https://health.clevelandclinic.org/proper-skin-care-product-order", "date": "2025-09-05"}


def _in_use(items):
    return [i for i in items if i.get("routine") in ("am", "pm", "both")]


def _slots(rule, items):
    """[(slot, items)] the rule is checked in: the evening, each routine, or the whole shelf in use."""
    when = rule.get("when")
    if when == "same_evening":
        return [(NIGHT, [i for i in items if i.get("routine") in _IN_SLOT[NIGHT]])]
    if when == "same_routine":
        return [(slot, [i for i in items if i.get("routine") in _IN_SLOT[slot]]) for slot in (MORNING, NIGHT)]
    if when == "any":
        return [("", _in_use(items))]
    return []


def _involved(rule, items):
    """The ids of the products that make the rule apply in these items (in shelf order), or []."""
    has_a = [i for i in items if rule["group_a"] in i.get("groups", ())]
    if not rule.get("group_b"):
        return [i["id"] for i in has_a] if len(has_a) >= max(int(rule.get("min_products") or 2), 2) else []
    has_b = [i for i in items if rule["group_b"] in i.get("groups", ())]
    paired = {a["id"] for a in has_a for b in has_b if a["id"] != b["id"]} | \
             {b["id"] for b in has_b for a in has_a if a["id"] != b["id"]}
    return [i["id"] for i in items if i["id"] in paired]


def clash_notes(items, rules):
    """
    [{"code", "slots": [morning | night] (empty for an "anywhere" rule), "item_ids"}] in rule order. A rule that applies to the
    same products in the morning and at night is one note naming both slots. A product never clashes with itself.
    """
    notes = []
    for rule in rules:
        found = {}
        for slot, slot_items in _slots(rule, items):
            ids = _involved(rule, slot_items)
            if ids:
                found.setdefault(tuple(ids), []).append(slot)
        for ids, slots in found.items():
            notes.append({"code": rule["code"], "slots": [s for s in slots if s], "item_ids": list(ids)})
    return notes


def fewer_actives(notes):
    """
    "If you want fewer actives" (N-15: never "stop"): the product(s) named in the most clash notes, when that is at least two
    notes. {"item_ids", "count"} or None.
    """
    rules_of = {}           # healthcare review L6: a rule met in the morning and at night counts once for a product
    for note in notes:
        for pk in note["item_ids"]:
            rules_of.setdefault(pk, set()).add(note["code"])
    counts = {pk: len(codes) for pk, codes in rules_of.items()}
    top = max(counts.values(), default=0)
    if top < 2:
        return None
    return {"item_ids": [pk for pk in counts if counts[pk] == top], "count": top}


def suggested_order(items):
    """
    {"morning": [ids], "night": [ids], "unplaced": [ids], "retinoid_moved": [ids]}: thinnest to thickest (STEP_ORDER); the same
    step keeps the shelf order. A product with no sourced step ("other") is "unplaced" (healthcare review M7). A retinoid set for
    the morning is left out of the morning order and named in "retinoid_moved": the cited order uses it at night (M8).
    """
    rank = {step: n for n, step in enumerate(STEP_ORDER)}
    placed = [i for i in items if i.get("step") in rank]

    def ordered(slot):
        chosen = [i for i in placed if i.get("routine") in _IN_SLOT[slot] and not (slot == NIGHT and i.get("step") == "sunscreen")
                  and not (slot == MORNING and "retinoid" in i.get("groups", ()))]
        return [i["id"] for i in sorted(chosen, key=lambda i: rank[i["step"]])]

    return {MORNING: ordered(MORNING), NIGHT: ordered(NIGHT),
            "unplaced": [i["id"] for i in _in_use(items) if i.get("step") not in rank],
            "retinoid_moved": [i["id"] for i in placed if i.get("routine") in _IN_SLOT[MORNING] and "retinoid" in i.get("groups", ())]}
