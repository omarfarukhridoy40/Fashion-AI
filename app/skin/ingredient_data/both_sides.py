"""
IC-11 (owner decision N-16; Sprint 11): both sides for the common actives. What it may do, what to know, and the
pregnancy point where a checked source states one (empty otherwise), each with the sources it rests on (opened on
12 Dec 2026). Research notes, with what each source says: docs/research/ic11-actives-part-a.md and -part-b.md.
Bangla is PROVISIONAL (not yet checked by a native speaker). Wording per N-15: no commands, no "safe".

BOTH_SIDES is seeded onto existing Ingredient rows (load_initial_data, migration 0048; empty fields only, so admin edits
stay). RINSE_OFF_VARIANTS replace an entry in rinse-off products (salicylic acid in a dandruff shampoo). PROPOSED is not
seeded: those keys don't exist yet (retinal, adapalene, ketoconazole, permethrin, coal tar) or splitting one is the
owner's call (arbutin is today a synonym of alpha_arbutin; the EU treats them as different substances).
"""

from .both_sides_a import ACTIVES as _BRIGHTENING_AND_SUPPORT
from .both_sides_b import ACTIVES as _ACIDS_RETINOIDS_AND_MEDICATED
from .both_sides_b import PROPOSED_KEY_ACTIVES, SHAMPOO_VARIANTS

BOTH_SIDES = {key: value for key, value in {**_BRIGHTENING_AND_SUPPORT, **_ACIDS_RETINOIDS_AND_MEDICATED}.items() if key != "arbutin"}
RINSE_OFF_VARIANTS = dict(SHAMPOO_VARIANTS)
PROPOSED = {**PROPOSED_KEY_ACTIVES, "arbutin": _BRIGHTENING_AND_SUPPORT["arbutin"]}


_FIELDS = (("may_do", "may_do"), ("may_do_bn", "may_do_bn"), ("to_know", "to_know"), ("to_know_bn", "to_know_bn"),
           ("pregnancy_note", "pregnancy"), ("pregnancy_note_bn", "pregnancy_bn"))


def load_both_sides(Ingredient, both_sides=None, rinse_off=None):
    """Fill the both-sides texts on existing Ingredient rows; a field that already has text (an admin's edit) is kept."""
    both_sides = BOTH_SIDES if both_sides is None else both_sides
    rinse_off = RINSE_OFF_VARIANTS if rinse_off is None else rinse_off
    changed = 0
    for ingredient in Ingredient.objects.filter(key__in=both_sides):
        entry, fields = both_sides[ingredient.key], []
        for field, name in _FIELDS:
            if not getattr(ingredient, field) and entry.get(name):
                setattr(ingredient, field, entry[name])
                fields.append(field)
        if not ingredient.both_sides_sources and entry.get("sources"):
            ingredient.both_sides_sources = list(entry["sources"])
            fields.append("both_sides_sources")
        if not ingredient.rinse_off_both_sides and ingredient.key in rinse_off:
            ingredient.rinse_off_both_sides = dict(rinse_off[ingredient.key])
            fields.append("rinse_off_both_sides")
        if fields:
            ingredient.save(update_fields=fields)
            changed += 1
    return changed
