"""
content_sync.py — bring the engine's content tables in line with seed content.

`load_initial_data` only ever creates rows (get_or_create), so a database seeded
before a content review keeps the old text, the old keywords and the old conflict
pairs forever (brief E-1). This module updates existing rows by their natural key,
creates missing ones and deactivates rows a review retired.

It works with real models (the `load_initial_data --update` command) and with the
historical models a data migration gets from `apps.get_model`, because every
model is looked up through the `get_model(name)` callable passed in.

Content shape: the same dicts `load_initial_data` defines (INGREDIENT_DB,
CONCERN_TIMELINES, CONFLICT_PAIRS, AVOID_MAP, PLAIN_TEXT_KEYWORDS, NEXT_GOALS,
MASK_DB, GOALS_DB). Any subset may be passed. A field missing from an item, or
missing from the (historical) model, is left alone, so older snapshots still apply.

Retired content shape (all optional):
    {"conflict_pairs": [(a, b)], "keywords": [(concern, keyword)],
     "avoid": [(concern, name)], "masks": [name], "ingredients": [key],
     "goals": [key], "timelines": [concern], "next_goals": [concern]}
Retired rows are deactivated (is_active=False), never deleted.

BACKWARD COMPATIBILITY: data migrations (0004 onwards) import this module, so
it is not frozen. Keep its behaviour backward compatible. If its semantics ever
have to change, copy the old version into the migrations that rely on it first.
"""

# ARC-1: the cache is cleared by bumping the content version (skin/content_cache.py,
# which imports no models, so data migrations can use it).

_CSV = ",".join
# (content field, model field, converter) per keyed table.
_INGREDIENT_FIELDS = [
    ("label", "label", None), ("why", "why", None), ("targets", "targets", _CSV),
    ("sensitivity_safe", "sensitivity_safe", None), ("dehydrated_safe", "dehydrated_safe", None),
    ("pregnancy_safe", "pregnancy_safe", None), ("caution", "caution", None),
    ("phase_min", "phase_min", None), ("product_type", "product_type", None), ("time", "time", None),
]
_TIMELINE_FIELDS = [("weeks", "weeks", None), ("popup", "popup_text", None), ("purge_warning", "purge_warning", None)]
_MASK_FIELDS = [
    ("benefit", "benefit", None), ("frequency", "frequency", None), ("warning", "warning", None),
    ("for_types", "for_types", _CSV), ("for_concerns", "for_concerns", _CSV), ("avoid_if", "avoid_if", _CSV),
    ("safe_level", "safe_level", None), ("is_fallback", "is_fallback", None),
]
# Fields an admin owns once a row exists: set when the row is created, never
# overwritten by a sync (E-11: moving the fallback flag in admin must stick).
_CREATE_ONLY_FIELDS = {"is_fallback"}
_GOAL_FIELDS = [
    ("label", "label", None), ("roadmap_text", "roadmap_text", None),
    ("requires_stable", "requires_stable", _CSV), ("naturally_supported_by", "naturally_supported_by", _CSV),
]


def _model_has_field(model, name):
    return any(field.name == name for field in model._meta.get_fields())


def _values(model, data, field_map):
    """Model field values for the content fields present in `data` (and on the model)."""
    values = {}
    for src, dest, convert in field_map:
        if src in data and _model_has_field(model, dest):
            value = data[src]
            values[dest] = convert(value) if convert else value
    return values


def _upsert(model, lookup, values, label, changes):
    """Create or update one row by its natural key; always leaves it active."""
    obj = model.objects.filter(**lookup).first()
    if obj is None:
        obj = model.objects.create(**lookup, **values, is_active=True)
        changes.append(f"created {label}")
        return obj
    values = {name: value for name, value in values.items() if name not in _CREATE_ONLY_FIELDS}
    diff = [name for name, value in values.items() if getattr(obj, name) != value]
    if not obj.is_active:
        diff.append("is_active")
    if diff:
        for name, value in values.items():
            setattr(obj, name, value)
        obj.is_active = True
        obj.save()
        changes.append(f"updated {label}: {', '.join(diff)}")
    return obj


def _retire(model, lookup, label, changes):
    if model.objects.filter(is_active=True, **lookup).update(is_active=False):
        changes.append(f"retired {label}")


def _sync_children(child_model, parent_field, parent, texts, label, changes):
    """Replace an ordered child list (mask ingredients/steps, goal ingredients) if it differs."""
    rows = child_model.objects.filter(**{parent_field: parent}).order_by("order")
    if list(rows.values_list("text", flat=True)) == list(texts):
        return
    rows.delete()
    for order, text in enumerate(texts):
        child_model.objects.create(**{parent_field: parent}, text=text, order=order)
    changes.append(f"updated {label}")


def sync_content(get_model, content, retired=None):
    """
    Apply `content` (and `retired`) to the content tables. Returns a list of
    human-readable change lines; an empty list means the DB already matched.
    """
    changes = []

    Ingredient = get_model("Ingredient")
    for key, data in content.get("INGREDIENT_DB", {}).items():
        _upsert(Ingredient, {"key": key}, _values(Ingredient, data, _INGREDIENT_FIELDS), f"ingredient {key}", changes)

    ConcernTimeline = get_model("ConcernTimeline")
    for key, data in content.get("CONCERN_TIMELINES", {}).items():
        _upsert(ConcernTimeline, {"concern_key": key}, _values(ConcernTimeline, data, _TIMELINE_FIELDS), f"timeline {key}", changes)

    ConflictPair = get_model("ConflictPair")
    for concern_a, concern_b in content.get("CONFLICT_PAIRS", []):
        _upsert(ConflictPair, {"concern_a": concern_a, "concern_b": concern_b}, {}, f"conflict pair ({concern_a}, {concern_b})", changes)

    AvoidIngredient = get_model("AvoidIngredient")
    for concern, names in content.get("AVOID_MAP", {}).items():
        for name in names:
            _upsert(AvoidIngredient, {"concern_key": concern, "ingredient_name": name}, {}, f"avoid item {concern}: {name}", changes)

    PlainTextKeyword = get_model("PlainTextKeyword")
    for concern, keywords in content.get("PLAIN_TEXT_KEYWORDS", {}).items():
        for keyword in keywords:
            _upsert(PlainTextKeyword, {"concern_key": concern, "keyword": keyword}, {}, f"keyword {concern}: {keyword}", changes)

    NextGoal = get_model("NextGoal")
    for key, text in content.get("NEXT_GOALS", {}).items():
        _upsert(NextGoal, {"concern_key": key}, {"goal_text": text}, f"next goal {key}", changes)

    FaceMask = get_model("FaceMask")
    FaceMaskIngredient = get_model("FaceMaskIngredient")
    FaceMaskStep = get_model("FaceMaskStep")
    for data in content.get("MASK_DB", []):
        name = data["name"]
        mask = _upsert(FaceMask, {"name": name}, _values(FaceMask, data, _MASK_FIELDS), f"mask {name}", changes)
        if "ingredients" in data:
            _sync_children(FaceMaskIngredient, "mask", mask, data["ingredients"], f"mask {name}: ingredients", changes)
        if "how_to_use" in data:
            _sync_children(FaceMaskStep, "mask", mask, data["how_to_use"], f"mask {name}: steps", changes)
    # is_fallback is create-only, so an existing DB with no flagged mask gets the
    # content's fallback here; a mask an admin already flagged always wins (E-11).
    fallback_names = [data["name"] for data in content.get("MASK_DB", []) if data.get("is_fallback")]
    if fallback_names and _model_has_field(FaceMask, "is_fallback") and not FaceMask.objects.filter(is_fallback=True).exists():
        if FaceMask.objects.filter(name=fallback_names[0]).update(is_fallback=True):
            changes.append(f"flagged fallback mask {fallback_names[0]}")

    SkinGoal = get_model("SkinGoal")
    SkinGoalIngredient = get_model("SkinGoalIngredient")
    for key, data in content.get("GOALS_DB", {}).items():
        goal = _upsert(SkinGoal, {"key": key}, _values(SkinGoal, data, _GOAL_FIELDS), f"goal {key}", changes)
        if "phase3_ingredients" in data:
            _sync_children(SkinGoalIngredient, "goal", goal, data["phase3_ingredients"], f"goal {key}: phase 3 ingredients", changes)

    retired = retired or {}
    for concern_a, concern_b in retired.get("conflict_pairs", []):
        _retire(ConflictPair, {"concern_a": concern_a, "concern_b": concern_b}, f"conflict pair ({concern_a}, {concern_b})", changes)
    for concern, keyword in retired.get("keywords", []):
        _retire(PlainTextKeyword, {"concern_key": concern, "keyword": keyword}, f"keyword {concern}: {keyword}", changes)
    for concern, name in retired.get("avoid", []):
        _retire(AvoidIngredient, {"concern_key": concern, "ingredient_name": name}, f"avoid item {concern}: {name}", changes)
    for name in retired.get("masks", []):
        _retire(FaceMask, {"name": name}, f"mask {name}", changes)
    for key in retired.get("ingredients", []):
        _retire(Ingredient, {"key": key}, f"ingredient {key}", changes)
    for key in retired.get("goals", []):
        _retire(SkinGoal, {"key": key}, f"goal {key}", changes)
    for key in retired.get("timelines", []):
        _retire(ConcernTimeline, {"concern_key": key}, f"timeline {key}", changes)
    for key in retired.get("next_goals", []):
        _retire(NextGoal, {"concern_key": key}, f"next goal {key}", changes)

    return changes


def merge_retired(*retired_sets):
    """Combine several retired dicts (e.g. one per content migration)."""
    merged = {}
    for retired in retired_sets:
        for kind, items in retired.items():
            bucket = merged.setdefault(kind, [])
            bucket += [item for item in items if item not in bucket]
    return merged


def content_is_seeded(get_model):
    """True once load_initial_data has run. Data migrations skip an empty DB:
    a fresh install gets the current content from load_initial_data instead."""
    return get_model("Ingredient").objects.exists()


def clear_content_cache():
    """Make every db_access cache entry stale, in every worker (ARC-1)."""
    from django.db import transaction

    from .content_cache import bump_content_version
    # ARC-1: bump the shared content version now and again once the transaction
    # commits, so no worker can re-cache rows from before the change.
    bump_content_version()
    transaction.on_commit(bump_content_version)


# I18N-2: the content fields that have a Bangla column (`<field>_bn`).
BANGLA_FIELDS = (
    ("Ingredient", ("label", "why", "caution")),
    ("ConcernTimeline", ("popup_text",)),
    ("AvoidIngredient", ("ingredient_name",)),
    ("NextGoal", ("goal_text",)),
    ("FaceMask", ("name", "benefit", "frequency", "warning")),
    ("FaceMaskIngredient", ("text",)),
    ("FaceMaskStep", ("text",)),
    ("SkinGoal", ("label", "roadmap_text")),
    ("SkinGoalIngredient", ("text",)),
    ("Product", ("note",)),
)


def fill_bangla(get_model, bangla, overwrite=False, fields_by_model=BANGLA_FIELDS):
    """
    Set each `<field>_bn` from `bangla` ({English text: Bangla text}), matched on
    the row's English text. Without `overwrite` a Bangla text already there (an
    admin edit) is kept. Data migrations pass their own frozen `fields_by_model`,
    so a column added later is never touched before its migration has run.
    Returns one line per changed row.
    """
    changes = []
    for model_name, fields in fields_by_model:
        model = get_model(model_name)
        columns = [name for field in fields for name in (field, f"{field}_bn")]
        updated = set()
        rows = []
        queryset = model.objects.all()
        if model_name == "Ingredient" and any(f.name == "is_routine" for f in model._meta.fields):
            queryset = queryset.filter(is_routine=True)     # IC-1: the checker's rows keep their own Bangla
        for row in queryset.only("pk", *columns).iterator(chunk_size=500):
            changed = []
            for field in fields:
                target = bangla.get((getattr(row, field) or "").strip(), "")
                current = getattr(row, f"{field}_bn")
                if target and current != target and (overwrite or not current):
                    setattr(row, f"{field}_bn", target)
                    changed.append(f"{field}_bn")
            if changed:
                rows.append(row)
                updated.update(changed)
                changes.append(f"Bangla {model_name} #{row.pk}: {', '.join(changed)}")
        if rows:
            # bulk_update sends no save signals; callers clear the content cache.
            model.objects.bulk_update(rows, sorted(updated), batch_size=500)
    return changes
