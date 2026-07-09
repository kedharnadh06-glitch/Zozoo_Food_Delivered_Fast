from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "orders_api"

router = DefaultRouter()
router.register("", views.OrderViewSet, basename="order")

urlpatterns = router.urls
