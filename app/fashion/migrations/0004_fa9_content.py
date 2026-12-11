from django.db import migrations

from fashion.migrations import _content_fa9


def forwards(apps, schema_editor):
    """Frozen copy of the FA-9 loader (review L5): later loader changes must not change this migration."""
    CapsuleItem, Shop = apps.get_model("fashion", "CapsuleItem"), apps.get_model("fashion", "Shop")
    CapsuleItem.objects.all().delete()
    Shop.objects.all().delete()
    CapsuleItem.objects.bulk_create([CapsuleItem(
        key=row["key"], position=index, label=row["label"], label_bn=row["label_bn"], category=row["category"],
        gender=row["gender"], seasons=row["seasons"], personas=row["personas"], qty_needed=row["qty"],
        life_years=row["life_years"], wears_per_year=row["wears_per_year"],
        budget_min=row["budget"][0], budget_max=row["budget"][1], mid_min=row["mid"][0], mid_max=row["mid"][1],
        premium_min=row["premium"][0], premium_max=row["premium"][1], modest_friendly=row["modest"],
        priority=row["priority"], search_terms=row["search"],
    ) for index, row in enumerate(_content_fa9.CAPSULE_ITEMS)])
    Shop.objects.bulk_create([Shop(
        key=row["key"], position=index, name=row["name"], search_url_template=row["template"], verified=row["verified"],
        tiers=row["tiers"], categories=row["categories"], genders=row["genders"],
    ) for index, row in enumerate(_content_fa9.SHOPS)])
    from fashion.content import _bump
    _bump()


class Migration(migrations.Migration):

    dependencies = [("fashion", "0003_fa9_planner")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
