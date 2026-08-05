"""Billing URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("plans/", views.PlanListView.as_view(), name="billing-plans"),
    path("subscription/", views.SubscriptionView.as_view(), name="billing-subscription"),
    path("subscription/cancel/", views.CancelSubscriptionView.as_view(), name="billing-cancel"),
    path("checkout/plan/", views.CheckoutPlanView.as_view(), name="billing-checkout-plan"),
    path("checkout/tokens/", views.CheckoutTokensView.as_view(), name="billing-checkout-tokens"),
    path("checkout/slots/", views.CheckoutSlotsView.as_view(), name="billing-checkout-slots"),
    path("verify/", views.PaymentVerifyView.as_view(), name="billing-verify"),
    path("wallet/", views.WalletView.as_view(), name="billing-wallet"),
    path("transactions/", views.TransactionListView.as_view(), name="billing-transactions"),
    path("invoices/", views.OrderListView.as_view(), name="billing-invoices"),
    path("webhooks/razorpay/", views.RazorpayWebhookView.as_view(), name="billing-webhook"),
]
