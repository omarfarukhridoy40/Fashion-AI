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
