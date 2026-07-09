from django.contrib.sitemaps import Sitemap

from apps.restaurants.models import Restaurant


class RestaurantSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.8

    def items(self):
        return Restaurant.objects.filter(is_approved=True)

    def location(self, obj):
        return f"/restaurants/{obj.slug}/"
