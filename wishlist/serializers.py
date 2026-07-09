from rest_framework import serializers

from apps.menu.serializers import MenuItemSerializer
from apps.restaurants.serializers import RestaurantListSerializer
from .models import WishlistItem


class WishlistItemSerializer(serializers.ModelSerializer):
    restaurant_detail = RestaurantListSerializer(source="restaurant", read_only=True)
    menu_item_detail = MenuItemSerializer(source="menu_item", read_only=True)

    class Meta:
        model = WishlistItem
        fields = ("id", "restaurant", "restaurant_detail", "menu_item", "menu_item_detail", "created_at")
        read_only_fields = ("user",)

    def validate(self, attrs):
        if bool(attrs.get("restaurant")) == bool(attrs.get("menu_item")):
            raise serializers.ValidationError("Provide exactly one of restaurant or menu_item.")
        return attrs
