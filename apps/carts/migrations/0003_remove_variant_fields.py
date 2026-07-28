# Generated migration to remove variant-related fields from CartItem

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('carts', '0001_initial'),
        ('products', '0010_remove_productvariant'),
    ]

    operations = []
