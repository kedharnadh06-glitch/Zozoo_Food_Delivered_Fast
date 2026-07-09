from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.menu.models import MenuItem
from apps.restaurants.models import Restaurant


class Cart(models.Model):
    """One active cart per user, tied to a single restaurant (like Swiggy/Zomato)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="cart", on_delete=models.CASCADE)
    restaurant = models.ForeignKey(Restaurant, null=True, blank=True, on_delete=models.SET_NULL)
    coupon_code = models.CharField(max_length=30, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart({self.user.username})"

    @property
    def subtotal(self) -> Decimal:
        return sum((item.line_total for item in self.items.all()), Decimal("0.00"))

    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    def clear(self):
        self.items.all().delete()
        self.restaurant = None
        self.coupon_code = ""
        self.save(update_fields=["restaurant", "coupon_code"])


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    special_instructions = models.CharField(max_length=255, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("cart", "menu_item")

    @property
    def line_total(self) -> Decimal:
        return self.menu_item.effective_price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name}"
