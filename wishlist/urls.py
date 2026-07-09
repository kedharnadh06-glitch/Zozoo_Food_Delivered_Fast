from django.urls import path

from . import views

app_name = "wishlist"

urlpatterns = [
    path("", views.wishlist_view, name="view"),
    path("toggle/restaurant/<int:restaurant_id>/", views.toggle_restaurant_wishlist, name="toggle-restaurant"),
    path("toggle/item/<int:item_id>/", views.toggle_menu_item_wishlist, name="toggle-item"),
]
