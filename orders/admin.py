from django.contrib import admin

from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("menu_item", "item_name", "unit_price", "quantity")


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ("status", "note", "changed_at")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "user", "restaurant", "status", "payment_method", "is_paid", "total", "placed_at")
    list_filter = ("status", "payment_method", "is_paid")
    search_fields = ("order_number", "user__username", "restaurant__name")
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    readonly_fields = ("order_number", "subtotal", "total", "placed_at")
