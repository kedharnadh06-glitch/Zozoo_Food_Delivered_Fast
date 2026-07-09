from rest_framework import serializers

from .models import Category, ComboMeal, MenuItem


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    effective_price = serializers.DecimalField(max_digits=8, decimal_places=2, read_only=True)

    class Meta:
        model = MenuItem
        fields = (
            "id", "restaurant", "restaurant_name", "category", "category_name",
            "name", "description", "image", "price", "discount_price", "effective_price",
            "food_type", "is_available", "is_bestseller", "is_recommended",
            "stock_quantity", "prep_time_minutes", "calories", "avg_rating",
            "total_ratings", "total_orders",
        )


class ComboMealSerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)

    class Meta:
        model = ComboMeal
        fields = "__all__"
