from rest_framework import permissions, viewsets

from .models import WishlistItem
from .serializers import WishlistItemSerializer


class WishlistViewSet(viewsets.ModelViewSet):
    """
    list: GET /api/v1/wishlist/ — current user's saved restaurants & dishes
    create: POST /api/v1/wishlist/ — {"restaurant": id} or {"menu_item": id}
    destroy: DELETE /api/v1/wishlist/{id}/
    """
    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WishlistItem.objects.filter(user=self.request.user).select_related("restaurant", "menu_item")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
