from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


class APIRootView(APIView):
    """Root API endpoint with links to all available endpoints."""
    permission_classes = [AllowAny]
    
    def get(self, request):
        return Response({
            "message": "E-Commerce Backend API v1.0",
            "status": "operational",
            "endpoints": {
                "authentication": {
                    "register": "/api/v1/auth/register/",
                    "login": "/api/v1/auth/login/",
                    "refresh": "/api/v1/auth/token/refresh/",
                    "logout": "/api/v1/auth/logout/",
                    "password_change": "/api/v1/auth/password-change/",
                    "password_reset": "/api/v1/auth/password-reset-request/",
                },
                "products": "/api/v1/catalog/",
                "inventory": "/api/v1/inventory/",
                "cart": "/api/v1/cart/",
                "orders": "/api/v1/orders/",
                "payments": "/api/v1/payments/",
                "shipping": "/api/v1/shipping/",
                "reviews": "/api/v1/reviews/",
                "wishlist": "/api/v1/wishlist/",
                "admin": "/admin/",
            },
            "documentation": {
                "api_reference": "See API_REFERENCE.md",
                "architecture": "See BACKEND_ARCHITECTURE.md",
                "endpoints_summary": "See ENDPOINTS_SUMMARY.md",
            },
            "total_endpoints": 44,
            "roles": ["CUSTOMER", "STAFF", "MANAGER"],
        })


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", APIRootView.as_view(), name="api_root"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/auth/token/refresh/",
         TokenRefreshView.as_view(), name="token_refresh"),
    path("api/v1/catalog/", include("apps.products.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),
    path("api/v1/cart/", include("apps.carts.urls")),
    path("api/v1/orders/", include("apps.orders.urls")),
    path("api/v1/payments/", include("apps.payments.urls")),
    path("api/v1/shipping/", include("apps.shipping.urls")),
    path("api/v1/reviews/", include("apps.reviews.urls")),
    path("api/v1/wishlist/", include("apps.wishlist.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
