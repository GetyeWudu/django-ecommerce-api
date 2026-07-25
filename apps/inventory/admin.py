from django.contrib import admin
from django.db.models import Count, Sum

from .models import Inventory, Warehouse


class InventoryInline(admin.TabularInline):
    model = Inventory
    extra = 0
    fields = (
        "product_variant",
        "quantity",
        "reserved_quantity",
        "available_quantity",
        "created_at",
        "updated_at",
    )
    readonly_fields = (
        "available_quantity",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = ("product_variant",)
    show_change_link = True


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "code",
        "city",
        "country",
        "is_active",
        "inventory_count",
        "total_stock",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "code",
        "city",
        "country",
    )
    list_filter = (
        "is_active",
        "city",
        "country",
        "created_at",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "inventory_count",
        "total_stock",
    )
    date_hierarchy = "created_at"
    inlines = (InventoryInline,)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            _inventory_count=Count("inventories", distinct=True),
            _total_stock=Sum("inventories__quantity"),
        )

    @admin.display(description="Inventory Items")
    def inventory_count(self, obj):
        return obj._inventory_count or 0

    @admin.display(description="Total Stock")
    def total_stock(self, obj):
        return obj._total_stock or 0


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "warehouse",
        "product_variant",
        "variant_sku",
        "quantity",
        "reserved_quantity",
        "available_quantity",
        "created_at",
        "updated_at",
    )
    list_select_related = (
        "warehouse",
        "product_variant",
        "product_variant__product",
    )
    search_fields = (
        "warehouse__name",
        "warehouse__code",
        "product_variant__sku",
        "product_variant__product__name",
    )
    list_filter = (
        "warehouse",
        "warehouse__city",
        "warehouse__country",
        "product_variant__is_active",
        "created_at",
    )
    autocomplete_fields = (
        "warehouse",
        "product_variant",
    )
    readonly_fields = (
        "available_quantity",
        "created_at",
        "updated_at",
        "variant_sku",
        "product_name",
    )

    @admin.display(description="Variant SKU")
    def variant_sku(self, obj):
        return obj.product_variant.sku

    @admin.display(description="Product")
    def product_name(self, obj):
        return obj.product_variant.product.name