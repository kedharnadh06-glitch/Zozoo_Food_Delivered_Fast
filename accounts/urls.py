from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.ZozooLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),
    path("addresses/", views.address_list_view, name="address-list"),
    path("addresses/add/", views.address_create_view, name="address-create"),
]
