# Generated migration to remove ProductVariant and VariantAttributeValue models

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0006_remove_product_variant'),
    ]

    operations = [
        # Remove ProductVariant and VariantAttributeValue
        migrations.DeleteModel(
            name='VariantAttributeValue',
        ),
        migrations.DeleteModel(
            name='ProductVariant',
        ),
    ]
