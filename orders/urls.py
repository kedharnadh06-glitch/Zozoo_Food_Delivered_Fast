from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout_view, name="checkout"),
    path("success/<str:order_number>/", views.order_success_view, name="success"),
    path("my-orders/", views.my_orders_view, name="my-orders"),
    path("track/<str:order_number>/", views.track_order_view, name="track"),
]
