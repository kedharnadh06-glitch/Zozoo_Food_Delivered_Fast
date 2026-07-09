from django.contrib.admin.views.decorators import staff_member_required

# Reuse Django's built-in staff check — anyone with is_staff=True (set via
# the Django admin) can access the ZOZOO analytics dashboard.
zozoo_admin_required = staff_member_required
