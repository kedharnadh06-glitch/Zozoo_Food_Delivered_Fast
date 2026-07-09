from django.conf import settings
from django.db import models

from apps.menu.models import MenuItem
from apps.restaurants.models import Restaurant


class WishlistItem(models.Model):
    """A saved favorite — either a restaurant or a specific dish (exactly one must be set)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="wishlist_items", on_delete=models.CASCADE)
    restaurant = models.ForeignKey(Restaurant, null=True, blank=True, on_delete=models.CASCADE, related_name="wishlisted_by")
    menu_item = models.ForeignKey(MenuItem, null=True, blank=True, on_delete=models.CASCADE, related_name="wishlisted_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "restaurant"], name="unique_user_restaurant_wishlist"),
            models.UniqueConstraint(fields=["user", "menu_item"], name="unique_user_menuitem_wishlist"),
            models.CheckConstraint(
                check=(
                    models.Q(restaurant__isnull=False, menu_item__isnull=True)
                    | models.Q(restaurant__isnull=True, menu_item__isnull=False)
                ),
                name="wishlist_exactly_one_target",
            ),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        target = self.restaurant or self.menu_item
        return f"{self.user.username} ♥ {target}"
