from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.menu.models import MenuItem
from .models import Cart, CartItem
from .serializers import AddToCartSerializer, CartSerializer


class CartView(APIView):
    """GET /api/v1/cart/ — view the current user's cart."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart).data)

    def delete(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.clear()
        return Response({"detail": "Cart cleared."}, status=status.HTTP_200_OK)


class AddToCartView(APIView):
    """POST /api/v1/cart/add/ — add an item; enforces single-restaurant-per-cart rule."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        menu_item = get_object_or_404(MenuItem, pk=data["menu_item_id"], is_available=True)
        cart, _ = Cart.objects.get_or_create(user=request.user)

        if cart.restaurant_id and cart.restaurant_id != menu_item.restaurant_id and cart.items.exists():
            return Response(
                {"detail": "Your cart has items from another restaurant. Clear it first.",
                 "code": "different_restaurant"},
                status=status.HTTP_409_CONFLICT,
            )

        cart.restaurant = menu_item.restaurant
        cart.save(update_fields=["restaurant"])

        item, created = CartItem.objects.get_or_create(
            cart=cart, menu_item=menu_item,
            defaults={"quantity": data["quantity"], "special_instructions": data.get("special_instructions", "")},
        )
        if not created:
            item.quantity += data["quantity"]
            item.save(update_fields=["quantity"])

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class UpdateCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
        quantity = int(request.data.get("quantity", item.quantity))
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save(update_fields=["quantity"])
        cart = Cart.objects.get(user=request.user)
        return Response(CartSerializer(cart).data)

    def delete(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
        item.delete()
        cart = Cart.objects.get(user=request.user)
        return Response(CartSerializer(cart).data)
