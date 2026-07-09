from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.models import Address
from apps.cart.models import Cart
from .models import Order
from .services import create_order_from_cart


@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    if not cart.items.exists():
        messages.info(request, "Your cart is empty.")
        return redirect("cart:view")

    addresses = request.user.addresses.all()

    if request.method == "POST":
        try:
            order = create_order_from_cart(
                user=request.user,
                delivery_address_id=request.POST.get("address_id"),
                payment_method=request.POST.get("payment_method", Order.PaymentMethod.COD),
                coupon_code=request.POST.get("coupon_code", ""),
                special_instructions=request.POST.get("special_instructions", ""),
            )
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("cart:view")
        return redirect("orders:success", order_number=order.order_number)

    return render(request, "orders/checkout.html", {"cart": cart, "addresses": addresses})


@login_required
def order_success_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, "orders/order_success.html", {"order": order})


@login_required
def my_orders_view(request):
    orders = request.user.orders.select_related("restaurant").prefetch_related("items")
    return render(request, "orders/my_orders.html", {"orders": orders})


@login_required
def track_order_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, "orders/track_order.html", {"order": order})
