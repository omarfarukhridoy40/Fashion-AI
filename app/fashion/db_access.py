"""
FA-2: the only way Fashion code reads content. Cached under the shared content
version (ARC-1), so a content save in any worker makes every cache stale.
"""

from skin.content_cache import content_get, content_set, versioned_key

from . import prices, suit
from .models import CapsuleItem, ItemPrice, Palette, ShapeAdvice, ShoeFirstBuy, ShoePairing, ShoeRule, ShoeType, Shop, SuitColour, SuitFabric, SuitOption, SuitRule, TailorMeasurement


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


def get_item_prices():
    """FA-13: the active checked price rows, {prices.key(item, gender, tier): row}."""
    key = versioned_key("fashion_item_prices")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = {prices.key(row.item, row.gender, row.tier): {
        "item": row.item, "gender": row.gender, "tier": row.tier, "low": row.price_low, "high": row.price_high,
        "date_observed": row.date_observed, "confidence": row.confidence, "vat_exclusive": row.vat_exclusive,
        "source_urls": row.source_urls,
    } for row in ItemPrice.objects.filter(active=True)}
    content_set(key, result)
    return result


def get_suit_content():
    """FA-10: {options: {group: [row]}, colours: [row], fabrics: [row], rules: {kind: {key: row}}, measurements: [row]}."""
    key = versioned_key("fashion_suit_content")
    cached = content_get(key)
    if cached is not None:
        return cached
    options = {}
    for row in SuitOption.objects.all():
        options.setdefault(row.group, []).append({"key": row.key, "label": row.label, "label_bn": row.label_bn, "description": row.description,
                                                  "description_bn": row.description_bn, "best_for": row.best_for, "best_for_bn": row.best_for_bn})
    rules = {kind: {} for kind in suit.RULE_KINDS}
    for row in SuitRule.objects.all():
        rules[row.kind][row.key] = {"label": row.label, "label_bn": row.label_bn, "suggest": row.suggest, "avoid": row.avoid,
                                    "colours": row.colours, "note": row.note, "note_bn": row.note_bn}
    result = {
        "options": options,
        "colours": [{"key": row.key, "label": row.label, "label_bn": row.label_bn, "hex": row.hex, "shoes": row.shoes,
                     "shoe_styles": row.shoe_styles} for row in SuitColour.objects.all()],
        "fabrics": [{"key": row.key, "tier": row.tier, "label": row.label, "label_bn": row.label_bn, "weight": row.weight,
                     "price": [row.price_min, row.price_max], "pros": row.pros, "pros_bn": row.pros_bn, "cons": row.cons,
                     "cons_bn": row.cons_bn} for row in SuitFabric.objects.all()],
        "rules": rules,
        "measurements": [{"key": row.key, "garment": row.garment, "label": row.label, "label_bn": row.label_bn, "how_to": row.how_to,
                          "how_to_bn": row.how_to_bn} for row in TailorMeasurement.objects.all()],
    }
    content_set(key, result)
    return result


def get_shoe_content():
    """FA-11: {types: [row with budget/mid/premium as [min, max]], pairings: [row], rules: [row], first_buys: [row]}."""
    key = versioned_key("fashion_shoe_content")
    cached = content_get(key)
    if cached is not None:
        return cached
    result = {
        "types": [{
            "key": row.key, "label": row.label, "label_bn": row.label_bn, "gender": row.gender, "formality": row.formality,
            "monsoon_ok": row.monsoon_ok, "life_years": row.life_years, "budget": [row.budget_min, row.budget_max],
            "mid": [row.mid_min, row.mid_max], "premium": [row.premium_min, row.premium_max], "search": row.search_terms,
            "note": row.note, "note_bn": row.note_bn,
        } for row in ShoeType.objects.all()],
        "pairings": [{
            "key": row.key, "label": row.label, "label_bn": row.label_bn, "gender": row.gender, "kind": row.kind, "shoes": row.shoes,
            "colours": row.colours, "avoid_shoes": row.avoid_shoes, "avoid_colours": row.avoid_colours,
            "note": row.note, "note_bn": row.note_bn,
        } for row in ShoePairing.objects.all()],
        "rules": [{"key": row.key, "applies": row.applies, "text": row.text, "text_bn": row.text_bn} for row in ShoeRule.objects.all()],
        "first_buys": [{"tier": row.tier, "gender": row.gender, "shoes": row.shoes, "why": row.why, "why_bn": row.why_bn}
                       for row in ShoeFirstBuy.objects.all()],
    }
    content_set(key, result)
    return result
