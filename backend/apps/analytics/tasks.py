"""Celery task for nightly analytics rollup."""
import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def nightly_rollup():
    """Roll up daily page views into monthly aggregates."""
    from .models import PageViewEvent, UsageMonthlyRollup
    from django.db.models import Count

    now = timezone.now()
    year_month = now.strftime("%Y-%m")

    # Get all portfolios with page views this month
    from apps.portfolios.models import Portfolio
    portfolios_with_views = (
        PageViewEvent.objects.filter(
            created_at__year=now.year,
            created_at__month=now.month,
        )
        .values("portfolio_id")
        .annotate(total=Count("id"))
    )

    for entry in portfolios_with_views:
        rollup, created = UsageMonthlyRollup.objects.get_or_create(
            portfolio_id=entry["portfolio_id"],
            year_month=year_month,
            defaults={"page_views": entry["total"]},
        )
        if not created:
            rollup.page_views = entry["total"]
            rollup.save(update_fields=["page_views"])

    logger.info(f"Nightly rollup completed for {year_month}")
