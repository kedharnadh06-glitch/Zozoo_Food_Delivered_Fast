from rest_framework import serializers

from .models import Coupon, Cuisine, Restaurant, RestaurantHour


class CuisineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cuisine
        fields = "__all__"


class RestaurantHourSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantHour
        fields = "__all__"
        read_only_fields = ("restaurant",)


class RestaurantListSerializer(serializers.ModelSerializer):
    cuisines = CuisineSerializer(many=True, read_only=True)

    class Meta:
        model = Restaurant
        fields = (
            "id", "name", "slug", "logo", "cover_image", "cuisines", "city",
            "avg_cost_for_two", "avg_rating", "total_ratings", "is_pure_veg",
            "is_open", "is_featured", "min_delivery_time", "max_delivery_time",
        )


class RestaurantDetailSerializer(RestaurantListSerializer):
    hours = RestaurantHourSerializer(many=True, read_only=True)

    class Meta(RestaurantListSerializer.Meta):
        fields = RestaurantListSerializer.Meta.fields + (
            "description", "address", "pincode", "latitude", "longitude",
            "opening_time", "closing_time", "hours", "created_at",
        )


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = "__all__"
