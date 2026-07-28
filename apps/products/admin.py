from django.contrib import admin

from .models import (
    Attribute,
    AttributeValue,
    Category,
    Product,
    ProductAttribute,
    ProductAttributeValue,
    ProductImage,
    Tag,
)


class ProductImageInline(admin.TabularInline):
    """Inline for product images."""
    model = ProductImage
    extra = 1
    fields = ("image", "alt_text", "is_primary", "display_order")


class ProductAttributeValueInline(admin.TabularInline):
    """Inline for product attributes."""
    model = ProductAttributeValue
    extra = 1
    autocomplete_fields = ("attribute_value",)
    verbose_name = "Product Attribute"
    verbose_name_plural = "Product Attributes"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "parent", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for independent Product records."""
    list_display = (
        "id",
        "name",
        "sku",
        "price",
        "currency",
        "shop_name",
        "is_active",
        "is_deleted",
        "created_at",
    )
    search_fields = ("name", "slug", "sku", "shop_name")
    list_filter = ("is_active", "is_deleted", "categories", "tags", "currency")
    filter_horizontal = ("categories", "tags")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    inlines = [
        ProductImageInline,
        ProductAttributeValueInline,
    ]
    fieldsets = (
        ("Basic Information", {
            "fields": ("name", "slug", "sku", "description")
        }),
        ("Pricing & Currency", {
            "fields": ("price", "currency")
        }),
        ("Organization", {
            "fields": ("shop_name", "categories", "tags")
        }),
        ("Status", {
            "fields": ("is_active", "is_deleted")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ("attribute", "value", "is_active")
    list_filter = ("attribute", "is_active")
    search_fields = ("value", "attribute__name")
    autocomplete_fields = ("attribute",)


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = ("product", "attribute")
    search_fields = ("product__name", "attribute__name")


@admin.register(ProductAttributeValue)
class ProductAttributeValueAdmin(admin.ModelAdmin):
    list_display = ("product", "get_attribute", "attribute_value")
    list_filter = ("attribute_value__attribute",)
    search_fields = ("product__name", "attribute_value__value")
    autocomplete_fields = ("product", "attribute_value")

    @admin.display(description="Attribute")
    def get_attribute(self, obj):
        return obj.attribute_value.attribute.name


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "is_primary", "display_order", "created_at")
    list_filter = ("is_primary",)
    search_fields = ("product__name",)
    autocomplete_fields = ("product",)
