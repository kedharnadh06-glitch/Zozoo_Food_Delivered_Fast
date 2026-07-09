from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from .gateways import create_razorpay_order, create_stripe_payment_intent, verify_razorpay_signature
from .models import Payment
from .serializers import InitiatePaymentSerializer, PaymentSerializer, VerifyRazorpaySerializer


class InitiatePaymentView(APIView):
    """POST /api/v1/payments/initiate/ — create a Payment record + gateway session/intent."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = get_object_or_404(Order, pk=serializer.validated_data["order_id"], user=request.user)
        gateway = serializer.validated_data["gateway"]

        payment, _ = Payment.objects.update_or_create(
            order=order,
            defaults={"user": request.user, "gateway": gateway, "amount": order.total, "status": Payment.Status.PENDING},
        )

        response_data = {"payment": PaymentSerializer(payment).data}

        if gateway == Payment.Gateway.STRIPE:
            intent = create_stripe_payment_intent(order.total, metadata={"order_number": order.order_number})
            response_data["client_secret"] = intent.client_secret
        elif gateway == Payment.Gateway.RAZORPAY:
            rp_order = create_razorpay_order(order.total, receipt=order.order_number)
            payment.gateway_order_id = rp_order["id"]
            payment.save(update_fields=["gateway_order_id"])
            response_data["razorpay_order_id"] = rp_order["id"]
            response_data["razorpay_key"] = settings.RAZORPAY_KEY_ID

        return Response(response_data, status=status.HTTP_201_CREATED)


class VerifyRazorpayPaymentView(APIView):
    """POST /api/v1/payments/razorpay/verify/ — verify signature after client-side checkout."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = VerifyRazorpaySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        payment = get_object_or_404(Payment, gateway_order_id=data["razorpay_order_id"], user=request.user)
        is_valid = verify_razorpay_signature({
            "razorpay_order_id": data["razorpay_order_id"],
            "razorpay_payment_id": data["razorpay_payment_id"],
            "razorpay_signature": data["razorpay_signature"],
        })
        if not is_valid:
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status"])
            return Response({"detail": "Signature verification failed."}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = Payment.Status.SUCCESS
        payment.gateway_payment_id = data["razorpay_payment_id"]
        payment.gateway_signature = data["razorpay_signature"]
        payment.save()

        payment.order.is_paid = True
        payment.order.save(update_fields=["is_paid"])

        return Response(PaymentSerializer(payment).data)
