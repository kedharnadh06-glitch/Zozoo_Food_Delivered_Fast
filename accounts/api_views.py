from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Address, OTP
from .serializers import (
    AddressSerializer,
    OTPRequestSerializer,
    OTPVerifySerializer,
    RegisterSerializer,
    UserSerializer,
    ZozooTokenObtainPairSerializer,
)
from .utils import send_otp_email

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """POST /api/v1/auth/register/ — create a new customer/restaurant/rider account."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth"


class ZozooTokenObtainPairView(TokenObtainPairView):
    """POST /api/v1/auth/login/ — obtain JWT access + refresh tokens."""

    serializer_class = ZozooTokenObtainPairSerializer
    throttle_scope = "auth"


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/v1/auth/me/ — current authenticated user's profile."""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class AddressViewMixin:
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AddressListCreateView(AddressViewMixin, generics.ListCreateAPIView):
    pass


class AddressDetailView(AddressViewMixin, generics.RetrieveUpdateDestroyAPIView):
    pass


class RequestOTPView(APIView):
    """POST /api/v1/auth/otp/request/ — issue a fresh OTP and email it."""

    permission_classes = [permissions.IsAuthenticated]
    throttle_scope = "otp"

    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        otp = OTP.objects.create(user=request.user, purpose=serializer.validated_data["purpose"])
        send_otp_email(request.user, otp.code, otp.purpose)
        return Response({"detail": "OTP sent successfully."}, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    """POST /api/v1/auth/otp/verify/ — verify a previously issued OTP."""

    permission_classes = [permissions.IsAuthenticated]
    throttle_scope = "otp"

    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data["code"]
        purpose = serializer.validated_data["purpose"]

        otp = (
            OTP.objects.filter(user=request.user, code=code, purpose=purpose, is_used=False)
            .order_by("-created_at")
            .first()
        )
        if not otp or otp.is_expired:
            return Response({"detail": "Invalid or expired OTP."}, status=status.HTTP_400_BAD_REQUEST)

        otp.is_used = True
        otp.save(update_fields=["is_used"])

        if purpose == OTP.Purpose.REGISTRATION:
            request.user.email_verified = True
            request.user.save(update_fields=["email_verified"])

        return Response({"detail": "OTP verified successfully."}, status=status.HTTP_200_OK)
