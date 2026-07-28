from rest_framework import serializers
from apps.products.models.category import Category
from apps.products.models.product import Product


class CategoryReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class CategoryChildSerializer(serializers.ModelSerializer):
    """Recursive serializer for nested category hierarchies."""
    image = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "parent", "image", "is_active", "children"]
        read_only_fields = ["id", "slug", "parent"]

    def _build_image_url(self, image_field):
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(image_field.url)
        return image_field.url

    def _get_product_cover_image(self, category):
        product = (
            Product.objects.filter(
                is_active=True,
                categories=category,
                is_deleted=False,
            )
            .prefetch_related("images")
            .first()
        )
        if not product:
            return None

        image = product.images.filter(is_primary=True).first() or product.images.first()
        if not image:
            return None

        return self._build_image_url(image.image)

    def get_image(self, obj):
        if obj.image:
            return self._build_image_url(obj.image)

        return self._get_product_cover_image(obj)

    def get_children(self, obj):
        """Recursively return active children categories."""
        # Get active children only
        active_children = obj.children.filter(is_active=True)
        
        # Always return a list, even if empty
        serializer = CategoryChildSerializer(
            active_children,
            many=True,
            context=self.context,
        )
        return serializer.data


class CategorySerializer(serializers.ModelSerializer):
    """Full category serializer with recursive hierarchical children."""
    image = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "parent", "image", "is_active", "children"]
        read_only_fields = ["id", "slug", "parent"]

    def _build_image_url(self, image_field):
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(image_field.url)
        return image_field.url

    def _get_product_cover_image(self, category):
        product = (
            Product.objects.filter(
                is_active=True,
                categories=category,
                is_deleted=False,
            )
            .prefetch_related("images")
            .first()
        )
        if not product:
            return None

        image = product.images.filter(is_primary=True).first() or product.images.first()
        if not image:
            return None

        return self._build_image_url(image.image)

    def get_image(self, obj):
        if obj.image:
            return self._build_image_url(obj.image)

        return self._get_product_cover_image(obj)

    def get_children(self, obj):
        """Recursively return active children categories."""
        # Get active children only
        active_children = obj.children.filter(is_active=True)
        
        # Always return a list, even if empty (requirement #1)
        serializer = CategoryChildSerializer(
            active_children,
            many=True,
            context=self.context,
        )
        return serializer.data
