"""IC-8: Product.category becomes a link to ProductCategory. Step 1 of 3: the new column (0037 copies, 0038 swaps)."""

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0035_ic8_product_categories"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="category_ref",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="products",
                                    to="skin.productcategory", to_field="key"),
        ),
    ]
