from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "notifications_api"

router = DefaultRouter()
router.register("", views.NotificationViewSet, basename="notification")

urlpatterns = router.urls
