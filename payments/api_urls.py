from django.urls import path

from . import api_views as views

app_name = "payments_api"

urlpatterns = [
    path("initiate/", views.InitiatePaymentView.as_view(), name="initiate"),
    path("razorpay/verify/", views.VerifyRazorpayPaymentView.as_view(), name="razorpay-verify"),
]
