from django.contrib import admin

from .models import Coupon, Cuisine, Restaurant, RestaurantHour


class RestaurantHourInline(admin.TabularInline):
    model = RestaurantHour
    extra = 1


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "city", "avg_rating", "is_open", "is_featured", "is_approved")
    list_filter = ("city", "is_open", "is_featured", "is_approved", "is_pure_veg")
    search_fields = ("name", "city", "owner__username")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [RestaurantHourInline]
    actions = ["approve_restaurants", "feature_restaurants"]

    @admin.action(description="Approve selected restaurants")
    def approve_restaurants(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Mark as featured")
    def feature_restaurants(self, request, queryset):
        queryset.update(is_featured=True)


@admin.register(Cuisine)
class CuisineAdmin(admin.ModelAdmin):
    list_display = ("name", "icon")
    search_fields = ("name",)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "restaurant", "discount_percent", "flat_discount", "is_active", "times_used", "usage_limit")
    list_filter = ("is_active",)
    search_fields = ("code",)
