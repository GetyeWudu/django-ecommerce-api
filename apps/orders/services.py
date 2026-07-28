from decimal import Decimal
import uuid

from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.carts.models import Cart
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem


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
        """
        Checkout flow:
        1. Get cart and validate items exist
        2. Validate all products are active
        3. Calculate totals (using product.price from database, never from frontend)
        4. Reserve inventory for all products atomically
        5. Create order with OrderItems
        6. Snapshot selected_options from product.get_attributes()
        7. Clear cart
        8. Return order
        
        If ANY product is out of stock, entire checkout fails and no order is created.
        """
        cart = (
            Cart.objects
            .prefetch_related("items__product")
            .filter(user=user)
            .first()
        )

        if not cart:
            raise ValidationError({"cart": "Cart does not exist."})

        cart_items = list(cart.items.all())

        if not cart_items:
            raise ValidationError({"cart": "Cannot checkout an empty cart."})

        # Validate all products are active
        for cart_item in cart_items:
            product = cart_item.product

            if not product.is_active:
                raise ValidationError(
                    {"product": f"{product.name} is inactive."}
                )

        # Calculate totals (always use product.price from database)
        subtotal = Decimal("0.00")
        for cart_item in cart_items:
            subtotal += cart_item.product.price * cart_item.quantity

        total = subtotal + shipping_cost

        # Create order record
        order = Order.objects.create(
            user=user,
            order_number=CheckoutService.generate_order_number(),
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total=total,
            shipping_full_name=shipping_full_name,
            shipping_phone=shipping_phone,
            shipping_address=shipping_address,
            shipping_city=shipping_city,
            shipping_country=shipping_country,
        )

        # Reserve inventory and create OrderItems
        for cart_item in cart_items:
            product = cart_item.product

            # Reserve stock - if any product is out of stock, this will raise ValidationError
            # and the entire transaction will rollback
            Inventory.reserve_for_product(
                product=product,
                quantity=cart_item.quantity,
            )

            # Capture product attributes at order time
            selected_options = product.get_attributes()

            # Create immutable historical OrderItem record
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                sku=product.sku,
                unit_price=product.price,
                quantity=cart_item.quantity,
                subtotal=product.price * cart_item.quantity,
                selected_options=selected_options,
            )

        # Clear cart
        cart.items.all().delete()

        return order

    @staticmethod
    def generate_order_number():
        return f"ORD-{uuid.uuid4().hex[:12].upper()}"
