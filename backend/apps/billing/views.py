"""Billing views — plans, checkout, verification, wallet, webhooks."""
import hashlib
import hmac
import json
import logging

from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Plan, Subscription, TokenWallet, TokenTransaction, Order, PortfolioSlotPurchase
from .serializers import (
    PlanSerializer,
    SubscriptionSerializer,
    TokenWalletSerializer,
    TokenTransactionSerializer,
    OrderSerializer,
    CheckoutPlanSerializer,
    CheckoutTokensSerializer,
    CheckoutSlotsSerializer,
    PaymentVerifySerializer,
)

logger = logging.getLogger(__name__)


def get_razorpay_client():
    """Lazily initialize Razorpay client."""
    import razorpay
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


# ─── Plans ───
class PlanListView(generics.ListAPIView):
    """List all active subscription plans."""
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Plan.objects.filter(is_active=True).order_by("price_monthly")
    pagination_class = None


# ─── Subscription ───
class SubscriptionView(generics.RetrieveAPIView):
    """Get current user's subscription."""
    serializer_class = SubscriptionSerializer

    def get_object(self):
        return Subscription.objects.select_related("plan").get(user=self.request.user)


class CancelSubscriptionView(APIView):
    """Cancel subscription at period end."""

    def post(self, request):
        sub = Subscription.objects.get(user=request.user)
        sub.cancel_at_period_end = True
        sub.save(update_fields=["cancel_at_period_end"])
        return Response({"success": True, "message": "Subscription will cancel at period end."})


# ─── Checkout ───
class CheckoutPlanView(APIView):
    """Create a Razorpay subscription for a plan."""

    def post(self, request):
        serializer = CheckoutPlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        plan_code = serializer.validated_data["plan_code"]
        billing_cycle = serializer.validated_data["billing_cycle"]

        try:
            plan = Plan.objects.get(code=plan_code, is_active=True)
        except Plan.DoesNotExist:
            return Response({"error": "Plan not found."}, status=404)

        price = plan.price_monthly if billing_cycle == "monthly" else plan.price_yearly
        amount_paise = int(price * 100)

        client = get_razorpay_client()

        # Create or get Razorpay Plan
        rzp_plan_id = f"plan_{plan_code.lower()}_{billing_cycle}"
        try:
            rzp_plan = client.plan.create({
                "period": "monthly" if billing_cycle == "monthly" else "yearly",
                "interval": 1,
                "item": {
                    "name": f"{plan.name} ({billing_cycle.title()})",
                    "amount": amount_paise,
                    "currency": "INR",
                },
            })
            rzp_plan_id = rzp_plan["id"]
        except Exception as e:
            logger.warning(f"Razorpay plan creation error (may already exist): {e}")

        # Create Razorpay Subscription
        try:
            rzp_sub = client.subscription.create({
                "plan_id": rzp_plan_id,
                "total_count": 12 if billing_cycle == "monthly" else 1,
                "quantity": 1,
            })
        except Exception as e:
            return Response({"error": f"Payment gateway error: {e}"}, status=502)

        return Response({
            "success": True,
            "razorpay_subscription_id": rzp_sub["id"],
            "short_url": rzp_sub.get("short_url", ""),
            "key_id": settings.RAZORPAY_KEY_ID,
        })


class CheckoutTokensView(APIView):
    """Create a Razorpay order for a token bundle purchase."""

    def post(self, request):
        serializer = CheckoutTokensSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        bundle = serializer.validated_data["bundle"]
        price = serializer.get_price()

        client = get_razorpay_client()
        order = client.order.create({
            "amount": price * 100,  # paise
            "currency": "INR",
            "notes": {
                "type": "token_topup",
                "tokens": bundle,
                "user_id": str(request.user.id),
            },
        })

        # Save internal order
        internal_order = Order.objects.create(
            user=request.user,
            order_type=Order.OrderType.TOKEN_TOPUP,
            amount=price,
            razorpay_order_id=order["id"],
            metadata={"tokens": bundle},
        )

        return Response({
            "success": True,
            "razorpay_order_id": order["id"],
            "amount": price,
            "key_id": settings.RAZORPAY_KEY_ID,
            "order_id": str(internal_order.id),
        })


class CheckoutSlotsView(APIView):
    """Create a Razorpay order for extra portfolio slots."""

    def post(self, request):
        serializer = CheckoutSlotsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quantity = serializer.validated_data["quantity"]
        price = quantity * CheckoutSlotsSerializer.PRICE_PER_SLOT

        client = get_razorpay_client()
        order = client.order.create({
            "amount": price * 100,
            "currency": "INR",
            "notes": {
                "type": "extra_slots",
                "slots": quantity,
                "user_id": str(request.user.id),
            },
        })

        internal_order = Order.objects.create(
            user=request.user,
            order_type=Order.OrderType.EXTRA_SLOTS,
            amount=price,
            razorpay_order_id=order["id"],
            metadata={"slots": quantity},
        )

        return Response({
            "success": True,
            "razorpay_order_id": order["id"],
            "amount": price,
            "key_id": settings.RAZORPAY_KEY_ID,
            "order_id": str(internal_order.id),
        })


# ─── Payment Verification ───
class PaymentVerifyView(APIView):
    """Verify Razorpay payment signature server-side."""

    def post(self, request):
        serializer = PaymentVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        client = get_razorpay_client()

        # Verify signature
        try:
            if data.get("razorpay_order_id"):
                client.utility.verify_payment_signature({
                    "razorpay_order_id": data["razorpay_order_id"],
                    "razorpay_payment_id": data["razorpay_payment_id"],
                    "razorpay_signature": data["razorpay_signature"],
                })
                # Process order
                self._process_order(data["razorpay_order_id"], data["razorpay_payment_id"], data["razorpay_signature"])
            elif data.get("razorpay_subscription_id"):
                client.utility.verify_subscription_payment_signature({
                    "razorpay_subscription_id": data["razorpay_subscription_id"],
                    "razorpay_payment_id": data["razorpay_payment_id"],
                    "razorpay_signature": data["razorpay_signature"],
                })
        except Exception as e:
            return Response({"success": False, "error": "Payment verification failed."}, status=400)

        return Response({"success": True, "message": "Payment verified."})

    def _process_order(self, razorpay_order_id, payment_id, signature):
        """Process a verified order — credit tokens or slots."""
        try:
            order = Order.objects.get(razorpay_order_id=razorpay_order_id)
        except Order.DoesNotExist:
            return

        if order.status == Order.Status.PAID:
            return  # Idempotent

        order.razorpay_payment_id = payment_id
        order.razorpay_signature = signature
        order.status = Order.Status.PAID
        order.save()

        if order.order_type == Order.OrderType.TOKEN_TOPUP:
            tokens = order.metadata.get("tokens", 0)
            wallet = TokenWallet.objects.get(user=order.user)
            wallet.credit(tokens, tx_type="purchase", reference_type="order", reference_id=order.id)

        elif order.order_type == Order.OrderType.EXTRA_SLOTS:
            slots = order.metadata.get("slots", 0)
            order.user.extra_portfolio_slots += slots
            order.user.save(update_fields=["extra_portfolio_slots"])
            PortfolioSlotPurchase.objects.create(
                user=order.user, quantity=slots, order=order
            )


# ─── Wallet ───
class WalletView(generics.RetrieveAPIView):
    """Get current user's token wallet."""
    serializer_class = TokenWalletSerializer

    def get_object(self):
        return TokenWallet.objects.get(user=self.request.user)


class TransactionListView(generics.ListAPIView):
    """List token transactions for current user."""
    serializer_class = TokenTransactionSerializer

    def get_queryset(self):
        return TokenTransaction.objects.filter(wallet__user=self.request.user)


class OrderListView(generics.ListAPIView):
    """List orders for current user."""
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


# ─── Razorpay Webhooks ───
class RazorpayWebhookView(APIView):
    """Handle Razorpay webhook events. HMAC-verified."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        # Verify webhook signature
        signature = request.headers.get("X-Razorpay-Signature", "")
        body = request.body

        expected = hmac.new(
            settings.RAZORPAY_WEBHOOK_SECRET.encode(),
            body,
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(expected, signature):
            return Response({"error": "Invalid signature"}, status=400)

        payload = json.loads(body)
        event = payload.get("event", "")

        try:
            if event == "order.paid":
                self._handle_order_paid(payload)
            elif event == "subscription.activated":
                self._handle_subscription_activated(payload)
            elif event == "subscription.charged":
                self._handle_subscription_charged(payload)
            elif event in ("subscription.pending", "subscription.halted"):
                self._handle_subscription_issue(payload)
            elif event == "subscription.cancelled":
                self._handle_subscription_cancelled(payload)
        except Exception as e:
            logger.exception(f"Webhook processing error for {event}: {e}")

        return Response({"status": "ok"})

    def _handle_order_paid(self, payload):
        """Process one-time order payment."""
        payment = payload["payload"]["payment"]["entity"]
        order_id = payment.get("order_id")
        if not order_id:
            return

        try:
            order = Order.objects.get(razorpay_order_id=order_id)
        except Order.DoesNotExist:
            return

        if order.status == Order.Status.PAID:
            return

        order.razorpay_payment_id = payment["id"]
        order.status = Order.Status.PAID
        order.save()

        if order.order_type == Order.OrderType.TOKEN_TOPUP:
            tokens = order.metadata.get("tokens", 0)
            wallet = TokenWallet.objects.get(user=order.user)
            wallet.credit(tokens, tx_type="purchase", reference_type="order", reference_id=order.id)
        elif order.order_type == Order.OrderType.EXTRA_SLOTS:
            slots = order.metadata.get("slots", 0)
            order.user.extra_portfolio_slots += slots
            order.user.save(update_fields=["extra_portfolio_slots"])

    def _handle_subscription_activated(self, payload):
        """Subscription successfully activated."""
        logger.info("Subscription activated webhook received")

    def _handle_subscription_charged(self, payload):
        """Recurring subscription charge succeeded."""
        logger.info("Subscription charged webhook received")

    def _handle_subscription_issue(self, payload):
        """Subscription pending/halted — payment issue."""
        logger.warning("Subscription issue webhook received")

    def _handle_subscription_cancelled(self, payload):
        """Subscription cancelled."""
        logger.info("Subscription cancelled webhook received")
