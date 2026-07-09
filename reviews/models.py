from django.conf import settings
from django.db import models

from apps.menu.models import MenuItem
from apps.orders.models import Order
from apps.restaurants.models import Restaurant


class Review(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE)
    order = models.ForeignKey(Order, related_name="reviews", on_delete=models.CASCADE)
    restaurant = models.ForeignKey(Restaurant, related_name="reviews", on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, related_name="reviews", on_delete=models.CASCADE, null=True, blank=True)

    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    image = models.ImageField(upload_to="reviews/", blank=True, null=True)

    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "order", "menu_item")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rating}★ - {self.restaurant.name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self._recalculate_restaurant_rating()
        if self.menu_item:
            self._recalculate_menu_item_rating()

    def _recalculate_restaurant_rating(self):
        agg = Review.objects.filter(restaurant=self.restaurant, is_approved=True).aggregate(
            avg=models.Avg("rating"), count=models.Count("id")
        )
        self.restaurant.avg_rating = round(agg["avg"] or 0, 2)
        self.restaurant.total_ratings = agg["count"] or 0
        self.restaurant.save(update_fields=["avg_rating", "total_ratings"])

    def _recalculate_menu_item_rating(self):
        agg = Review.objects.filter(menu_item=self.menu_item, is_approved=True).aggregate(
            avg=models.Avg("rating"), count=models.Count("id")
        )
        self.menu_item.avg_rating = round(agg["avg"] or 0, 2)
        self.menu_item.total_ratings = agg["count"] or 0
        self.menu_item.save(update_fields=["avg_rating", "total_ratings"])
