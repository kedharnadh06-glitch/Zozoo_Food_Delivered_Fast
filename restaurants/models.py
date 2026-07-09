from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Cuisine(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Bootstrap icon class, e.g. bi-egg-fried")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="restaurants", on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    description = models.TextField(blank=True)
    cuisines = models.ManyToManyField(Cuisine, related_name="restaurants", blank=True)
    logo = models.ImageField(upload_to="restaurants/logos/", blank=True, null=True)
    cover_image = models.ImageField(upload_to="restaurants/covers/", blank=True, null=True)

    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    avg_cost_for_two = models.PositiveIntegerField(default=300)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_ratings = models.PositiveIntegerField(default=0)

    is_pure_veg = models.BooleanField(default=False)
    is_open = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False, help_text="Approved by ZOZOO admin")

    opening_time = models.TimeField(default="09:00")
    closing_time = models.TimeField(default="23:00")

    min_delivery_time = models.PositiveIntegerField(default=25, help_text="minutes")
    max_delivery_time = models.PositiveIntegerField(default=40, help_text="minutes")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_featured", "-avg_rating"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Restaurant.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)


class RestaurantHour(models.Model):
    """Per-day opening hours, allowing overrides of the default opening/closing time."""

    DAYS = [(i, d) for i, d in enumerate(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    )]

    restaurant = models.ForeignKey(Restaurant, related_name="hours", on_delete=models.CASCADE)
    day = models.PositiveSmallIntegerField(choices=DAYS)
    open_time = models.TimeField()
    close_time = models.TimeField()
    is_closed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("restaurant", "day")
        ordering = ["day"]

    def __str__(self):
        return f"{self.restaurant.name} - {self.get_day_display()}"


class Coupon(models.Model):
    code = models.CharField(max_length=30, unique=True)
    restaurant = models.ForeignKey(
        Restaurant, related_name="coupons", on_delete=models.CASCADE, null=True, blank=True,
        help_text="Leave blank for a platform-wide coupon",
    )
    description = models.CharField(max_length=255, blank=True)
    discount_percent = models.PositiveIntegerField(default=0)
    flat_discount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    min_order_value = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(default=100)
    times_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code
