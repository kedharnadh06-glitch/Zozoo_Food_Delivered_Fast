from django.conf import settings


def site_settings(request):
    context = {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "SITE_COPYRIGHT": settings.SITE_COPYRIGHT,
        "SITE_DEVELOPER": settings.SITE_DEVELOPER,
        "SITE_GITHUB": settings.SITE_GITHUB,
        "GOOGLE_MAPS_API_KEY": settings.GOOGLE_MAPS_API_KEY,
    }
    if request.user.is_authenticated:
        context["unread_notifications_count"] = request.user.notifications.filter(is_read=False).count()
    else:
        context["unread_notifications_count"] = 0
    return context
