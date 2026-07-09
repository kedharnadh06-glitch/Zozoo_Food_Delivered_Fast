# The restaurant panel is currently server-rendered only (templates + views.py).
# Restaurant owners can also manage their data through the general REST API
# (apps.restaurants / apps.menu / apps.orders) since those endpoints already
# enforce owner-based permissions. This file is reserved for future
# panel-specific API endpoints (e.g. bulk CSV menu import).
urlpatterns = []
