from django import forms

from apps.menu.models import Category, MenuItem
from apps.restaurants.models import Restaurant, RestaurantHour


class RestaurantProfileForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = (
            "name", "description", "cuisines", "logo", "cover_image",
            "address", "city", "pincode", "avg_cost_for_two",
            "is_pure_veg", "is_open", "opening_time", "closing_time",
        )
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "cuisines": forms.SelectMultiple(attrs={"class": "form-select"}),
            "address": forms.TextInput(attrs={"class": "form-control"}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "pincode": forms.TextInput(attrs={"class": "form-control"}),
            "avg_cost_for_two": forms.NumberInput(attrs={"class": "form-control"}),
            "opening_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "closing_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
        }


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = (
            "category", "name", "description", "image", "price", "discount_price",
            "food_type", "is_available", "is_bestseller", "is_recommended",
            "stock_quantity", "prep_time_minutes", "calories",
        )
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "price": forms.NumberInput(attrs={"class": "form-control"}),
            "discount_price": forms.NumberInput(attrs={"class": "form-control"}),
            "food_type": forms.Select(attrs={"class": "form-select"}),
            "stock_quantity": forms.NumberInput(attrs={"class": "form-control"}),
            "prep_time_minutes": forms.NumberInput(attrs={"class": "form-control"}),
            "calories": forms.NumberInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.restaurant = restaurant
        self.fields["category"].queryset = Category.objects.filter(is_active=True)

    def save(self, commit=True):
        item = super().save(commit=False)
        if self.restaurant:
            item.restaurant = self.restaurant
        if commit:
            item.save()
        return item


class RestaurantHourForm(forms.ModelForm):
    class Meta:
        model = RestaurantHour
        fields = ("day", "open_time", "close_time", "is_closed")
        widgets = {
            "day": forms.Select(attrs={"class": "form-select"}),
            "open_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "close_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
        }
