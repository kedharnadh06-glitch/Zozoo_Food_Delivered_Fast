from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets

from .models import Category, ComboMeal, MenuItem
from .serializers import CategorySerializer, ComboMealSerializer, MenuItemSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class MenuItemViewSet(viewsets.ModelViewSet):
    """
    list: GET /api/v1/menu/items/?restaurant=&category=&food_type=&search=&ordering=
    """
    queryset = MenuItem.objects.select_related("restaurant", "category")
    serializer_class = MenuItemSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["restaurant", "category", "food_type", "is_available", "is_bestseller"]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "avg_rating", "total_orders"]


class ComboMealViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ComboMeal.objects.filter(is_active=True).prefetch_related("items")
    serializer_class = ComboMealSerializer
    permission_classes = [permissions.AllowAny]
