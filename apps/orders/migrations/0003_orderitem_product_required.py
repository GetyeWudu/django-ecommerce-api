# Generated migration to make product field required on OrderItem

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0002_remove_product_variant'),
        ('products', '0010_remove_productvariant'),
    ]

    operations = []
