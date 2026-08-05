from django.contrib import admin
from .models import Plan, Subscription, TokenWallet, TokenTransaction, Order, PortfolioSlotPurchase


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "price_monthly", "price_yearly", "max_portfolios", "is_active")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "status", "billing_cycle", "current_period_end")
    list_filter = ("status", "billing_cycle")


@admin.register(TokenWallet)
class TokenWalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance", "lifetime_purchased", "lifetime_consumed")


@admin.register(TokenTransaction)
class TokenTransactionAdmin(admin.ModelAdmin):
    list_display = ("wallet", "type", "amount", "balance_after", "created_at")
    list_filter = ("type",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "order_type", "amount", "status", "created_at")
    list_filter = ("order_type", "status")


@admin.register(PortfolioSlotPurchase)
class PortfolioSlotPurchaseAdmin(admin.ModelAdmin):
    list_display = ("user", "quantity", "order", "created_at")
