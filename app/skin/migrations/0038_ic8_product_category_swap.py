"""IC-8: Product.category, step 3 of 3: drop the old text column; the link takes the name `category`."""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0037_ic8_product_category_values"),
    ]

    operations = [
        migrations.RemoveField(model_name="product", name="category"),
        migrations.RenameField(model_name="product", old_name="category_ref", new_name="category"),
    ]
