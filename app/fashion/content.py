"""
FA-2: load the Fashion content tables from a frozen content module. Used by the
data migrations (historical models) and by load_fashion_data (live models).
"""

ROLES = ("best", "neutral", "care")


def load_content(get_model, content):
    """Replace every content row with `content` (PALETTES, SHAPE_ADVICE). No user data points at these rows."""
    Palette, PaletteColour, ShapeAdvice = (get_model(name) for name in ("Palette", "PaletteColour", "ShapeAdvice"))
    PaletteColour.objects.all().delete()
    Palette.objects.all().delete()
    ShapeAdvice.objects.all().delete()
    for row in content.PALETTES:
        palette = Palette.objects.create(depth=row["depth"], undertone=row["undertone"],
                                         contrast_tip=row["tip"], contrast_tip_bn=row["tip_bn"])
        PaletteColour.objects.bulk_create([
            PaletteColour(palette=palette, role=role, position=index, name=colour["name"], name_bn=colour["name_bn"], hex=colour["hex"])
            for role in ROLES for index, colour in enumerate(row[role])
        ])
    ShapeAdvice.objects.bulk_create([
        ShapeAdvice(shape=row["shape"], garment=row["garment"], position=index, advice=row["advice"], advice_bn=row["advice_bn"])
        for index, row in enumerate(content.SHAPE_ADVICE)
    ])
    _bump()


def _bump():
    """Bump the content version now and again after the commit (ARC-1), so no worker caches pre-commit rows."""
    from django.db import transaction

    from skin.content_cache import bump_content_version
    try:
        bump_content_version()
        transaction.on_commit(bump_content_version)
    except Exception:  # a cache outage must not abort a data migration
        import logging
        logging.getLogger(__name__).warning("fashion: content version bump failed", exc_info=True)


def load_capsule_content(get_model, content):
    """
    FA-9: replace the capsule items (user data keeps item keys only, never row ids) and add the seed shops that are missing.
    Django review D1 (Sprint 10): the shops are no longer wiped. A seed shop is created only when no shop has its key or
    its normalised name, so an admin's edits (name, search link, flags) and shops added in the admin survive a reload;
    a deleted seed shop comes back. Later steps (the RS-4e and S8-10 shop corrections, the FA-13 merge) still apply.
    """
    from .price_data import normalise_name

    CapsuleItem, Shop = get_model("CapsuleItem"), get_model("Shop")
    CapsuleItem.objects.all().delete()
    CapsuleItem.objects.bulk_create([CapsuleItem(
        key=row["key"], position=index, label=row["label"], label_bn=row["label_bn"], category=row["category"],
        gender=row["gender"], seasons=row["seasons"], personas=row["personas"], qty_needed=row["qty"],
        life_years=row["life_years"], wears_per_year=row["wears_per_year"],
        budget_min=row["budget"][0], budget_max=row["budget"][1], mid_min=row["mid"][0], mid_max=row["mid"][1],
        premium_min=row["premium"][0], premium_max=row["premium"][1], modest_friendly=row["modest"],
        priority=row["priority"], search_terms=row["search"],
    ) for index, row in enumerate(content.CAPSULE_ITEMS)])
    keys = set(Shop.objects.values_list("key", flat=True))
    names = {normalise_name(name) for name in Shop.objects.values_list("name", flat=True)}
    Shop.objects.bulk_create([Shop(
        key=row["key"], position=index, name=row["name"], search_url_template=row["template"], verified=row["verified"],
        tiers=row["tiers"], categories=row["categories"], genders=row["genders"],
        last_checked=content.SHOPS_CHECKED_ON if row["verified"] else None,
    ) for index, row in enumerate(content.SHOPS) if row["key"] not in keys and normalise_name(row["name"]) not in names])
    _bump()


SUIT_MODELS = ("SuitOption", "SuitColour", "SuitFabric", "SuitRule", "TailorMeasurement")


def load_suit_content(get_model, content):
    """FA-10: replace the Suit Studio content (saved designs keep option keys only, never row ids)."""
    SuitOption, SuitColour, SuitFabric, SuitRule, TailorMeasurement = (get_model(name) for name in SUIT_MODELS)
    for model in (SuitOption, SuitColour, SuitFabric, SuitRule, TailorMeasurement):
        model.objects.all().delete()
    SuitOption.objects.bulk_create([SuitOption(position=index, **row) for index, row in enumerate(content.SUIT_OPTIONS)])
    SuitColour.objects.bulk_create([SuitColour(position=index, **row) for index, row in enumerate(content.SUIT_COLOURS)])
    SuitFabric.objects.bulk_create([SuitFabric(position=index, **row) for index, row in enumerate(content.SUIT_FABRICS)])
    SuitRule.objects.bulk_create([SuitRule(position=index, **row) for index, row in enumerate(content.SUIT_RULES)])
    TailorMeasurement.objects.bulk_create([TailorMeasurement(position=index, **row) for index, row in enumerate(content.TAILOR_MEASUREMENTS)])
    _bump()


SHOE_MODELS = ("ShoeType", "ShoePairing", "ShoeRule", "ShoeFirstBuy")


def _shoe_type(row):
    return dict(key=row["key"], label=row["label"], label_bn=row["label_bn"], gender=row["gender"], formality=row["formality"],
                monsoon_ok=row["monsoon_ok"], life_years=row["life_years"], budget_min=row["budget"][0], budget_max=row["budget"][1],
                mid_min=row["mid"][0], mid_max=row["mid"][1], premium_min=row["premium"][0], premium_max=row["premium"][1],
                search_terms=row["search"], note=row["note"], note_bn=row["note_bn"])


def load_shoe_content(get_model, content):
    """FA-11: replace the shoes guide content, and apply the RS-4e shop corrections."""
    ShoeType, ShoePairing, ShoeRule, ShoeFirstBuy = (get_model(name) for name in SHOE_MODELS)
    for model in (ShoeType, ShoePairing, ShoeRule, ShoeFirstBuy):
        model.objects.all().delete()
    ShoeType.objects.bulk_create([ShoeType(position=index, **_shoe_type(row)) for index, row in enumerate(content.SHOE_TYPES)])
    ShoePairing.objects.bulk_create([ShoePairing(position=index, **row) for index, row in enumerate(content.SHOE_PAIRINGS)])
    ShoeRule.objects.bulk_create([ShoeRule(position=index, **row) for index, row in enumerate(content.SHOE_RULES)])
    ShoeFirstBuy.objects.bulk_create([ShoeFirstBuy(position=index, **row) for index, row in enumerate(content.SHOE_FIRST_BUYS)])
    Shop = get_model("Shop")
    for key, changes in content.SHOP_UPDATES.items():
        if changes.get("verified") is False:
            changes = dict(changes, last_checked=None)
        Shop.objects.filter(key=key).update(**changes)
    _bump()
