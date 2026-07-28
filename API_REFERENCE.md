# API Reference Guide

Base URL: `http://localhost:8000/api/v1/`

## Table of Contents
1. [Root Endpoint](#root-endpoint)
2. [Authentication](#authentication)
3. [Products & Catalog](#products--catalog)
3. [Shopping Cart](#shopping-cart)
4. [Orders & Checkout](#orders--checkout)
5. [Payments](#payments)
6. [Shipping](#shipping)
7. [Reviews](#reviews)
8. [Wishlist](#wishlist)
9. [Permission Levels](#permission-levels)
10. [Error Handling](#error-handling)

---

## Root Endpoint

### API Root
```
GET /
Permission: AllowAny
Content-Type: application/json

Response (200):
{
  "message": "E-Commerce Backend API v1.0",
  "status": "operational",
  "endpoints": {
    "authentication": {
      "register": "/api/v1/auth/register/",
      "login": "/api/v1/auth/login/",
      "refresh": "/api/v1/auth/token/refresh/",
      "logout": "/api/v1/auth/logout/",
      "password_change": "/api/v1/auth/password-change/",
      "password_reset": "/api/v1/auth/password-reset-request/"
    },
    "products": "/api/v1/catalog/",
    "inventory": "/api/v1/inventory/",
    "cart": "/api/v1/cart/",
    "orders": "/api/v1/orders/",
    "payments": "/api/v1/payments/",
    "shipping": "/api/v1/shipping/",
    "reviews": "/api/v1/reviews/",
    "wishlist": "/api/v1/wishlist/",
    "admin": "/admin/"
  },
  "documentation": {
    "api_reference": "See API_REFERENCE.md",
    "architecture": "See BACKEND_ARCHITECTURE.md",
    "endpoints_summary": "See ENDPOINTS_SUMMARY.md"
  },
  "total_endpoints": 44,
  "roles": ["CUSTOMER", "STAFF", "MANAGER"]
}
```

The root endpoint provides a directory of all available API endpoints and links to documentation.

---

## Authentication

### Register
```
POST /auth/register/
Permission: AllowAny
Content-Type: application/json

Request:
{
  "email": "newuser@example.com",
  "password": "SecurePass123",
  "password_confirm": "SecurePass123",
  "first_name": "John",
  "last_name": "Doe",
  "phone_number": "+251911234567"
}

Response (201):
{
  "user": {
    "id": 1,
    "email": "newuser@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+251911234567",
    "role": "CUSTOMER"
  },
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLC...",
    "refresh": "eyJ0eXAiOiJKV1QiLC..."
  }
}
```

### Login
```
POST /auth/login/
Permission: AllowAny
Content-Type: application/json

Request:
{
  "email": "user@example.com",
  "password": "password123"
}

Response (200):
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+251911234567",
    "role": "CUSTOMER"
  },
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLC...",
    "refresh": "eyJ0eXAiOiJKV1QiLC..."
  }
}
```

### Refresh Token
```
POST /auth/token/refresh/
Permission: AllowAny
Content-Type: application/json

Request:
{
  "refresh": "eyJ0eXAiOiJKV1QiLC..."
}

Response (200):
{
  "access": "eyJ0eXAiOiJKV1QiLC..."
}
```

### Logout
```
POST /auth/logout/
Permission: IsAuthenticated
Content-Type: application/json

Request:
{
  "refresh": "eyJ0eXAiOiJKV1QiLC..."
}

Response (205):
{
  "detail": "Successfully logged out."
}
```

### Change Password
```
POST /auth/password-change/
Permission: IsAuthenticated
Content-Type: application/json

Request:
{
  "current_password": "oldpassword123",
  "new_password": "newpassword123",
  "confirm_new_password": "newpassword123"
}

Response (200):
{
  "detail": "Password changed successfully."
}
```

### Request Password Reset
```
POST /auth/password-reset-request/
Permission: AllowAny
Content-Type: application/json

Request:
{
  "email": "user@example.com"
}

Response (200):
{
  "detail": "If an account exists, a reset email has been sent."
}
```

**Token Management:**
```
Authorization: Bearer {access_token}
```
- Access token valid for 15 minutes
- Refresh token valid for 7 days
- Include token in Authorization header for all authenticated requests

---

## Products & Catalog

### List Products
```
GET /catalog/products/
Permission: AllowAny (public)
Query Parameters:
  - search: Search by name/description
  - category: Filter by category ID
  - tag: Filter by tag ID
  - ordering: Sort by field (e.g., -created_at, price)
  - page: Page number for pagination
  - page_size: Items per page

Example:
GET /catalog/products/?search=shirt&category=1&ordering=-price&page=1

Response (200):
{
  "count": 150,
  "next": "http://...?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Classic T-Shirt",
      "slug": "classic-t-shirt-black-xl",
      "sku": "CTS-BLK-XL",
      "description": "High-quality cotton t-shirt",
      "price": "29.99",
      "currency": "ETB",
      "shop_name": "Fashion Store",
      "categories": [1, 2],
      "tags": [3, 4],
      "attributes": {
        "Color": "Black",
        "Size": "XL"
      },
      "images": [
        {
          "id": 1,
          "image": "https://...",
          "alt_text": "Front view"
        }
      ],
      "is_active": true,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### Get Product Details
```
GET /catalog/products/{id}/
Permission: AllowAny (public)

Response (200):
{
  "id": 1,
  "name": "Classic T-Shirt",
  "slug": "classic-t-shirt-black-xl",
  "sku": "CTS-BLK-XL",
  "description": "...",
  "price": "29.99",
  "currency": "ETB",
  "shop_name": "Fashion Store",
  "categories": [1, 2],
  "tags": [3, 4],
  "attributes": {
    "Color": "Black",
    "Size": "XL"
  },
  "images": [...],
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Create Product
```
POST /catalog/products/
Permission: IsManager
Content-Type: application/json

Request:
{
  "name": "New Product",
  "sku": "SKU-001",
  "description": "Product description",
  "price": "99.99",
  "currency": "ETB",
  "shop_name": "My Shop",
  "categories": [1, 2],
  "tags": [1],
  "is_active": true
}

Response (201):
{
  "id": 2,
  "name": "New Product",
  "slug": "new-product",
  "sku": "SKU-001",
  ...
}
```

### Update Product
```
PUT /catalog/products/{id}/
PATCH /catalog/products/{id}/
Permission: IsManager

Response (200): Updated product object
```

### Delete Product
```
DELETE /catalog/products/{id}/
Permission: IsManager

Response (204): No content
```

### List Categories
```
GET /catalog/categories/
Permission: AllowAny (public)

Response (200):
[
  {
    "id": 1,
    "name": "Electronics",
    "slug": "electronics",
    "parent": null,
    "is_active": true
  }
]
```

### Create Category
```
POST /catalog/categories/
Permission: IsManager

Request:
{
  "name": "New Category",
  "parent": null
}

Response (201): Category object
```

### List Tags
```
GET /catalog/tags/
Permission: AllowAny (public)

Response (200):
[
  {
    "id": 1,
    "name": "Sale",
    "slug": "sale",
    "is_active": true
  }
]
```

### Create Tag
```
POST /catalog/tags/
Permission: IsManager

Request:
{
  "name": "New Tag"
}

Response (201): Tag object
```

---

## Shopping Cart

### Get Cart
```
GET /cart/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (200):
{
  "id": 1,
  "user": 1,
  "items": [
    {
      "id": 1,
      "product": 5,
      "product_name": "Classic T-Shirt",
      "sku": "CTS-BLK-XL",
      "price": "29.99",
      "quantity": 2,
      "total": "59.98",
      "created_at": "2024-01-20T08:00:00Z"
    }
  ],
  "total_items": 2,
  "total_price": "59.98",
  "created_at": "2024-01-20T08:00:00Z",
  "updated_at": "2024-01-20T08:00:00Z"
}
```

### Add Item to Cart
```
POST /cart/items/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "product": 5,
  "quantity": 2
}

Response (201):
{
  "id": 1,
  "product": 5,
  "product_name": "Classic T-Shirt",
  "sku": "CTS-BLK-XL",
  "price": "29.99",
  "quantity": 2
}
```

### Update Cart Item
```
PUT /cart/items/{id}/
PATCH /cart/items/{id}/
Permission: IsAuthenticated
Authorization: Bearer {token}

Request:
{
  "quantity": 3
}

Response (200): Updated cart item
```

### Remove Item from Cart
```
DELETE /cart/items/{id}/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (204): No content
```

### Clear Cart
```
POST /cart/clear/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (204): No content
```

---

## Orders & Checkout

### Create Order (Checkout)
```
POST /orders/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "shipping_full_name": "John Doe",
  "shipping_phone": "+251911234567",
  "shipping_address": "123 Main Street",
  "shipping_city": "Addis Ababa",
  "shipping_country": "Ethiopia"
}

Response (201):
{
  "id": 1,
  "order_number": "ORD-2024-00001",
  "status": "pending",
  "subtotal": "59.98",
  "shipping_cost": "0.00",
  "total": "59.98",
  "shipping_full_name": "John Doe",
  "shipping_phone": "+251911234567",
  "shipping_address": "123 Main Street",
  "shipping_city": "Addis Ababa",
  "shipping_country": "Ethiopia",
  "items": [
    {
      "id": 1,
      "product": 5,
      "product_name": "Classic T-Shirt",
      "sku": "CTS-BLK-XL",
      "unit_price": "29.99",
      "quantity": 2,
      "subtotal": "59.98",
      "selected_options": {
        "Color": "Black",
        "Size": "XL"
      }
    }
  ],
  "created_at": "2024-01-20T10:00:00Z",
  "updated_at": "2024-01-20T10:00:00Z"
}
```

### List Orders
```
GET /orders/
Permission: IsAuthenticated (customers see own, staff see all)
Authorization: Bearer {token}
Query Parameters:
  - status: Filter by status (pending, confirmed, processing, shipped, delivered, cancelled)
  - ordering: Sort by field

Response (200):
{
  "count": 5,
  "results": [
    {
      "id": 1,
      "order_number": "ORD-2024-00001",
      "status": "confirmed",
      "total": "59.98",
      "items": [...],
      "created_at": "2024-01-20T10:00:00Z"
    }
  ]
}
```

### Get Order Details
```
GET /orders/{id}/
Permission: IsAuthenticated (customer sees own, staff sees all)
Authorization: Bearer {token}

Response (200): Order object with all details
```

---

## Payments

### Initialize Payment
```
POST /payments/initialize/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "order_id": 1,
  "provider": "stripe"
}

Response (201):
{
  "id": 1,
  "order": 1,
  "amount": "59.98",
  "currency": "ETB",
  "status": "pending",
  "provider": "stripe",
  "transaction_id": null,
  "created_at": "2024-01-20T10:00:00Z"
}
```

### Payment Callback (Webhook)
```
POST /payments/callback/
Permission: AllowAny (provider webhook, no auth required)
Content-Type: application/json

Request:
{
  "order_id": 1,
  "transaction_id": "txn_1234567890",
  "status": "successful",
  "provider": "stripe",
  "provider_reference": "pi_1234567890"
}

Response (200):
{
  "id": 1,
  "order": 1,
  "amount": "59.98",
  "status": "successful",
  "transaction_id": "txn_1234567890",
  "provider": "stripe"
}
```

### List Payments
```
GET /payments/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (200):
{
  "results": [
    {
      "id": 1,
      "order": 1,
      "amount": "59.98",
      "status": "successful",
      "provider": "stripe",
      "transaction_id": "txn_1234567890",
      "created_at": "2024-01-20T10:00:00Z"
    }
  ]
}
```

### Refund Payment
```
POST /payments/{id}/refund/
Permission: IsStaff
Authorization: Bearer {staff_token}

Response (200):
{
  "id": 1,
  "order": 1,
  "amount": "59.98",
  "status": "refunded",
  "provider": "stripe"
}
```

---

## Shipping

### List Shipping Methods
```
GET /shipping/methods/
Permission: AllowAny (public)

Response (200):
[
  {
    "id": 1,
    "name": "Standard Shipping",
    "code": "STANDARD",
    "description": "3-5 business days",
    "base_cost": "10.00",
    "estimated_days_min": 3,
    "estimated_days_max": 5,
    "is_active": true
  }
]
```

### Create Shipment
```
POST /shipping/shipments/create/
Permission: IsStaff
Authorization: Bearer {staff_token}
Content-Type: application/json

Request:
{
  "order_id": 1,
  "shipping_method": 1,
  "tracking_number": "1Z999AA10123456784",
  "carrier_url": "https://tracking.ups.com/..."
}

Response (201):
{
  "id": 1,
  "order": 1,
  "shipping_method": 1,
  "status": "pending",
  "tracking_number": "1Z999AA10123456784",
  "carrier_url": "https://tracking.ups.com/...",
  "shipped_at": null,
  "delivered_at": null
}
```

### Update Shipment Status
```
POST /shipping/shipments/{id}/update-status/
Permission: IsStaff
Authorization: Bearer {staff_token}
Content-Type: application/json

Request:
{
  "status": "shipped",
  "tracking_number": "1Z999AA10123456784"
}

Response (200):
{
  "id": 1,
  "order": 1,
  "status": "shipped",
  "tracking_number": "1Z999AA10123456784",
  "shipped_at": "2024-01-21T14:00:00Z"
}
```

### Get Shipment
```
GET /shipping/shipments/{id}/
Permission: IsAuthenticated (customer sees own order's shipment, staff sees all)
Authorization: Bearer {token}

Response (200): Shipment object
```

### List Shipments
```
GET /shipping/shipments/
Permission: IsStaff (staff only)
Authorization: Bearer {staff_token}

Response (200):
{
  "results": [shipment objects]
}
```

---

## Reviews

### List Reviews
```
GET /reviews/
Permission: AllowAny (public, shows approved reviews only)
Query Parameters:
  - product_id: Filter by product ID
  - ordering: Sort by field (e.g., -created_at, -rating)

Response (200):
{
  "results": [
    {
      "id": 1,
      "user_email": "customer@example.com",
      "product": 5,
      "rating": 5,
      "title": "Excellent product!",
      "comment": "Works great, highly recommended",
      "status": "approved",
      "helpful_count": 12,
      "unhelpful_count": 1,
      "created_at": "2024-01-10T15:00:00Z"
    }
  ]
}
```

### Create Review
```
POST /reviews/create/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "product_id": 5,
  "rating": 5,
  "title": "Excellent product!",
  "comment": "Works great, highly recommended",
  "order_item_id": 1
}

Response (201):
{
  "id": 1,
  "product": 5,
  "rating": 5,
  "title": "Excellent product!",
  "comment": "Works great, highly recommended",
  "status": "pending",
  "helpful_count": 0,
  "unhelpful_count": 0
}
```

### Update Review
```
PUT /reviews/{id}/update/
PATCH /reviews/{id}/update/
Permission: IsAuthenticated (owner only)
Authorization: Bearer {token}

Request:
{
  "rating": 4,
  "comment": "Good, but could be better"
}

Response (200): Updated review
```

### Delete Review
```
DELETE /reviews/{id}/delete/
Permission: IsAuthenticated (owner only)
Authorization: Bearer {token}

Response (204): No content
```

### Vote on Review
```
POST /reviews/{id}/vote/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "vote_type": "helpful"  // or "unhelpful"
}

Response (200):
{
  "id": 1,
  "helpful_count": 13,
  "unhelpful_count": 1
}
```

### Approve Review
```
POST /reviews/{id}/approve/
Permission: IsStaff
Authorization: Bearer {staff_token}

Response (200):
{
  "id": 1,
  "status": "approved"
}
```

### Reject Review
```
POST /reviews/{id}/reject/
Permission: IsStaff
Authorization: Bearer {staff_token}

Response (200):
{
  "id": 1,
  "status": "rejected"
}
```

---

## Wishlist

### Get Wishlist
```
GET /wishlist/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (200):
{
  "id": 1,
  "user": 1,
  "items": [
    {
      "id": 1,
      "product": 5,
      "product_name": "Classic T-Shirt",
      "sku": "CTS-BLK-XL",
      "price": "29.99",
      "created_at": "2024-01-15T10:00:00Z"
    }
  ],
  "created_at": "2024-01-15T10:00:00Z"
}
```

### Add to Wishlist
```
POST /wishlist/add/
Permission: IsAuthenticated
Authorization: Bearer {token}
Content-Type: application/json

Request:
{
  "product_id": 5
}

Response (201):
{
  "id": 1,
  "product": 5,
  "product_name": "Classic T-Shirt",
  "sku": "CTS-BLK-XL",
  "price": "29.99"
}
```

### Remove from Wishlist
```
DELETE /wishlist/{id}/remove/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (204): No content
```

### Clear Wishlist
```
POST /wishlist/clear/
Permission: IsAuthenticated
Authorization: Bearer {token}

Response (204): No content
```

---

## Permission Levels

### Permission Classes

| Permission | Role | Description |
|-----------|------|-------------|
| `AllowAny` | None | No authentication required (public) |
| `IsAuthenticated` | CUSTOMER, STAFF, MANAGER | User must be logged in |
| `IsStaff` | STAFF, MANAGER | User must have STAFF role |
| `IsManager` | MANAGER | User must have MANAGER role |

### Role Hierarchy

1. **CUSTOMER** (default)
   - Browse products (GET)
   - Manage own cart
   - Create orders
   - View own orders
   - Create reviews
   - Vote on reviews
   - Manage wishlist
   - Change own password

2. **STAFF**
   - All CUSTOMER permissions
   - Create/edit/delete shipments
   - Update order status
   - Refund payments
   - Approve/reject reviews
   - Access staff endpoints

3. **MANAGER**
   - All STAFF permissions
   - Create/edit/delete products
   - Create/edit categories & tags
   - Manage inventory & warehouses
   - Full admin access

### Endpoint Permission Matrix

| Endpoint | Method | AllowAny | Authenticated | Staff | Manager |
|----------|--------|----------|---------------|-------|---------|
| /auth/register | POST | ✓ | - | - | - |
| /auth/login | POST | ✓ | - | - | - |
| /auth/logout | POST | - | ✓ | ✓ | ✓ |
| /catalog/products | GET | ✓ | - | - | - |
| /catalog/products | POST | - | - | - | ✓ |
| /catalog/products/{id} | PUT/DELETE | - | - | - | ✓ |
| /cart | GET | - | ✓ | ✓ | ✓ |
| /cart/items | POST | - | ✓ | ✓ | ✓ |
| /orders | GET | - | ✓ | ✓* | ✓* |
| /orders | POST | - | ✓ | ✓ | ✓ |
| /payments/initialize | POST | - | ✓ | ✓ | ✓ |
| /payments/callback | POST | ✓ | - | - | - |
| /payments/{id}/refund | POST | - | - | ✓ | ✓ |
| /shipping/methods | GET | ✓ | - | - | - |
| /shipping/shipments/create | POST | - | - | ✓ | ✓ |
| /reviews | GET | ✓ | - | - | - |
| /reviews/create | POST | - | ✓ | ✓ | ✓ |
| /reviews/{id}/approve | POST | - | - | ✓ | ✓ |
| /wishlist | GET | - | ✓ | ✓ | ✓ |

*Staff sees all, Customer sees own

---

## Error Handling

### Validation Error (400)
```json
{
  "field_name": ["Error message"],
  "non_field_errors": ["General error message"]
}
```

### Authentication Error (401)
```json
{
  "detail": "Invalid authentication credentials."
}
```

### Permission Denied (403)
```json
{
  "detail": "Permission denied."
}
```

### Not Found (404)
```json
{
  "detail": "Not found."
}
```

### Server Error (500)
```json
{
  "detail": "Internal server error."
}
```

### HTTP Status Codes

| Code | Status | Use Case |
|------|--------|----------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE or action with no response body |
| 400 | Bad Request | Validation error, missing required fields |
| 401 | Unauthorized | Missing or invalid authentication token |
| 403 | Forbidden | Authenticated but lacks permission |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Unexpected server-side error |

---

## Common Query Parameters

### Pagination
```
?page=1&page_size=20
```

### Filtering
```
?status=pending
?category=1
?is_active=true
```

### Searching
```
?search=laptop
?search=shirt
```

### Ordering
```
?ordering=-created_at   // Descending
?ordering=price         // Ascending
?ordering=-price,name   // Multiple fields
```

### Combining Parameters
```
?search=laptop&category=1&ordering=-price&page=1
```

---

## Complete Checkout Flow Example

```javascript
// Step 1: User registers or logs in
POST /auth/login/
Response: { user, tokens }
Store tokens for future requests

// Step 2: Browse products
GET /catalog/products/?search=shirt

// Step 3: Add items to cart
POST /cart/items/
{ product: 5, quantity: 2 }

// Step 4: View cart
GET /cart/

// Step 5: Create order (checkout)
POST /orders/
{
  shipping_full_name: "John Doe",
  shipping_phone: "+251911234567",
  shipping_address: "123 Main Street",
  shipping_city: "Addis Ababa",
  shipping_country: "Ethiopia"
}
Response: { id: 1, order_number: "ORD-2024-00001", ... }

// Step 6: Initialize payment
POST /payments/initialize/
{ order_id: 1, provider: "stripe" }

// Step 7: Redirect to payment provider (frontend)
window.location = payment_provider_url

// Step 8: Payment provider calls webhook
POST /payments/callback/ (from payment provider)

// Step 9: Order automatically confirmed
// Customer can now view order

// Step 10: Staff creates shipment
POST /shipping/shipments/create/
{ order_id: 1, shipping_method: 1, tracking_number: "..." }

// Step 11: Customer can track shipment
GET /shipping/shipments/{id}/

// Step 12: Customer can leave review
POST /reviews/create/
{ product_id: 5, rating: 5, title: "Great!", comment: "..." }
```

---

## API Best Practices

1. **Always include Authentication header**
   ```
   Authorization: Bearer {access_token}
   ```

2. **Handle token expiration**
   - Access token expires after 15 minutes
   - Use refresh token to get new access token
   - Refresh token expires after 7 days

3. **Pagination**
   - Always use pagination for list endpoints
   - Default page size is 20
   - Adjust with `page_size` parameter

4. **Error handling**
   - Check HTTP status code
   - Parse error response for details
   - Display user-friendly error messages

5. **Search and filtering**
   - Use search for text-based queries
   - Use filters for specific field values
   - Combine for powerful queries

6. **Stock availability**
   - Check product availability before checkout
   - Handle "out of stock" errors gracefully
   - Notify users if items become unavailable

7. **Caching**
   - Cache product catalog (1 hour TTL)
   - Invalidate on product updates
   - Cache shipping methods (24 hour TTL)

---

## Support & Documentation

For additional help:
- Check BACKEND_ARCHITECTURE.md for system design
- Review requirements.txt for dependencies
- Contact support team with API issues
