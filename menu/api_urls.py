from rest_framework.routers import DefaultRouter

from . import api_views as views

app_name = "menu_api"

router = DefaultRouter()
router.register("categories", views.CategoryViewSet, basename="category")
router.register("combos", views.ComboMealViewSet, basename="combo")
router.register("items", views.MenuItemViewSet, basename="menuitem")

urlpatterns = router.urls
