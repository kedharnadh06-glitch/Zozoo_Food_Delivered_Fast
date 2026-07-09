from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Address, OTP, User


@admin.register(User)
class ZozooUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "phone", "phone_verified", "email_verified", "is_active", "created_at")
    list_filter = ("role", "is_active", "phone_verified", "email_verified")
    search_fields = ("username", "email", "phone")
    fieldsets = UserAdmin.fieldsets + (
        ("ZOZOO Profile", {"fields": ("role", "phone", "phone_verified", "email_verified", "avatar", "referral_code", "referred_by", "wallet_balance")}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "label", "city", "pincode", "is_default")
    list_filter = ("label", "city", "is_default")
    search_fields = ("user__username", "full_address", "pincode")


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ("user", "purpose", "is_used", "created_at", "expires_at")
    list_filter = ("purpose", "is_used")
