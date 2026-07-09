from django.contrib import admin

from .models import Category, ComboMeal, MenuItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "category", "price", "discount_price", "food_type", "is_available", "stock_quantity")
    list_filter = ("food_type", "is_available", "is_bestseller", "category")
    search_fields = ("name", "restaurant__name")
    list_editable = ("price", "is_available", "stock_quantity")


@admin.register(ComboMeal)
class ComboMealAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "combo_price", "is_active")
    filter_horizontal = ("items",)
