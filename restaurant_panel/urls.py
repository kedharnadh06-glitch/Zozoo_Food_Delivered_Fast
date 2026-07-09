from django.urls import path

from . import views

app_name = "panel"

urlpatterns = [
    path("", views.panel_dashboard, name="dashboard"),
    path("orders/", views.panel_orders, name="orders"),
    path("orders/<int:order_id>/status/", views.panel_order_update_status, name="order-status"),
    path("menu/", views.panel_menu, name="menu"),
    path("menu/add/", views.panel_menu_item_form, name="menu-add"),
    path("menu/<int:item_id>/edit/", views.panel_menu_item_form, name="menu-edit"),
    path("menu/<int:item_id>/delete/", views.panel_menu_item_delete, name="menu-delete"),
    path("reviews/", views.panel_reviews, name="reviews"),
    path("profile/", views.panel_profile, name="profile"),
    path("hours/", views.panel_hours, name="hours"),
    path("analytics/", views.panel_sales_analytics, name="analytics"),
]
