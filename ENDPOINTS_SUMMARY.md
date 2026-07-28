# API Endpoints Summary

Base URL: `http://localhost:8000/api/v1/`

## Quick Reference

### Authentication (6 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/auth/register/` | POST | AllowAny | Create new account |
| `/auth/login/` | POST | AllowAny | Login & get tokens |
| `/auth/token/refresh/` | POST | AllowAny | Refresh access token |
| `/auth/logout/` | POST | IsAuthenticated | Logout & blacklist token |
| `/auth/password-change/` | POST | IsAuthenticated | Change password |
| `/auth/password-reset-request/` | POST | AllowAny | Request password reset |

### Products & Catalog (8 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/catalog/products/` | GET | AllowAny | List all products |
| `/catalog/products/` | POST | IsManager | Create product |
| `/catalog/products/{id}/` | GET | AllowAny | Get product details |
| `/catalog/products/{id}/` | PUT | IsManager | Update product |
| `/catalog/products/{id}/` | DELETE | IsManager | Delete product |
| `/catalog/categories/` | GET | AllowAny | List categories |
| `/catalog/categories/` | POST | IsManager | Create category |
| `/catalog/tags/` | GET | AllowAny | List tags |

### Shopping Cart (5 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/cart/` | GET | IsAuthenticated | Get user's cart |
| `/cart/items/` | POST | IsAuthenticated | Add item to cart |
| `/cart/items/{id}/` | PUT | IsAuthenticated | Update cart item |
| `/cart/items/{id}/` | DELETE | IsAuthenticated | Remove from cart |
| `/cart/clear/` | POST | IsAuthenticated | Clear entire cart |

### Orders (3 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/orders/` | GET | IsAuthenticated | List user's orders |
| `/orders/` | POST | IsAuthenticated | Create order (checkout) |
| `/orders/{id}/` | GET | IsAuthenticated | Get order details |

### Payments (4 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/payments/` | GET | IsAuthenticated | List user's payments |
| `/payments/initialize/` | POST | IsAuthenticated | Initialize payment |
| `/payments/callback/` | POST | AllowAny | Payment provider webhook |
| `/payments/{id}/refund/` | POST | IsStaff | Refund payment |

### Shipping (4 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/shipping/methods/` | GET | AllowAny | List shipping methods |
| `/shipping/shipments/` | GET | IsAuthenticated | List shipments |
| `/shipping/shipments/create/` | POST | IsStaff | Create shipment |
| `/shipping/shipments/{id}/update-status/` | POST | IsStaff | Update shipment status |

### Reviews (7 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/reviews/` | GET | AllowAny | List approved reviews |
| `/reviews/create/` | POST | IsAuthenticated | Create review |
| `/reviews/{id}/update/` | PUT | IsAuthenticated | Update review (owner) |
| `/reviews/{id}/delete/` | DELETE | IsAuthenticated | Delete review (owner) |
| `/reviews/{id}/vote/` | POST | IsAuthenticated | Vote on review |
| `/reviews/{id}/approve/` | POST | IsStaff | Approve review |
| `/reviews/{id}/reject/` | POST | IsStaff | Reject review |

### Wishlist (4 endpoints)
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/wishlist/` | GET | IsAuthenticated | Get user's wishlist |
| `/wishlist/add/` | POST | IsAuthenticated | Add to wishlist |
| `/wishlist/{id}/remove/` | DELETE | IsAuthenticated | Remove from wishlist |
| `/wishlist/clear/` | POST | IsAuthenticated | Clear wishlist |

---

## Total Endpoints: 45

### By Category
- Authentication: 6
- Products & Catalog: 8
- Shopping Cart: 5
- Orders: 3
- Payments: 4
- Shipping: 4
- Reviews: 7
- Wishlist: 4
- **API Root**: 1

### By Permission
- AllowAny: 10 (Register, Login, Token Refresh, List Products/Categories/Tags, Shipping Methods, List Reviews, Payment Callback)
- IsAuthenticated: 21 (All user actions: Cart, Orders, Payments, Wishlist, Review voting, etc.)
- IsStaff: 9 (Shipment management, payment refunds, review moderation)
- IsManager: 6 (Product management, category management, tag creation)

### By Method
- GET: 16 (All list and detail endpoints)
- POST: 20 (Create and action endpoints)
- PUT: 4 (Full updates)
- PATCH: 0 (Partial updates use PUT)
- DELETE: 4 (Delete operations)

---

## Common Query Parameters

### All List Endpoints Support:
```
?page=1                 # Page number (default: 1)
?page_size=20           # Items per page (default: 20)
?search=keyword         # Text search
?ordering=-created_at   # Sort by field (- for descending)
```

### Filtering (where applicable):
```
?status=pending         # Status filter
?category=1             # Category ID filter
?is_active=true         # Active status filter
```

---

## Authentication Headers

Include with every authenticated request:
```
Authorization: Bearer {access_token}
```

Token obtained from:
- POST `/auth/register/` - New account
- POST `/auth/login/` - Existing account
- POST `/auth/token/refresh/` - Refresh expired token

---

## Response Codes

| Code | Status | Used For |
|------|--------|----------|
| 200 | OK | Successful GET, PUT |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Validation errors |
| 401 | Unauthorized | Missing/invalid token |
| 403 | Forbidden | Permission denied |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Unexpected error |

---

## Common Error Responses

```json
// Validation error (400)
{
  "field_name": ["Error message"]
}

// Auth error (401)
{
  "detail": "Invalid authentication credentials."
}

// Permission error (403)
{
  "detail": "Permission denied."
}

// Not found (404)
{
  "detail": "Not found."
}
```

---

## Usage Examples

### Register
```bash
POST /auth/register/
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "password_confirm": "SecurePass123",
  "first_name": "John",
  "last_name": "Doe"
}
```

### Login
```bash
POST /auth/login/
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

### Browse Products
```bash
GET /catalog/products/?search=shirt&ordering=-price&page=1
```

### Create Order
```bash
POST /orders/
Authorization: Bearer {token}
{
  "shipping_full_name": "John Doe",
  "shipping_phone": "+251911234567",
  "shipping_address": "123 Main Street",
  "shipping_city": "Addis Ababa",
  "shipping_country": "Ethiopia"
}
```

### Add Review
```bash
POST /reviews/create/
Authorization: Bearer {token}
{
  "product_id": 5,
  "rating": 5,
  "title": "Great product!",
  "comment": "Highly recommended"
}
```

---

## Feature Coverage

✓ User Authentication (6 endpoints)
✓ Product Management (8 endpoints)
✓ Shopping Cart (5 endpoints)
✓ Order Management (3 endpoints)
✓ Payment Processing (4 endpoints)
✓ Shipping Tracking (4 endpoints)
✓ Product Reviews (7 endpoints)
✓ Wishlist Management (4 endpoints)
✓ Role-Based Access Control (3 roles)
✓ Token-Based Authentication
✓ Multiple Query Parameters
✓ Comprehensive Error Handling

---

## Integration Checklist

- [ ] Set up authentication (register/login endpoints)
- [ ] Configure token storage (localStorage/cookies)
- [ ] Implement token refresh logic
- [ ] Build product browsing interface
- [ ] Implement shopping cart functionality
- [ ] Add checkout/order creation
- [ ] Integrate payment provider
- [ ] Handle order confirmation
- [ ] Display shipment tracking
- [ ] Implement review system
- [ ] Add wishlist feature
- [ ] Error handling and user feedback
- [ ] Performance optimization (caching)
- [ ] Security review (HTTPS, token management)

---

## Documentation Links

- **Full API Reference**: API_REFERENCE.md
- **Architecture Details**: BACKEND_ARCHITECTURE.md
- **Dependencies**: requirements.txt
