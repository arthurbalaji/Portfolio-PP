"""Billing models — Plans, Subscriptions, TokenWallet, Orders, Razorpay."""
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


class Plan(models.Model):
    """Subscription plan definition."""

    class PlanCode(models.TextChoices):
        STARTER = "STARTER", "Starter"
        GROWTH = "GROWTH", "Growth"
        PRO = "PRO", "Pro"

    code = models.CharField(max_length=10, choices=PlanCode.choices, unique=True)
    name = models.CharField(max_length=50)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, help_text="INR")
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, help_text="INR")
    max_portfolios = models.PositiveIntegerField()
    included_tokens_monthly = models.PositiveIntegerField()
    monthly_traffic_limit = models.PositiveIntegerField(help_text="Page views per month")
    allows_custom_domain = models.BooleanField(default=False)
    allows_form_export = models.BooleanField(default=False)
    priority_support = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "plans"

    def __str__(self):
        return f"{self.name} (₹{self.price_monthly}/mo)"


class Subscription(models.Model):
    """User's active subscription to a Plan."""

    class Status(models.TextChoices):
        TRIALING = "trialing", "Trialing"
        ACTIVE = "active", "Active"
        PAST_DUE = "past_due", "Past Due"
        CANCELED = "canceled", "Canceled"

    class BillingCycle(models.TextChoices):
        MONTHLY = "monthly", "Monthly"
        YEARLY = "yearly", "Yearly"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription"
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    billing_cycle = models.CharField(
        max_length=10, choices=BillingCycle.choices, default=BillingCycle.MONTHLY
    )
    current_period_start = models.DateTimeField(default=timezone.now)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    gateway_customer_id = models.CharField(max_length=100, blank=True)
    gateway_subscription_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "subscriptions"

    def __str__(self):
        return f"{self.user.email} — {self.plan.code} ({self.status})"

    @property
    def is_active_or_trialing(self):
        return self.status in (self.Status.ACTIVE, self.Status.TRIALING)


class RazorpaySubscription(models.Model):
    """Razorpay-specific subscription tracking."""

    class RzpStatus(models.TextChoices):
        CREATED = "created", "Created"
        AUTHENTICATED = "authenticated", "Authenticated"
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        HALTED = "halted", "Halted"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    subscription = models.OneToOneField(
        Subscription, on_delete=models.CASCADE, related_name="razorpay"
    )
    razorpay_subscription_id = models.CharField(max_length=100, unique=True)
    razorpay_plan_id = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20, choices=RzpStatus.choices, default=RzpStatus.CREATED
    )
    short_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "razorpay_subscriptions"


class TokenWallet(models.Model):
    """AI token balance for a user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="token_wallet"
    )
    balance = models.IntegerField(default=0)
    lifetime_purchased = models.PositiveIntegerField(default=0)
    lifetime_consumed = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "token_wallets"

    def __str__(self):
        return f"{self.user.email} — {self.balance} tokens"

    def deduct(self, amount, reference_type="ai_job", reference_id=None):
        """Deduct tokens and log the transaction. Returns False if insufficient."""
        if self.balance < amount:
            return False
        self.balance -= amount
        self.lifetime_consumed += amount
        self.save(update_fields=["balance", "lifetime_consumed", "updated_at"])
        TokenTransaction.objects.create(
            wallet=self,
            type=TokenTransaction.Type.CONSUME,
            amount=-amount,
            balance_after=self.balance,
            reference_type=reference_type,
            reference_id=reference_id,
        )
        return True

    def credit(self, amount, tx_type="purchase", reference_type="order", reference_id=None):
        """Credit tokens and log the transaction."""
        self.balance += amount
        if tx_type == "purchase":
            self.lifetime_purchased += amount
        self.save(update_fields=["balance", "lifetime_purchased", "updated_at"])
        TokenTransaction.objects.create(
            wallet=self,
            type=tx_type,
            amount=amount,
            balance_after=self.balance,
            reference_type=reference_type,
            reference_id=reference_id,
        )


class TokenTransaction(models.Model):
    """Audit log for token balance changes."""

    class Type(models.TextChoices):
        MONTHLY_GRANT = "monthly_grant", "Monthly Grant"
        PURCHASE = "purchase", "Purchase"
        CONSUME = "consume", "Consume"
        REFUND = "refund", "Refund"
        BONUS = "bonus", "Bonus"

    class RefType(models.TextChoices):
        AI_JOB = "ai_job", "AI Job"
        ORDER = "order", "Order"
        ADMIN = "admin", "Admin"

    wallet = models.ForeignKey(TokenWallet, on_delete=models.CASCADE, related_name="transactions")
    type = models.CharField(max_length=15, choices=Type.choices)
    amount = models.IntegerField(help_text="Positive for credit, negative for debit")
    balance_after = models.IntegerField()
    reference_type = models.CharField(max_length=10, choices=RefType.choices, default=RefType.ORDER)
    reference_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "token_transactions"
        ordering = ["-created_at"]


class Order(models.Model):
    """One-time purchase order (tokens, extra portfolio slots)."""

    class OrderType(models.TextChoices):
        PLAN_SUBSCRIPTION = "plan_subscription", "Plan Subscription"
        TOKEN_TOPUP = "token_topup", "Token Top-up"
        EXTRA_SLOTS = "extra_slots", "Extra Slots"

    class Status(models.TextChoices):
        CREATED = "created", "Created"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    order_type = models.CharField(max_length=20, choices=OrderType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="INR")
    razorpay_order_id = models.CharField(max_length=100, blank=True, db_index=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, db_index=True)
    razorpay_signature = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CREATED)
    metadata = models.JSONField(default=dict, blank=True, help_text='e.g. {"tokens": 500} or {"slots": 2}')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "orders"
        ordering = ["-created_at"]


class PortfolioSlotPurchase(models.Model):
    """Record of extra portfolio slot purchases."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="slot_purchases"
    )
    quantity = models.PositiveIntegerField()
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="slot_purchases")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "portfolio_slot_purchases"
