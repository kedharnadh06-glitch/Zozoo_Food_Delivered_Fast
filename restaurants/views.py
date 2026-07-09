from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.menu.models import Category
from .models import Cuisine, Restaurant


def restaurant_list_view(request):
    qs = Restaurant.objects.filter(is_approved=True).prefetch_related("cuisines")

    city = request.GET.get("city")
    cuisine = request.GET.get("cuisine")
    veg_only = request.GET.get("veg_only")
    sort = request.GET.get("sort")
    query = request.GET.get("q")

    if city:
        qs = qs.filter(city__iexact=city)
    if cuisine:
        qs = qs.filter(cuisines__slug=cuisine) if hasattr(Cuisine, "slug") else qs.filter(cuisines__name__iexact=cuisine)
    if veg_only:
        qs = qs.filter(is_pure_veg=True)
    if query:
        qs = qs.filter(name__icontains=query)

    sort_map = {
        "rating": "-avg_rating",
        "cost_low": "avg_cost_for_two",
        "cost_high": "-avg_cost_for_two",
        "delivery_time": "min_delivery_time",
    }
    qs = qs.order_by(sort_map.get(sort, "-is_featured"))

    paginator = Paginator(qs.distinct(), 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "cuisines": Cuisine.objects.all(),
        "categories": Category.objects.filter(is_active=True),
        "current_query": query or "",
    }
    return render(request, "restaurants/restaurant_list.html", context)


def restaurant_detail_view(request, slug):
    restaurant = get_object_or_404(Restaurant.objects.prefetch_related("menu_items", "cuisines"), slug=slug, is_approved=True)
    menu_items = restaurant.menu_items.filter(is_available=True).select_related("category")
    categories = Category.objects.filter(menu_items__restaurant=restaurant).distinct()
    context = {"restaurant": restaurant, "menu_items": menu_items, "categories": categories}
    return render(request, "restaurants/restaurant_detail.html", context)
