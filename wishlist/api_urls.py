from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "wishlist_api"

router = DefaultRouter()
router.register("", views.WishlistViewSet, basename="wishlist")

urlpatterns = router.urls
