"""Business logic for turning a cart into an order — kept out of views for testability."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import Address
from apps.cart.models import Cart
from apps.restaurants.models import Coupon

from .models import Order, OrderItem, OrderStatusHistory

DELIVERY_FEE = Decimal("30.00")
PLATFORM_FEE = Decimal("5.00")
TAX_RATE = Decimal("0.05")  # 5% GST-style tax on subtotal


def apply_coupon(subtotal: Decimal, coupon_code: str, restaurant_id: int) -> Decimal:
    if not coupon_code:
        return Decimal("0.00")
    coupon = Coupon.objects.filter(code__iexact=coupon_code, is_active=True).first()
    if not coupon:
        return Decimal("0.00")
    if coupon.restaurant_id and coupon.restaurant_id != restaurant_id:
        return Decimal("0.00")
    if subtotal < coupon.min_order_value:
        return Decimal("0.00")
    if coupon.times_used >= coupon.usage_limit:
        return Decimal("0.00")

    discount = subtotal * (coupon.discount_percent / Decimal("100")) if coupon.discount_percent else Decimal("0.00")
    discount += coupon.flat_discount
    if coupon.max_discount:
        discount = min(discount, coupon.max_discount)

    coupon.times_used += 1
    coupon.save(update_fields=["times_used"])
    return discount


@transaction.atomic
def create_order_from_cart(user, delivery_address_id: int, payment_method: str,
                            coupon_code: str = "", special_instructions: str = "") -> Order:
    cart = get_object_or_404(Cart.objects.select_for_update(), user=user)
    if not cart.items.exists():
        raise ValueError("Cannot place an order with an empty cart.")

    address = get_object_or_404(Address, pk=delivery_address_id, user=user)
    subtotal = cart.subtotal
    discount = apply_coupon(subtotal, coupon_code, cart.restaurant_id)
    tax = (subtotal - discount) * TAX_RATE
    total = subtotal - discount + tax + DELIVERY_FEE + PLATFORM_FEE

    order = Order.objects.create(
        user=user,
        restaurant=cart.restaurant,
        delivery_address=address,
        status=Order.Status.PLACED,
        payment_method=payment_method,
        is_paid=(payment_method != Order.PaymentMethod.COD),
        subtotal=subtotal,
        delivery_fee=DELIVERY_FEE,
        platform_fee=PLATFORM_FEE,
        discount=discount,
        tax=tax,
        total=total,
        coupon_code=coupon_code,
        special_instructions=special_instructions,
        estimated_delivery_at=timezone.now() + timedelta(minutes=cart.restaurant.max_delivery_time),
    )

    for cart_item in cart.items.select_related("menu_item"):
        OrderItem.objects.create(
            order=order,
            menu_item=cart_item.menu_item,
            item_name=cart_item.menu_item.name,
            unit_price=cart_item.menu_item.effective_price,
            quantity=cart_item.quantity,
            special_instructions=cart_item.special_instructions,
        )
        cart_item.menu_item.total_orders += cart_item.quantity
        cart_item.menu_item.save(update_fields=["total_orders"])

    OrderStatusHistory.objects.create(order=order, status=Order.Status.PLACED, note="Order placed by customer.")
    cart.clear()

    from apps.notifications.models import Notification, notify
    notify(
        user,
        title=f"Order {order.order_number} placed!",
        message=f"Your order from {order.restaurant.name} has been placed successfully.",
        category=Notification.Category.ORDER,
        link=f"/orders/track/{order.order_number}/",
    )
    return order


@transaction.atomic
def update_order_status(order: Order, new_status: str, note: str = "") -> Order:
    order.status = new_status
    if new_status == Order.Status.DELIVERED:
        order.delivered_at = timezone.now()
        order.save(update_fields=["status", "delivered_at"])
    else:
        order.save(update_fields=["status"])
    OrderStatusHistory.objects.create(order=order, status=new_status, note=note)

    from apps.notifications.models import Notification, notify
    status_label = dict(Order.Status.choices).get(new_status, new_status)
    notify(
        order.user,
        title=f"Order {order.order_number} — {status_label}",
        message=note or f"Your order is now: {status_label}.",
        category=Notification.Category.ORDER,
        link=f"/orders/track/{order.order_number}/",
    )
    return order
