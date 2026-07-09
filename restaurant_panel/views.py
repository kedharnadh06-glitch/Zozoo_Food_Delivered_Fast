from datetime import timedelta

from django.contrib import messages
from django.db.models import Avg, Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.menu.models import MenuItem
from apps.orders.models import Order
from apps.orders.services import update_order_status
from apps.restaurants.models import Restaurant, RestaurantHour
from apps.reviews.models import Review
from .forms import MenuItemForm, RestaurantHourForm, RestaurantProfileForm
from .permissions import restaurant_owner_required


def _get_restaurant_for(user):
    """A restaurant owner may eventually own multiple restaurants; panel operates on the first."""
    return Restaurant.objects.filter(owner=user).first()


@restaurant_owner_required
def panel_dashboard(request):
    restaurant = _get_restaurant_for(request.user)
    if not restaurant:
        messages.info(request, "Create your restaurant profile to get started.")
        return redirect("panel:profile")

    since_30d = timezone.now() - timedelta(days=30)
    orders = Order.objects.filter(restaurant=restaurant)
    recent_orders = orders.filter(placed_at__gte=since_30d)

    stats = {
        "total_orders": orders.count(),
        "orders_30d": recent_orders.count(),
        "revenue_30d": recent_orders.filter(is_paid=True).aggregate(total=Sum("total"))["total"] or 0,
        "avg_rating": restaurant.avg_rating,
        "total_menu_items": restaurant.menu_items.count(),
        "pending_orders": orders.filter(status__in=["placed", "confirmed", "preparing"]).count(),
    }

    # Simple daily revenue series for the last 7 days (for a bar/line chart)
    daily_revenue = []
    for i in range(6, -1, -1):
        day = (timezone.now() - timedelta(days=i)).date()
        total = orders.filter(placed_at__date=day, is_paid=True).aggregate(total=Sum("total"))["total"] or 0
        daily_revenue.append({"day": day.strftime("%a"), "total": float(total)})

    context = {
        "restaurant": restaurant,
        "stats": stats,
        "daily_revenue": daily_revenue,
        "recent_orders": orders.select_related("user")[:10],
    }
    return render(request, "restaurant_panel/dashboard.html", context)


@restaurant_owner_required
def panel_orders(request):
    restaurant = _get_restaurant_for(request.user)
    status_filter = request.GET.get("status")
    orders = Order.objects.filter(restaurant=restaurant).select_related("user").prefetch_related("items")
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, "restaurant_panel/orders.html", {
        "orders": orders, "statuses": Order.Status.choices, "status_filter": status_filter,
    })


@restaurant_owner_required
def panel_order_update_status(request, order_id):
    restaurant = _get_restaurant_for(request.user)
    order = get_object_or_404(Order, pk=order_id, restaurant=restaurant)
    if request.method == "POST":
        update_order_status(order, request.POST.get("status"), note="Updated by restaurant.")
        messages.success(request, f"Order {order.order_number} updated.")
    return redirect("panel:orders")


@restaurant_owner_required
def panel_menu(request):
    restaurant = _get_restaurant_for(request.user)
    items = restaurant.menu_items.select_related("category") if restaurant else []
    return render(request, "restaurant_panel/menu.html", {"items": items, "restaurant": restaurant})


@restaurant_owner_required
def panel_menu_item_form(request, item_id=None):
    restaurant = _get_restaurant_for(request.user)
    item = get_object_or_404(MenuItem, pk=item_id, restaurant=restaurant) if item_id else None
    form = MenuItemForm(request.POST or None, request.FILES or None, instance=item, restaurant=restaurant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Menu item saved.")
        return redirect("panel:menu")
    return render(request, "restaurant_panel/menu_item_form.html", {"form": form, "item": item})


@restaurant_owner_required
def panel_menu_item_delete(request, item_id):
    restaurant = _get_restaurant_for(request.user)
    item = get_object_or_404(MenuItem, pk=item_id, restaurant=restaurant)
    item.delete()
    messages.success(request, "Menu item deleted.")
    return redirect("panel:menu")


@restaurant_owner_required
def panel_reviews(request):
    restaurant = _get_restaurant_for(request.user)
    reviews = Review.objects.filter(restaurant=restaurant).select_related("user")
    return render(request, "restaurant_panel/reviews.html", {"reviews": reviews})


@restaurant_owner_required
def panel_profile(request):
    restaurant = _get_restaurant_for(request.user)
    form = RestaurantProfileForm(request.POST or None, request.FILES or None, instance=restaurant)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.owner = request.user
        obj.save()
        form.save_m2m()
        messages.success(request, "Restaurant profile saved.")
        return redirect("panel:dashboard")
    return render(request, "restaurant_panel/profile.html", {"form": form, "restaurant": restaurant})


@restaurant_owner_required
def panel_hours(request):
    restaurant = _get_restaurant_for(request.user)
    hours = restaurant.hours.all() if restaurant else []
    form = RestaurantHourForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        hour = form.save(commit=False)
        hour.restaurant = restaurant
        hour.save()
        messages.success(request, "Opening hours updated.")
        return redirect("panel:hours")
    return render(request, "restaurant_panel/hours.html", {"hours": hours, "form": form})


@restaurant_owner_required
def panel_sales_analytics(request):
    restaurant = _get_restaurant_for(request.user)
    top_items = (
        MenuItem.objects.filter(restaurant=restaurant)
        .order_by("-total_orders")[:10]
    )
    return render(request, "restaurant_panel/sales_analytics.html", {"top_items": top_items, "restaurant": restaurant})
