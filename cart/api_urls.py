from django.urls import path

from . import api_views as views

app_name = "cart_api"

urlpatterns = [
    path("", views.CartView.as_view(), name="cart"),
    path("add/", views.AddToCartView.as_view(), name="add"),
    path("items/<int:pk>/", views.UpdateCartItemView.as_view(), name="item-detail"),
]
