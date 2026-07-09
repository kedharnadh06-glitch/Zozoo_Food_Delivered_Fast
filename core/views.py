from django.db.models import Count, Sum
from django.shortcuts import render

from apps.menu.models import Category, MenuItem
from apps.restaurants.models import Restaurant


def home_view(request):
    context = {
        "featured_restaurants": Restaurant.objects.filter(is_approved=True, is_featured=True)[:8],
        "top_rated_restaurants": Restaurant.objects.filter(is_approved=True).order_by("-avg_rating")[:8],
        "categories": Category.objects.filter(is_active=True)[:12],
        "trending_items": MenuItem.objects.filter(is_available=True).order_by("-total_orders")[:8],
        "recommended_items": MenuItem.objects.filter(is_available=True, is_recommended=True)[:8],
    }
    return render(request, "core/home.html", context)


def about_view(request):
    return render(request, "core/about.html")


def contact_view(request):
    return render(request, "core/contact.html")


def faq_view(request):
    return render(request, "core/faq.html")


def privacy_policy_view(request):
    return render(request, "core/privacy_policy.html")


def terms_view(request):
    return render(request, "core/terms.html")


def search_view(request):
    query = request.GET.get("q", "")
    restaurants = Restaurant.objects.filter(is_approved=True, name__icontains=query) if query else []
    menu_items = MenuItem.objects.filter(is_available=True, name__icontains=query) if query else []
    return render(request, "core/search_results.html", {
        "query": query, "restaurants": restaurants, "menu_items": menu_items,
    })
