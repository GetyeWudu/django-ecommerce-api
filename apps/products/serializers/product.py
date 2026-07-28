from rest_framework import serializers

from apps.inventory.models import Inventory
from apps.products.models.attribute import AttributeValue, ProductAttributeValue
from apps.products.models.product import Category, Product, Tag
from .category import CategoryReadSerializer, CategorySerializer
from .productImage import ProductImageSerializer
from .tag import TagReadSerializer, TagSerializer


def get_product_available_stock(product):
    """Get available stock for a product from its inventories."""
    inventories = Inventory.objects.filter(
        product=product,
        is_deleted=False,
        warehouse__is_active=True,
        warehouse__is_deleted=False,
    )
    return sum(inventory.available_quantity for inventory in inventories)


class ProductReadSerializer(serializers.ModelSerializer):
    """Basic product information for list/read endpoints."""
    categories = CategoryReadSerializer(many=True, read_only=True)
    tags = TagReadSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "description",
            "price",
            "currency",
            "shop_name",
            "categories",
            "tags",
            "is_active",
            "created_at",
            "updated_at",
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Detailed product information including attributes and inventory.
    Each product is an exact, sellable item with its own attributes.
    """
    categories = CategorySerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    attributes = serializers.SerializerMethodField()
    available_quantity = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "description",
            "price",
            "currency",
            "shop_name",
            "categories",
            "tags",
            "images",
            "attributes",
            "available_quantity",
            "is_in_stock",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_attributes(self, obj):
        """Return product attributes as {attribute_name: attribute_value}."""
        return obj.get_attributes()

    def get_available_quantity(self, obj):
        return get_product_available_stock(obj)

    def get_is_in_stock(self, obj):
        return get_product_available_stock(obj) > 0


class ProductWriteSerializer(serializers.ModelSerializer):
    """For creating/updating products."""
    slug = serializers.CharField(read_only=True)
    attribute_value_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        write_only=True,
    )
    categories = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        many=True,
        required=False,
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "description",
            "price",
            "currency",
            "shop_name",
            "categories",
            "tags",
            "attribute_value_ids",
            "is_active",
        ]
        read_only_fields = ["id", "slug"]

    def validate_categories(self, categories):
        if not categories:
            raise serializers.ValidationError(
                "Product must belong to at least one category."
            )
        return categories

    def _sync_attribute_values(self, product, attribute_value_ids):
        """Sync ProductAttributeValue records for this product."""
        ProductAttributeValue.objects.filter(product=product).delete()
        if not attribute_value_ids:
            return

        values = AttributeValue.objects.filter(
            id__in=attribute_value_ids,
            is_active=True,
        ).select_related("attribute")

        if values.count() != len(set(attribute_value_ids)):
            raise serializers.ValidationError(
                {"attribute_value_ids": "One or more attribute values are invalid."}
            )

        for value in values:
            ProductAttributeValue.objects.create(
                product=product,
                attribute_value=value,
            )

    def create(self, validated_data):
        categories = validated_data.pop("categories", [])
        tags = validated_data.pop("tags", [])
        attribute_value_ids = validated_data.pop("attribute_value_ids", [])
        product = super().create(validated_data)
        product.categories.set(categories)
        product.tags.set(tags)
        self._sync_attribute_values(product, attribute_value_ids)
        return product

    def update(self, instance, validated_data):
        categories = validated_data.pop("categories", None)
        tags = validated_data.pop("tags", None)
        attribute_value_ids = validated_data.pop("attribute_value_ids", None)
        product = super().update(instance, validated_data)
        if categories is not None:
            product.categories.set(categories)
        if tags is not None:
            product.tags.set(tags)
        if attribute_value_ids is not None:
            self._sync_attribute_values(product, attribute_value_ids)
        return product


class ProductListSerializer(serializers.ModelSerializer):
    """Simplified product info for list endpoints."""
    primary_image = serializers.SerializerMethodField()
    available_quantity = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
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
            "primary_image",
            "attributes",
            "available_quantity",
            "is_in_stock",
            "is_active",
        ]

    def get_primary_image(self, obj):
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

    def get_available_quantity(self, obj):
        return get_product_available_stock(obj)

    def get_is_in_stock(self, obj):
        return get_product_available_stock(obj) > 0
