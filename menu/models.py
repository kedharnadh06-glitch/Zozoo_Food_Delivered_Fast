from django.db import models

from apps.restaurants.models import Restaurant


class Category(models.Model):
    """Global food categories, e.g. Pizza, Biryani, Chinese, Desserts."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    class FoodType(models.TextChoices):
        VEG = "veg", "Veg"
        NON_VEG = "non_veg", "Non-Veg"
        EGG = "egg", "Contains Egg"

    restaurant = models.ForeignKey(Restaurant, related_name="menu_items", on_delete=models.CASCADE)
    category = models.ForeignKey(Category, related_name="menu_items", on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="menu/", blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    food_type = models.CharField(max_length=10, choices=FoodType.choices, default=FoodType.VEG)

    is_available = models.BooleanField(default=True)
    is_bestseller = models.BooleanField(default=False)
    is_recommended = models.BooleanField(default=False)
    stock_quantity = models.PositiveIntegerField(default=999, help_text="For inventory tracking")

    prep_time_minutes = models.PositiveIntegerField(default=15)
    calories = models.PositiveIntegerField(null=True, blank=True)

    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_ratings = models.PositiveIntegerField(default=0)
    total_orders = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_bestseller", "-total_orders"]
        indexes = [models.Index(fields=["restaurant", "is_available"])]

    def __str__(self):
        return f"{self.name} ({self.restaurant.name})"

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def is_in_stock(self):
        return self.is_available and self.stock_quantity > 0


class ComboMeal(models.Model):
    restaurant = models.ForeignKey(Restaurant, related_name="combos", on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    items = models.ManyToManyField(MenuItem, related_name="combos")
    combo_price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="combos/", blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
