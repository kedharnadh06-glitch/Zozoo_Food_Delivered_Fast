from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Coupon, Cuisine, Restaurant
from .serializers import (
    CouponSerializer,
    CuisineSerializer,
    RestaurantDetailSerializer,
    RestaurantListSerializer,
)


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner_id == request.user.id


class CuisineViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Cuisine.objects.all()
    serializer_class = CuisineSerializer
    permission_classes = [permissions.AllowAny]


class RestaurantViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for restaurants.
    list: GET /api/v1/restaurants/  (supports ?city=&is_pure_veg=&cuisines=&search=&ordering=)
    retrieve: GET /api/v1/restaurants/{slug}/
    """

    queryset = Restaurant.objects.filter(is_approved=True).prefetch_related("cuisines")
    lookup_field = "slug"
    permission_classes = [IsOwnerOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["city", "is_pure_veg", "is_open", "cuisines"]
    search_fields = ["name", "city", "description"]
    ordering_fields = ["avg_rating", "avg_cost_for_two", "created_at"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return RestaurantDetailSerializer
        return RestaurantListSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["get"])
    def featured(self, request):
        qs = self.get_queryset().filter(is_featured=True)[:10]
        return Response(RestaurantListSerializer(qs, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"])
    def top_rated(self, request):
        qs = self.get_queryset().order_by("-avg_rating")[:10]
        return Response(RestaurantListSerializer(qs, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"])
    def nearby(self, request):
        """Simple bounding-box style 'nearby' filter using lat/lng + radius (km, approx)."""
        lat = request.query_params.get("lat")
        lng = request.query_params.get("lng")
        if not lat or not lng:
            return Response({"detail": "lat and lng query params are required."}, status=400)
        lat, lng = float(lat), float(lng)
        delta = 0.09  # ~10km
        qs = self.get_queryset().filter(
            latitude__range=(lat - delta, lat + delta),
            longitude__range=(lng - delta, lng + delta),
        )
        return Response(RestaurantListSerializer(qs, many=True, context={"request": request}).data)


class CouponViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Coupon.objects.filter(is_active=True)
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]
