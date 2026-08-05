"""Signals for accounts app — auto-create billing entities on user signup."""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_billing(sender, instance, created, **kwargs):
    """On signup: create TokenWallet and auto-assign STARTER plan."""
    if created:
        from apps.billing.models import TokenWallet, Subscription, Plan

        # Create token wallet
        TokenWallet.objects.create(user=instance, balance=0)

        # Auto-assign starter plan if it exists
        try:
            starter_plan = Plan.objects.get(code="STARTER", is_active=True)
            Subscription.objects.create(
                user=instance,
                plan=starter_plan,
                status="active",
                billing_cycle="monthly",
            )
        except Plan.DoesNotExist:
            pass  # Plan not seeded yet, that's OK for dev
