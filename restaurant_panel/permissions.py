from django.contrib.auth.decorators import user_passes_test


def restaurant_owner_required(view_func):
    """Decorator restricting a view to users with role='restaurant'."""
    return user_passes_test(
        lambda u: u.is_authenticated and u.role == "restaurant",
        login_url="accounts:login",
    )(view_func)
