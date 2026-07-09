from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from .forms import AddressForm, RegisterForm, ZozooLoginForm
from .models import Address


def register_view(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to ZOZOO, {user.username}!")
        return redirect("core:home")
    return render(request, "accounts/register.html", {"form": form})


class ZozooLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = ZozooLoginForm
    redirect_authenticated_user = True


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("core:home")


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"user_obj": request.user})


@login_required
def address_list_view(request):
    addresses = request.user.addresses.all()
    return render(request, "accounts/addresses.html", {"addresses": addresses})


@login_required
def address_create_view(request):
    form = AddressForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        address = form.save(commit=False)
        address.user = request.user
        address.save()
        messages.success(request, "Address saved.")
        return redirect("accounts:address-list")
    return render(request, "accounts/address_form.html", {"form": form})
