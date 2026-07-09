from django.urls import path

from . import views

app_name = "restaurants"

urlpatterns = [
    path("", views.restaurant_list_view, name="list"),
    path("<slug:slug>/", views.restaurant_detail_view, name="detail"),
]
