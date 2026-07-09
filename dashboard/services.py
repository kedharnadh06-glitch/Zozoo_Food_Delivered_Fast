"""Aggregation queries powering the ZOZOO admin analytics dashboard."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.menu.models import MenuItem
from apps.orders.models import Order
from apps.restaurants.models import Restaurant

User = get_user_model()


def get_summary_stats():
    since_30d = timezone.now() - timedelta(days=30)
    paid_orders = Order.objects.filter(is_paid=True)
    return {
        "total_revenue": paid_orders.aggregate(t=Sum("total"))["t"] or 0,
        "revenue_30d": paid_orders.filter(placed_at__gte=since_30d).aggregate(t=Sum("total"))["t"] or 0,
        "total_orders": Order.objects.count(),
        "orders_30d": Order.objects.filter(placed_at__gte=since_30d).count(),
        "total_customers": User.objects.filter(role=User.Role.CUSTOMER).count(),
        "total_restaurants": Restaurant.objects.count(),
        "pending_approvals": Restaurant.objects.filter(is_approved=False).count(),
        "active_riders": User.objects.filter(role=User.Role.RIDER).count(),
    }


def get_revenue_series(days=14):
    since = (timezone.now() - timedelta(days=days)).date()
    qs = (
        Order.objects.filter(is_paid=True, placed_at__date__gte=since)
        .annotate(day=TruncDate("placed_at"))
        .values("day")
        .annotate(total=Sum("total"), orders=Count("id"))
        .order_by("day")
    )
    return list(qs)


def get_order_status_breakdown():
    return list(Order.objects.values("status").annotate(count=Count("id")).order_by("-count"))


def get_top_restaurants(limit=10):
    return (
        Restaurant.objects.annotate(order_count=Count("orders"), revenue=Sum("orders__total"))
        .order_by("-revenue")[:limit]
    )


def get_top_menu_items(limit=10):
    return MenuItem.objects.order_by("-total_orders")[:limit]


def get_recent_orders(limit=20):
    return Order.objects.select_related("user", "restaurant").order_by("-placed_at")[:limit]
