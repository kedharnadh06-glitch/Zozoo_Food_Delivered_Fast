from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "user", "gateway", "status", "amount", "created_at")
    list_filter = ("gateway", "status")
    search_fields = ("order__order_number", "gateway_payment_id")
