from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.menu.models import MenuItem
from apps.restaurants.models import Restaurant
from .models import WishlistItem


@login_required
def wishlist_view(request):
    items = WishlistItem.objects.filter(user=request.user).select_related("restaurant", "menu_item")
    return render(request, "wishlist/wishlist.html", {"items": items})


@login_required
def toggle_restaurant_wishlist(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
    obj, created = WishlistItem.objects.get_or_create(user=request.user, restaurant=restaurant)
    if not created:
        obj.delete()
    return redirect(request.META.get("HTTP_REFERER", "wishlist:view"))


@login_required
def toggle_menu_item_wishlist(request, item_id):
    menu_item = get_object_or_404(MenuItem, pk=item_id)
    obj, created = WishlistItem.objects.get_or_create(user=request.user, menu_item=menu_item)
    if not created:
        obj.delete()
    return redirect(request.META.get("HTTP_REFERER", "wishlist:view"))
