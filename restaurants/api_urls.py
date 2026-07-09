from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "restaurants_api"

router = DefaultRouter()
router.register("cuisines", views.CuisineViewSet, basename="cuisine")
router.register("coupons", views.CouponViewSet, basename="coupon")
router.register("", views.RestaurantViewSet, basename="restaurant")

urlpatterns = router.urls
