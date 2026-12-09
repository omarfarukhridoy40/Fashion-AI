"""
FA-2: the only way Fashion code reads content. Cached under the shared content
version (ARC-1), so a content save in any worker makes every cache stale.
"""

from skin.content_cache import content_get, content_set, versioned_key

from .models import Palette, ShapeAdvice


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
