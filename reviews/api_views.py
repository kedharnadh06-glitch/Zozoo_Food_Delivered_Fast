from rest_framework import permissions, viewsets

from .models import Review
from .serializers import ReviewSerializer


class IsReviewOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.user_id == request.user.id


class ReviewViewSet(viewsets.ModelViewSet):
    """
    list: GET /api/v1/reviews/?restaurant=&menu_item=
    create: POST /api/v1/reviews/
    """
    queryset = Review.objects.filter(is_approved=True).select_related("user", "restaurant", "menu_item")
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsReviewOwnerOrReadOnly]
    filterset_fields = ["restaurant", "menu_item", "rating"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
