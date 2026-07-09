from django.conf import settings
from django.core.mail import send_mail


def send_otp_email(user, code, purpose):
    """Send OTP code to the user's email. Uses console backend in dev."""
    subject_map = {
        "registration": "Verify your ZOZOO account",
        "login": "Your ZOZOO login code",
        "password_reset": "Reset your ZOZOO password",
    }
    subject = subject_map.get(purpose, "Your ZOZOO verification code")
    message = (
        f"Hi {user.first_name or user.username},\n\n"
        f"Your ZOZOO verification code is: {code}\n"
        f"This code expires in 10 minutes.\n\n"
        f"If you didn't request this, you can safely ignore this email.\n\n"
        f"— Team ZOZOO"
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
