"""
Management command to populate ZOZOO with demo data for local development/demo.
Usage: python manage.py seed_demo_data
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.menu.models import Category, MenuItem
from apps.restaurants.models import Cuisine, Restaurant

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo restaurants, categories, and menu items."

    def handle(self, *args, **options):
        owner, _ = User.objects.get_or_create(
            username="demo_owner", defaults={"email": "owner@zozoo.dev", "role": "restaurant"}
        )
        owner.set_password("Zozoo@12345")
        owner.save()

        categories = {}
        for name in ["Pizza", "Burger", "Biryani", "Chinese", "South Indian", "North Indian", "Desserts", "Beverages"]:
            categories[name], _ = Category.objects.get_or_create(name=name, defaults={"slug": name.lower().replace(" ", "-")})

        cuisine_names = ["Italian", "American", "Indian", "Chinese", "Desserts"]
        cuisines = [Cuisine.objects.get_or_create(name=n)[0] for n in cuisine_names]

        restaurant, created = Restaurant.objects.get_or_create(
            owner=owner, name="Zozoo Kitchen",
            defaults={
                "description": "Multi-cuisine restaurant serving the best of everything.",
                "address": "123 Food Street", "city": "Vijayawada", "pincode": "520001",
                "avg_cost_for_two": 400, "is_approved": True, "is_featured": True,
            },
        )
        if created:
            restaurant.cuisines.set(cuisines)

        demo_items = [
            ("Margherita Pizza", "Pizza", 249, MenuItem.FoodType.VEG),
            ("Chicken Burger", "Burger", 199, MenuItem.FoodType.NON_VEG),
            ("Hyderabadi Biryani", "Biryani", 299, MenuItem.FoodType.NON_VEG),
            ("Veg Manchurian", "Chinese", 179, MenuItem.FoodType.VEG),
            ("Masala Dosa", "South Indian", 129, MenuItem.FoodType.VEG),
            ("Paneer Butter Masala", "North Indian", 219, MenuItem.FoodType.VEG),
            ("Gulab Jamun", "Desserts", 89, MenuItem.FoodType.VEG),
            ("Cold Coffee", "Beverages", 99, MenuItem.FoodType.VEG),
        ]
        for name, cat, price, food_type in demo_items:
            MenuItem.objects.get_or_create(
                restaurant=restaurant, name=name,
                defaults={"category": categories[cat], "price": price, "food_type": food_type, "is_bestseller": True},
            )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully. Owner login: demo_owner / Zozoo@12345"))
