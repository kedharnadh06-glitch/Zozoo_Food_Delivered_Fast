"""ZOZOO root URL configuration."""
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.core.sitemaps import RestaurantSitemap

sitemaps = {"restaurants": RestaurantSitemap}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),

    # Frontend (server-rendered pages)
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("restaurants/", include("apps.restaurants.urls")),
    path("cart/", include("apps.cart.urls")),
    path("orders/", include("apps.orders.urls")),
    path("wishlist/", include("apps.wishlist.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("panel/", include("apps.restaurant_panel.urls")),
    path("dashboard/", include("apps.dashboard.urls")),

    # REST API (v1)
    path("api/v1/auth/", include("apps.accounts.api_urls")),
    path("api/v1/restaurants/", include("apps.restaurants.api_urls")),
    path("api/v1/menu/", include("apps.menu.api_urls")),
    path("api/v1/cart/", include("apps.cart.api_urls")),
    path("api/v1/orders/", include("apps.orders.api_urls")),
    path("api/v1/payments/", include("apps.payments.api_urls")),
    path("api/v1/reviews/", include("apps.reviews.api_urls")),
    path("api/v1/wishlist/", include("apps.wishlist.api_urls")),
    path("api/v1/notifications/", include("apps.notifications.api_urls")),
    path("api/v1/panel/", include("apps.restaurant_panel.api_urls")),
    path("api/v1/dashboard/", include("apps.dashboard.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

admin.site.site_header = "ZOZOO Admin"
admin.site.site_title = "ZOZOO Admin Portal"
admin.site.index_title = "Welcome to ZOZOO Administration"
