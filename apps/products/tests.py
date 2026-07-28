"""
Comprehensive tests for Product, Category, and Attribute functionality.

Test Coverage:
1. Product list endpoint
2. Product detail endpoint (by ID and slug)
3. Soft-deleted product exclusion
4. Product detail with images, categories, tags, attributes
5. Category hierarchy
6. Category API with nested children
7. AttributeValue slug auto-generation
"""

from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from apps.products.models import (
    Product,
    Category,
    Tag,
    Attribute,
    AttributeValue,
    ProductAttribute,
    ProductAttributeValue,
)
from apps.products.models.productImage import ProductImage
from apps.inventory.models import Warehouse, Inventory

User = get_user_model()


class ProductDetailEndpointTests(TestCase):
    """Tests for GET /api/v1/catalog/products/<id>/ and <slug>/"""

    def setUp(self):
        self.client = APIClient()
        
        # Create a manager user
        self.manager = User.objects.create_user(
            email='manager@test.com',
            password='testpass123',
            role='MANAGER',
        )
        
        # Create category
        self.category = Category.objects.create(
            name='Test Category',
            is_active=True,
        )
        
        # Create tags
        self.tag1 = Tag.objects.create(name='Sale', is_active=True)
        self.tag2 = Tag.objects.create(name='New', is_active=True)
        
        # Create attributes
        self.color_attr = Attribute.objects.create(
            name='Color',
            slug='color',
            is_active=True,
        )
        self.size_attr = Attribute.objects.create(
            name='Size',
            slug='size',
            is_active=True,
        )
        
        # Create attribute values
        self.black_value = AttributeValue.objects.create(
            attribute=self.color_attr,
            value='Black',
            is_active=True,
        )
        self.xl_value = AttributeValue.objects.create(
            attribute=self.size_attr,
            value='XL',
            is_active=True,
        )
        
        # Create product
        self.product = Product.objects.create(
            name='Classic T-Shirt Black XL',
            sku='CTS-BLK-XL',
            description='High-quality cotton t-shirt',
            price=Decimal('29.99'),
            currency='ETB',
            shop_name='Test Shop',
            is_active=True,
        )
        self.product.categories.add(self.category)
        self.product.tags.add(self.tag1, self.tag2)
        
        # Add product attributes
        ProductAttributeValue.objects.create(
            product=self.product,
            attribute_value=self.black_value,
        )
        ProductAttributeValue.objects.create(
            product=self.product,
            attribute_value=self.xl_value,
        )
        
        # Add product images
        ProductImage.objects.create(
            product=self.product,
            image='test_image_1.jpg',
            alt_text='Front view',
            is_primary=True,
            display_order=0,
        )
        ProductImage.objects.create(
            product=self.product,
            image='test_image_2.jpg',
            alt_text='Back view',
            is_primary=False,
            display_order=1,
        )
        
        # Create warehouse and inventory
        self.warehouse = Warehouse.objects.create(
            name='Main Warehouse',
            code='MAIN',
            city='Addis Ababa',
            country='Ethiopia',
            is_active=True,
        )
        self.inventory = Inventory.objects.create(
            warehouse=self.warehouse,
            product=self.product,
            quantity=100,
            reserved_quantity=10,
        )

    def test_product_list_endpoint_works(self):
        """Test: Product list endpoint returns 200"""
        response = self.client.get('/api/v1/catalog/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_product_detail_by_id_works(self):
        """Test: Product detail endpoint by ID works"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.product.id)
        self.assertEqual(response.data['name'], 'Classic T-Shirt Black XL')

    def test_product_detail_by_slug_works(self):
        """Test: Product detail endpoint by slug works"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.slug}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Classic T-Shirt Black XL')

    def test_nonexistent_product_returns_404(self):
        """Test: Nonexistent product returns 404"""
        response = self.client.get('/api/v1/catalog/products/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_soft_deleted_product_not_exposed(self):
        """Test: Soft-deleted product is not exposed publicly"""
        # Soft delete the product
        self.product.soft_delete()
        
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_inactive_product_not_exposed(self):
        """Test: Inactive product is not exposed publicly"""
        self.product.is_active = False
        self.product.save()
        
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_product_detail_includes_images(self):
        """Test: Product detail returns images"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('images', response.data)
        self.assertEqual(len(response.data['images']), 2)
        self.assertIn('image_url', response.data['images'][0])

    def test_product_detail_includes_categories(self):
        """Test: Product detail returns categories"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('categories', response.data)
        self.assertEqual(len(response.data['categories']), 1)
        self.assertEqual(response.data['categories'][0]['name'], 'Test Category')

    def test_product_detail_includes_tags(self):
        """Test: Product detail returns tags"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tags', response.data)
        self.assertEqual(len(response.data['tags']), 2)
        tag_names = [tag['name'] for tag in response.data['tags']]
        self.assertIn('Sale', tag_names)
        self.assertIn('New', tag_names)

    def test_product_detail_includes_attributes(self):
        """Test: Product detail returns product attribute values"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('attributes', response.data)
        self.assertEqual(response.data['attributes']['Color'], 'Black')
        self.assertEqual(response.data['attributes']['Size'], 'XL')

    def test_product_detail_includes_price_and_sku(self):
        """Test: Product detail returns correct price and SKU"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['sku'], 'CTS-BLK-XL')
        self.assertEqual(response.data['price'], '29.99')

    def test_product_detail_includes_stock_availability(self):
        """Test: Product detail returns stock availability"""
        response = self.client.get(f'/api/v1/catalog/products/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('available_quantity', response.data)
        self.assertIn('is_in_stock', response.data)
        # Available quantity = total - reserved = 100 - 10 = 90
        self.assertEqual(response.data['available_quantity'], 90)
        self.assertTrue(response.data['is_in_stock'])


class CategoryHierarchyTests(TestCase):
    """Tests for category hierarchy and nested children"""

    def setUp(self):
        self.client = APIClient()
        
        # Create root categories
        self.clothing = Category.objects.create(
            name='Clothing',
            is_active=True,
        )
        self.electronics = Category.objects.create(
            name='Electronics',
            is_active=True,
        )
        
        # Create subcategories under Clothing
        self.mens = Category.objects.create(
            name="Men's Clothing",
            parent=self.clothing,
            is_active=True,
        )
        self.womens = Category.objects.create(
            name="Women's Clothing",
            parent=self.clothing,
            is_active=True,
        )
        
        # Create inactive subcategory
        self.kids = Category.objects.create(
            name="Kids' Clothing",
            parent=self.clothing,
            is_active=False,
        )

    def test_root_categories_returned(self):
        """Test: GET /api/v1/catalog/categories/ returns active root categories"""
        response = self.client.get('/api/v1/catalog/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should return 2 root categories (Clothing, Electronics)
        self.assertEqual(len(response.data), 2)

    def test_inactive_root_categories_excluded(self):
        """Test: Inactive root categories are excluded"""
        self.clothing.is_active = False
        self.clothing.save()
        
        response = self.client.get('/api/v1/catalog/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should return only 1 (Electronics)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Electronics')

    def test_active_subcategories_included(self):
        """Test: Active subcategories are included in response"""
        response = self.client.get('/api/v1/catalog/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Find Clothing category
        clothing_data = next(c for c in response.data if c['name'] == 'Clothing')
        
        # Should have children
        self.assertIsNotNone(clothing_data['children'])
        self.assertEqual(len(clothing_data['children']), 2)  # Men's and Women's (not Kids)
        
        child_names = [child['name'] for child in clothing_data['children']]
        self.assertIn("Men's Clothing", child_names)
        self.assertIn("Women's Clothing", child_names)

    def test_inactive_subcategories_excluded(self):
        """Test: Inactive subcategories are excluded"""
        response = self.client.get('/api/v1/catalog/categories/')
        clothing_data = next(c for c in response.data if c['name'] == 'Clothing')
        
        # Should not include Kids category
        child_names = [child['name'] for child in clothing_data['children']]
        self.assertNotIn("Kids' Clothing", child_names)

    def test_category_hierarchy_structure(self):
        """Test: Category hierarchy is correctly serialized"""
        response = self.client.get('/api/v1/catalog/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify structure
        for category in response.data:
            self.assertIn('id', category)
            self.assertIn('name', category)
            self.assertIn('slug', category)
            self.assertIn('is_active', category)
            
            # If has children, they should also have required fields
            if 'children' in category and category['children']:
                for child in category['children']:
                    self.assertIn('id', child)
                    self.assertIn('name', child)
                    self.assertIn('slug', child)
                    self.assertIn('is_active', child)


class AttributeValueSlugTests(TestCase):
    """Tests for AttributeValue slug auto-generation"""

    def test_attributevalue_auto_generates_slug_from_value(self):
        """Test: AttributeValue automatically generates slug from value"""
        attr = Attribute.objects.create(
            name='Color',
            slug='color',
            is_active=True,
        )
        
        av = AttributeValue.objects.create(
            attribute=attr,
            value='Black',
        )
        
        self.assertEqual(av.slug, 'black')

    def test_attributevalue_slug_handles_spaces(self):
        """Test: AttributeValue slug converts spaces to hyphens"""
        attr = Attribute.objects.create(
            name='Color',
            slug='color',
            is_active=True,
        )
        
        av = AttributeValue.objects.create(
            attribute=attr,
            value='Dark Blue',
        )
        
        self.assertEqual(av.slug, 'dark-blue')

    def test_existing_attributevalue_records_work(self):
        """Test: Existing AttributeValue records continue working"""
        attr = Attribute.objects.create(
            name='Size',
            slug='size',
            is_active=True,
        )
        
        # Create with explicit slug (legacy)
        av = AttributeValue.objects.create(
            attribute=attr,
            value='Large',
            slug='lg',  # Explicit slug
        )
        
        # Should preserve explicit slug
        av.refresh_from_db()
        self.assertEqual(av.slug, 'lg')


class CategoryProductFilteringTests(TestCase):
    """Tests for category-based product filtering"""

    def setUp(self):
        self.client = APIClient()
        
        # Create categories
        self.clothing = Category.objects.create(
            name='Clothing',
            is_active=True,
        )
        self.electronics = Category.objects.create(
            name='Electronics',
            is_active=True,
        )
        
        # Create products
        self.shirt = Product.objects.create(
            name='T-Shirt',
            sku='TS-001',
            price=Decimal('25.00'),
            is_active=True,
        )
        self.shirt.categories.add(self.clothing)
        
        self.phone = Product.objects.create(
            name='Smartphone',
            sku='PH-001',
            price=Decimal('500.00'),
            is_active=True,
        )
        self.phone.categories.add(self.electronics)

    def test_product_filtering_by_category_slug(self):
        """Test: Product listing filters by category slug"""
        response = self.client.get(f'/api/v1/catalog/products/?category={self.clothing.slug}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should return products from this category
        self.assertGreater(len(response.data['results']), 0)
        product_names = [p['name'] for p in response.data['results']]
        self.assertIn('T-Shirt', product_names)


class InventoryDependencyTests(TestCase):
    """Tests to verify Inventory no longer references ProductVariant"""

    def test_inventory_references_product_not_variant(self):
        """Verify: Inventory FK is to Product, not ProductVariant"""
        # This test documents that the refactoring is complete
        from django.db.models import ForeignKey
        
        # Get the Product FK from Inventory model
        product_field = Inventory._meta.get_field('product')
        
        # Should be ForeignKey to Product
        self.assertIsInstance(product_field, ForeignKey)
        self.assertEqual(product_field.related_model.__name__, 'Product')

    def test_inventory_works_with_product(self):
        """Test: Inventory operations work with Product"""
        product = Product.objects.create(
            name='Test Product',
            sku='TEST-001',
            price=Decimal('10.00'),
        )
        
        warehouse = Warehouse.objects.create(
            name='Test Warehouse',
            code='TEST',
        )
        
        inventory = Inventory.objects.create(
            product=product,
            warehouse=warehouse,
            quantity=100,
        )
        
        self.assertEqual(inventory.product.id, product.id)
        self.assertEqual(inventory.available_quantity, 100)
