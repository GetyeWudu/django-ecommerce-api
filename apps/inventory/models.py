from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import F, Q

from apps.products.models.base import SoftDeleteManager, SoftDeleteModel
from apps.products.models.product import Product


class Warehouse(SoftDeleteModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    def __str__(self):
        return f"{self.name} ({self.code})"


class Inventory(SoftDeleteModel):
    """
    Inventory now belongs directly to Product.
    Each Product manages its own independent stock.
    """
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="inventories",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="inventories",
    )
    quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        verbose_name_plural = "Inventories"
        constraints = [
            models.UniqueConstraint(
                fields=["warehouse", "product"],
                condition=Q(is_deleted=False),
                name="unique_active_inventory_warehouse_product",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=0),
                name="inventory_quantity_gte_0",
            ),
            models.CheckConstraint(
                condition=Q(reserved_quantity__gte=0),
                name="inventory_reserved_quantity_gte_0",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=F("reserved_quantity")),
                name="inventory_reserved_lte_quantity",
            ),
        ]

    def __str__(self):
        return f"{self.product.sku} @ {self.warehouse.code}"

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity

    def clean(self):
        if self.quantity < 0:
            raise ValidationError({"quantity": "Quantity must be greater than or equal to 0."})
        if self.reserved_quantity < 0:
            raise ValidationError(
                {"reserved_quantity": "Reserved quantity must be greater than or equal to 0."}
            )
        if self.reserved_quantity > self.quantity:
            raise ValidationError(
                {"reserved_quantity": "Reserved quantity cannot be greater than quantity."}
            )

    def reserve(self, quantity):
        """Reserve stock for a product. Atomic and thread-safe."""
        if quantity <= 0:
            raise ValidationError({"quantity": "Reserve quantity must be greater than 0."})
        if quantity > self.available_quantity:
            raise ValidationError({"quantity": "Insufficient available stock."})

        self.reserved_quantity += quantity
        self.full_clean()
        self.save(update_fields=["reserved_quantity", "updated_at"])

    def release(self, quantity):
        """Release reserved stock. Atomic and thread-safe."""
        if quantity <= 0:
            raise ValidationError({"quantity": "Release quantity must be greater than 0."})
        if quantity > self.reserved_quantity:
            raise ValidationError(
                {"quantity": "Release quantity cannot be greater than reserved quantity."}
            )

        self.reserved_quantity -= quantity
        self.full_clean()
        self.save(update_fields=["reserved_quantity", "updated_at"])

    def adjust(self, delta):
        """Adjust inventory by delta (positive or negative). Atomic and thread-safe."""
        new_quantity = self.quantity + delta
        if new_quantity < 0:
            raise ValidationError({"quantity": "Adjustment would result in negative stock."})
        if self.reserved_quantity > new_quantity:
            raise ValidationError(
                {"quantity": "Quantity cannot be lower than reserved quantity."}
            )

        self.quantity = new_quantity
        self.full_clean()
        self.save(update_fields=["quantity", "updated_at"])

    @classmethod
    @transaction.atomic
    def reserve_for_product(cls, *, product, quantity):
        """
        Reserve stock for a product across all warehouses.
        Uses select_for_update to prevent race conditions.
        """
        if quantity <= 0:
            raise ValidationError({"quantity": "Reserve quantity must be greater than 0."})

        inventories = (
            cls.objects.select_for_update()
            .filter(
                product=product,
                is_deleted=False,
                warehouse__is_active=True,
                warehouse__is_deleted=False,
            )
            .order_by("id")
        )
        
        total_available = sum(inventory.available_quantity for inventory in inventories)
        if total_available < quantity:
            raise ValidationError({"quantity": "Insufficient available stock."})

        remaining = quantity
        reserved_inventories = []
        for inventory in inventories:
            if remaining <= 0:
                break
            available = inventory.available_quantity
            if available <= 0:
                continue
            reserve_quantity = min(available, remaining)
            inventory.reserve(reserve_quantity)
            reserved_inventories.append(inventory)
            remaining -= reserve_quantity

        return reserved_inventories

    @classmethod
    @transaction.atomic
    def release_for_product(cls, *, product, quantity):
        """
        Release reserved stock for a product across warehouses.
        Uses select_for_update to prevent race conditions.
        """
        if quantity <= 0:
            raise ValidationError({"quantity": "Release quantity must be greater than 0."})

        inventories = (
            cls.objects.select_for_update()
            .filter(
                product=product,
                is_deleted=False,
                reserved_quantity__gt=0,
                warehouse__is_active=True,
                warehouse__is_deleted=False,
            )
            .order_by("id")
        )
        
        total_reserved = sum(inventory.reserved_quantity for inventory in inventories)
        if total_reserved < quantity:
            raise ValidationError({"quantity": "Cannot release more than reserved."})

        remaining = quantity
        released_inventories = []
        for inventory in inventories:
            if remaining <= 0:
                break
            if inventory.reserved_quantity <= 0:
                continue
            release_quantity = min(inventory.reserved_quantity, remaining)
            inventory.release(release_quantity)
            released_inventories.append(inventory)
            remaining -= release_quantity

        return released_inventories
