from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.menu.models import MenuItem
from .models import Cart, CartItem


@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, "cart/cart.html", {"cart": cart})


@login_required
def add_to_cart_view(request, item_id):
    menu_item = get_object_or_404(MenuItem, pk=item_id, is_available=True)
    cart, _ = Cart.objects.get_or_create(user=request.user)

    if cart.restaurant_id and cart.restaurant_id != menu_item.restaurant_id and cart.items.exists():
        messages.warning(request, "Your cart has items from another restaurant. Clear it to add this item.")
        return redirect("cart:view")

    cart.restaurant = menu_item.restaurant
    cart.save(update_fields=["restaurant"])
    item, created = CartItem.objects.get_or_create(cart=cart, menu_item=menu_item)
    if not created:
        item.quantity += 1
        item.save(update_fields=["quantity"])
    messages.success(request, f"{menu_item.name} added to cart.")
    return redirect(request.META.get("HTTP_REFERER", "cart:view"))


@login_required
def remove_from_cart_view(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    item.delete()
    return redirect("cart:view")


@login_required
def clear_cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart.clear()
    return redirect("cart:view")
