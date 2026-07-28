from rest_framework import serializers

from apps.carts.models import Cart, CartItem
from apps.inventory.models import Inventory
from apps.products.models.product import Product


class CartProductSummarySerializer(serializers.ModelSerializer):
    """Summary product information for cart display."""
    image_url = serializers.SerializerMethodField()
    attributes = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "price",
            "currency",
            "shop_name",
            "is_active",
            "image_url",
            "attributes",
        ]

    def get_image_url(self, obj):
        # Get primary image or first image
        image = obj.images.filter(is_primary=True).first() or obj.images.first()
        if not image:
            return None

        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(image.image.url)
        return image.image.url

    def get_attributes(self, obj):
        """Return product attributes as {attribute_name: attribute_value}."""
        return obj.get_attributes()


class CartItemReadSerializer(serializers.ModelSerializer):
    """Cart item for display (read-only)."""
    product = CartProductSummarySerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "quantity",
            "created_at",
            "updated_at",
        ]


class CartReadSerializer(serializers.ModelSerializer):
    """Cart contents for display."""
    items = CartItemReadSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ["id", "items", "created_at", "updated_at"]


def get_product_available_stock(product):
    """Get available stock for a product."""
    inventories = Inventory.objects.filter(
        product=product,
        is_deleted=False,
        warehouse__is_active=True,
        warehouse__is_deleted=False,
    )
    return sum(inventory.available_quantity for inventory in inventories)


class CartItemCreateSerializer(serializers.Serializer):
    """Create/add a product to cart."""
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True)
    )
    quantity = serializers.IntegerField(min_value=1)

    def validate(self, attrs):
        cart = self.context["cart"]
        product = attrs["product"]
        requested_quantity = attrs["quantity"]

        if not product.is_active:
            raise serializers.ValidationError(
                {"product": "Inactive products cannot be added to cart."}
            )

        # Check available stock
        available_stock = get_product_available_stock(product)
        
        # Check if product already in cart
        existing_item = CartItem.objects.filter(
            cart=cart,
            product=product,
        ).first()

        target_quantity = requested_quantity
        if existing_item:
            target_quantity += existing_item.quantity

        if available_stock < target_quantity:
            raise serializers.ValidationError(
                {"quantity": "Requested quantity exceeds available stock."}
            )

        return attrs

    def create(self, validated_data):
        cart = self.context["cart"]
        product = validated_data["product"]
        quantity = validated_data["quantity"]

        # Get or create cart item for this exact product
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity}
        )

        if not created:
            # Product already in cart, increase quantity
            cart_item.quantity += quantity
            cart_item.save(update_fields=["quantity", "updated_at"])

        return cart_item


class CartItemUpdateSerializer(serializers.ModelSerializer):
    """Update quantity of cart item."""
    class Meta:
        model = CartItem
        fields = ["id", "quantity"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        quantity = attrs.get("quantity", self.instance.quantity)
        product = self.instance.product

        if not product or not product.is_active:
            raise serializers.ValidationError(
                {"product": "Inactive products cannot be updated in cart."}
            )

        # Check available stock
        available_stock = get_product_available_stock(product)
        if quantity > available_stock:
            raise serializers.ValidationError(
                {"quantity": "Requested quantity exceeds available stock."}
            )

        return attrs
