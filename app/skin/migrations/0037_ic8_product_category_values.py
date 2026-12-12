"""
IC-8: Product.category, step 2 of 3: copy each product's category text to the new link. A text that is not a category
key (none are known) goes to "other"; a blank one stays blank. Backwards copies the key back to the text.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache


def forwards(apps, schema_editor):
    Product = apps.get_model("skin", "Product")
    keys = set(apps.get_model("skin", "ProductCategory").objects.values_list("key", flat=True))
    values = Product.objects.exclude(category="").order_by().values_list("category", flat=True).distinct()
    for value in list(values):
        Product.objects.filter(category=value).update(category_ref_id=value if value in keys else "other")
    clear_content_cache()


def backwards(apps, schema_editor):
    Product = apps.get_model("skin", "Product")
    keys = Product.objects.exclude(category_ref=None).order_by().values_list("category_ref_id", flat=True).distinct()
    for key in list(keys):
        # Known rollback limit (django-reviewer D6, documented 12 Dec 2026; logic unchanged): the old CharField held 20
        # characters, so a category key longer than 20 (an admin-added one) is cut on the way back and won't round-trip.
        Product.objects.filter(category_ref_id=key).update(category=key[:20])
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0036_ic8_product_category_fk"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
