"""
Thin wrappers around Stripe / Razorpay SDKs.
Real API keys are read from settings (env vars) — never hardcoded.
Install `stripe` and `razorpay` packages (already in requirements.txt) to use these.
"""
from django.conf import settings


def create_stripe_payment_intent(amount_rupees, currency="inr", metadata=None):
    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    intent = stripe.PaymentIntent.create(
        amount=int(amount_rupees * 100),  # Stripe expects the smallest currency unit
        currency=currency,
        metadata=metadata or {},
        automatic_payment_methods={"enabled": True},
    )
    return intent


def create_razorpay_order(amount_rupees, receipt):
    import razorpay
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    return client.order.create({
        "amount": int(amount_rupees * 100),
        "currency": "INR",
        "receipt": receipt,
        "payment_capture": 1,
    })


def verify_razorpay_signature(params: dict) -> bool:
    import razorpay
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    try:
        client.utility.verify_payment_signature(params)
        return True
    except razorpay.errors.SignatureVerificationError:
        return False
