from decimal import Decimal

from django.db import models
from django.utils.text import slugify

from apps.products.utils import generate_unique_slug
from .base import SoftDeleteManager, SoftDeleteModel
from .category import Category
from .tag import Tag


class Product(SoftDeleteModel):
    """
    Product now represents the exact, sellable item.
    
    Every unique product + attribute combination is a separate Product record.
    Example:
    - Product 1: Classic T-Shirt, Color=Black, Size=XL, SKU=CTS-BLK-XL, Price=$30
    - Product 2: Classic T-Shirt, Color=Blue, Size=M, SKU=CTS-BLU-M, Price=$25
    
    These are TWO independent Product records with their own:
    - name (usually same, but can differ)
    - slug (must be unique - includes attributes)
    - sku (must be unique)
    - price (can differ)
    - inventory (independent)
    - images (can differ)
    - attributes (their own ProductAttributeValue records)
    """
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    sku = models.CharField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    currency = models.CharField(max_length=3, default="ETB")
    shop_name = models.CharField(max_length=255, blank=True)
    categories = models.ManyToManyField(
        Category,
        related_name="products",
        blank=True,
    )
    tags = models.ManyToManyField(
        Tag,
        related_name="products",
        blank=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        verbose_name_plural = "Products"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_attributes(self):
        """
        Returns the attributes of this product as a dictionary.
        
        Example:
        {
            "Color": "Black",
            "Size": "XL"
        }
        """
        from apps.products.models.attribute import ProductAttributeValue
        
        attributes = {}
        for pav in self.product_attribute_values.select_related(
            "attribute_value__attribute"
        ):
            attr_name = pav.attribute_value.attribute.name
            attr_value = pav.attribute_value.value
            attributes[attr_name] = attr_value
        
        return attributes
