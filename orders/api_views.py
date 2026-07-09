from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Order
from .serializers import CreateOrderSerializer, OrderSerializer
from .services import create_order_from_cart, update_order_status


class OrderViewSet(viewsets.ModelViewSet):
    """
    list: GET /api/v1/orders/ — current user's orders
    retrieve: GET /api/v1/orders/{id}/
    create: POST /api/v1/orders/ — checkout from cart
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        if user.role == "restaurant":
            return Order.objects.filter(restaurant__owner=user).select_related("restaurant").prefetch_related("items")
        return Order.objects.filter(user=user).select_related("restaurant").prefetch_related("items")

    def create(self, request, *args, **kwargs):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = create_order_from_cart(request.user, **serializer.validated_data)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"])
    def update_status(self, request, pk=None):
        """Restaurant/rider updates order status, e.g. {"status": "preparing"}."""
        order = self.get_object()
        new_status = request.data.get("status")
        if new_status not in dict(Order.Status.choices):
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        order = update_order_status(order, new_status, note=request.data.get("note", ""))
        return Response(OrderSerializer(order).data)

    @action(detail=False, methods=["get"])
    def active(self, request):
        active_statuses = ["placed", "confirmed", "preparing", "out_for_delivery"]
        qs = self.get_queryset().filter(status__in=active_statuses)
        return Response(OrderSerializer(qs, many=True).data)
