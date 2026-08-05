"""Celery tasks for billing — monthly token grants, reconciliation."""
import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def grant_monthly_tokens():
    """Grant monthly included tokens to all active subscriptions whose period has ended."""
    from .models import Subscription, TokenWallet

    now = timezone.now()
    subs = Subscription.objects.filter(
        status__in=["active", "trialing"],
        current_period_end__lte=now,
    ).select_related("plan", "user")

    for sub in subs:
        try:
            wallet = TokenWallet.objects.get(user=sub.user)
            wallet.credit(
                sub.plan.included_tokens_monthly,
                tx_type="monthly_grant",
                reference_type="admin",
            )
            # Advance period
            sub.current_period_start = now
            if sub.billing_cycle == "monthly":
                from datetime import timedelta
                sub.current_period_end = now + timedelta(days=30)
            else:
                from datetime import timedelta
                sub.current_period_end = now + timedelta(days=365)
            sub.save(update_fields=["current_period_start", "current_period_end"])
            logger.info(f"Granted {sub.plan.included_tokens_monthly} tokens to {sub.user.email}")
        except TokenWallet.DoesNotExist:
            logger.error(f"No wallet for user {sub.user.email}")
