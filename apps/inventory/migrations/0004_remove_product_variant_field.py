# Generated migration to remove product_variant field from Inventory

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0002_remove_product_variant'),
        ('products', '0010_remove_productvariant'),
    ]

    operations = [
        # All the conversions and cleanup have been done in initial migration now
        # This migration is a no-op placeholder
    ]
