from django.db import migrations

from fashion.migrations import _content_fa11


def forwards(apps, schema_editor):
    """Frozen copy of the FA-11 loader: later loader changes must not change this migration."""
    ShoeType, ShoePairing, ShoeRule, ShoeFirstBuy, Shop = (
        apps.get_model("fashion", name) for name in ("ShoeType", "ShoePairing", "ShoeRule", "ShoeFirstBuy", "Shop"))
    for model in (ShoeType, ShoePairing, ShoeRule, ShoeFirstBuy):
        model.objects.all().delete()
    ShoeType.objects.bulk_create([ShoeType(
        position=index, key=row["key"], label=row["label"], label_bn=row["label_bn"], gender=row["gender"], formality=row["formality"],
        monsoon_ok=row["monsoon_ok"], life_years=row["life_years"], budget_min=row["budget"][0], budget_max=row["budget"][1],
        mid_min=row["mid"][0], mid_max=row["mid"][1], premium_min=row["premium"][0], premium_max=row["premium"][1],
        search_terms=row["search"], note=row["note"], note_bn=row["note_bn"],
    ) for index, row in enumerate(_content_fa11.SHOE_TYPES)])
    ShoePairing.objects.bulk_create([ShoePairing(position=index, **row) for index, row in enumerate(_content_fa11.SHOE_PAIRINGS)])
    ShoeRule.objects.bulk_create([ShoeRule(position=index, **row) for index, row in enumerate(_content_fa11.SHOE_RULES)])
    ShoeFirstBuy.objects.bulk_create([ShoeFirstBuy(position=index, **row) for index, row in enumerate(_content_fa11.SHOE_FIRST_BUYS)])
    # RS-4e open question 1: the Apex search template returned no results, so it stops getting links until checked.
    Shop.objects.filter(key="apex").update(verified=False, last_checked=None)
    from fashion.content import _bump
    _bump()


class Migration(migrations.Migration):

    dependencies = [("fashion", "0010_fa11_shoes")]

    # Reverse is a no-op on purpose: reversing 0010 drops the shoe tables; the Apex flag is a data correction we keep (review M3).
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
