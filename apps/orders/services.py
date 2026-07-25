from decimal import Decimal
import uuid

from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.carts.models import Cart
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework.exceptions import ValidationError

class CheckoutService:

    @staticmethod
    @transaction.atomic
    def checkout(
        *,
        user,
        shipping_full_name,
        shipping_phone,
        shipping_address,
        shipping_city,
        shipping_country,
        shipping_cost=Decimal("0.00"),
    ):

        cart = (
            Cart.objects
            .prefetch_related(
                "items__product_variant__product"
            )
            .filter(
                user=user
            )
            .first()
        )

        if not cart:
            raise ValidationError(
                {
                    "cart": (
                        "Cart does not exist."
                    )
                }
            )

        cart_items = list(
            cart.items.all()
        )

        if not cart_items:
            raise ValidationError(
                {
                    "cart": (
                        "Cannot checkout "
                        "an empty cart."
                    )
                }
            )

        # Validate products and variants
        for cart_item in cart_items:

            variant = (
                cart_item.product_variant
            )

            product = variant.product

            if not variant.is_active:
                raise ValidationError(
                    {
                        "product_variant": (
                            f"{variant.sku} "
                            "is inactive."
                        )
                    }
                )

            if not product.is_active:
                raise ValidationError(
                    {
                        "product": (
                            f"{product.name} "
                            "is inactive."
                        )
                    }
                )

        # Calculate subtotal
        subtotal = Decimal("0.00")

        for cart_item in cart_items:

            variant = (
                cart_item.product_variant
            )

            subtotal += (
                variant.price
                * cart_item.quantity
            )

        total = (
            subtotal
            + shipping_cost
        )

        # Create order
        order = Order.objects.create(
            user=user,
            order_number=(
                CheckoutService
                .generate_order_number()
            ),
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total=total,
            shipping_full_name=(
                shipping_full_name
            ),
            shipping_phone=(
                shipping_phone
            ),
            shipping_address=(
                shipping_address
            ),
            shipping_city=(
                shipping_city
            ),
            shipping_country=(
                shipping_country
            ),
        )

        # Reserve stock + create order items
        for cart_item in cart_items:

            variant = (
                cart_item.product_variant
            )

            Inventory.reserve_for_variant(
                product_variant=variant,
                quantity=(
                    cart_item.quantity
                ),
            )

            OrderItem.objects.create(
                order=order,
                product_variant=variant,
                product_name=(
                    variant.product.name
                ),
                sku=variant.sku,
                unit_price=variant.price,
                quantity=(
                    cart_item.quantity
                ),
                subtotal=(
                    variant.price
                    * cart_item.quantity
                ),
            )

        # Clear cart
        cart.items.all().delete()

        return order

    @staticmethod
    def generate_order_number():

        return (
            f"ORD-"
            f"{uuid.uuid4().hex[:12].upper()}"
        )