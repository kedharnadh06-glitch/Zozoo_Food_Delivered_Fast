from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Category(models.TextChoices):
        ORDER = "order", "Order Update"
        PROMO = "promo", "Offer / Promotion"
        SYSTEM = "system", "System"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="notifications", on_delete=models.CASCADE)
    category = models.CharField(max_length=10, choices=Category.choices, default=Category.SYSTEM)
    title = models.CharField(max_length=150)
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True, help_text="Optional relative URL to link to")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.title}"


def notify(user, title, message, category=Notification.Category.SYSTEM, link=""):
    """Convenience helper — call from anywhere (e.g. order status change signal) to push a notification."""
    return Notification.objects.create(user=user, title=title, message=message, category=category, link=link)
