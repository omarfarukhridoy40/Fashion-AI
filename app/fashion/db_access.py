"""
FA-2: the only way Fashion code reads content. Cached under the shared content
version (ARC-1), so a content save in any worker makes every cache stale.
"""

from skin.content_cache import content_get, content_set, versioned_key

from .models import CapsuleItem, Palette, ShapeAdvice, Shop


def get_palettes():
    """{"depth:undertone": {"tip", "tip_bn", "best": [{name, name_bn, hex}], "neutral": [...], "care": [...]}}"""
    key = versioned_key("fashion_palettes")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = {}
    for palette in Palette.objects.prefetch_related("colours"):
        entry = {"tip": palette.contrast_tip, "tip_bn": palette.contrast_tip_bn, "best": [], "neutral": [], "care": []}
        for colour in palette.colours.all():
            entry[colour.role].append({"name": colour.name, "name_bn": colour.name_bn, "hex": colour.hex})
        result[f"{palette.depth}:{palette.undertone}"] = entry
    content_set(key, result)
    return result


def get_shape_advice():
    """{shape: [{"garment", "advice", "advice_bn"}]}, in table order."""
    key = versioned_key("fashion_shape_advice")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = {}
    for row in ShapeAdvice.objects.all():
        result.setdefault(row.shape, []).append({"garment": row.garment, "advice": row.advice, "advice_bn": row.advice_bn})
    content_set(key, result)
    return result


def get_capsule_items():
    """FA-9: [{key, label, label_bn, category, gender, seasons, personas, qty, life_years, wears_per_year,
    budget: [min, max], mid: [...], premium: [...], modest, priority, search}] in table order."""
    key = versioned_key("fashion_capsule_items")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = [{
        "key": row.key, "label": row.label, "label_bn": row.label_bn, "category": row.category, "gender": row.gender,
        "seasons": row.seasons, "personas": row.personas, "qty": row.qty_needed, "life_years": row.life_years,
        "wears_per_year": row.wears_per_year, "budget": [row.budget_min, row.budget_max], "mid": [row.mid_min, row.mid_max],
        "premium": [row.premium_min, row.premium_max], "modest": row.modest_friendly, "priority": row.priority,
        "search": row.search_terms,
    } for row in CapsuleItem.objects.all()]
    content_set(key, result)
    return result


def get_shops():
    """FA-9: the shops' search-URL templates, in table order."""
    key = versioned_key("fashion_shops")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = [{"key": row.key, "name": row.name, "template": row.search_url_template, "verified": row.verified,
               "tiers": row.tiers, "categories": row.categories, "genders": row.genders} for row in Shop.objects.all()]
    content_set(key, result)
    return result
