from django.apps import apps as django_apps


def get_available_stock(product=None):
    """
    Get available stock quantity for a product.
    """
    try:
        inventory_model = django_apps.get_model("inventory", "Inventory")
    except LookupError:
        return 0

    if product is None:
        return 0

    queryset = inventory_model.objects.filter(
        product=product,
        is_deleted=False,
        warehouse__is_active=True,
        warehouse__is_deleted=False,
    )

    if not queryset.exists():
        return 0

    from django.db.models import F, IntegerField, Sum
    aggregated = queryset.aggregate(
        total=Sum(
            F("quantity") - F("reserved_quantity"),
            output_field=IntegerField(),
        )
    )
    return aggregated["total"] or 0
