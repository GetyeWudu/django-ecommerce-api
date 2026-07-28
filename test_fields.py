import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.products.models import Category

fields = [f.name for f in Category._meta.get_fields()]
print("Category fields:", fields)
print("Has image field:", 'image' in fields)
