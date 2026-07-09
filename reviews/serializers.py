from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Review
        fields = (
            "id", "user", "username", "order", "restaurant", "menu_item",
            "rating", "comment", "image", "is_approved", "created_at",
        )
        read_only_fields = ("user", "is_approved")

    def validate_order(self, order):
        request = self.context["request"]
        if order.user_id != request.user.id:
            raise serializers.ValidationError("You can only review your own orders.")
        if order.status != order.Status.DELIVERED:
            raise serializers.ValidationError("You can only review delivered orders.")
        return order
