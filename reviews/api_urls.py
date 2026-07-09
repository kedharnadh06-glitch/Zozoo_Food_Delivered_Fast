from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "reviews_api"

router = DefaultRouter()
router.register("", views.ReviewViewSet, basename="review")

urlpatterns = router.urls
