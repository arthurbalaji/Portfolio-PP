"""Billing serializers."""
from rest_framework import serializers
from .models import Plan, Subscription, TokenWallet, TokenTransaction, Order


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            "id", "code", "name", "price_monthly", "price_yearly",
            "max_portfolios", "included_tokens_monthly", "monthly_traffic_limit",
            "allows_custom_domain", "allows_form_export", "priority_support",
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = [
            "id", "plan", "status", "billing_cycle",
            "current_period_start", "current_period_end",
            "cancel_at_period_end", "created_at",
        ]


class TokenWalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = TokenWallet
        fields = ["balance", "lifetime_purchased", "lifetime_consumed", "updated_at"]


class TokenTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TokenTransaction
        fields = ["id", "type", "amount", "balance_after", "reference_type", "reference_id", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            "id", "order_type", "amount", "razorpay_order_id",
            "status", "metadata", "created_at",
        ]


class CheckoutPlanSerializer(serializers.Serializer):
    plan_code = serializers.ChoiceField(choices=["GROWTH", "PRO"])
    billing_cycle = serializers.ChoiceField(choices=["monthly", "yearly"])


class CheckoutTokensSerializer(serializers.Serializer):
    TOKEN_BUNDLES = {100: 499, 500: 1999, 2000: 5999}

    bundle = serializers.ChoiceField(choices=[100, 500, 2000])

    def get_price(self):
        return self.TOKEN_BUNDLES[self.validated_data["bundle"]]


class CheckoutSlotsSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1, max_value=10)
    PRICE_PER_SLOT = 299  # INR


class PaymentVerifySerializer(serializers.Serializer):
    razorpay_payment_id = serializers.CharField()
    razorpay_order_id = serializers.CharField(required=False)
    razorpay_subscription_id = serializers.CharField(required=False)
    razorpay_signature = serializers.CharField()
