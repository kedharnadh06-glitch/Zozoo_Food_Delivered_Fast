from rest_framework import serializers

from .models import Order, OrderItem, OrderStatusHistory


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "menu_item", "item_name", "unit_price", "quantity", "special_instructions", "line_total")


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = ("status", "note", "changed_at")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "order_number", "restaurant", "restaurant_name", "delivery_address",
            "status", "payment_method", "is_paid", "subtotal", "delivery_fee",
            "platform_fee", "discount", "tax", "total", "coupon_code",
            "special_instructions", "placed_at", "estimated_delivery_at",
            "delivered_at", "items", "status_history",
        )
        read_only_fields = (
            "order_number", "subtotal", "delivery_fee", "platform_fee",
            "tax", "total", "is_paid", "status",
        )


class CreateOrderSerializer(serializers.Serializer):
    delivery_address_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=Order.PaymentMethod.choices)
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    special_instructions = serializers.CharField(required=False, allow_blank=True, max_length=255)
