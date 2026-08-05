"""Analytics models — PageViewEvent, UsageMonthlyRollup."""
from django.db import models


class PageViewEvent(models.Model):
    """Raw page view event for a portfolio."""
    portfolio = models.ForeignKey(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="page_views"
    )
    path = models.CharField(max_length=500, default="/")
    referrer = models.URLField(blank=True)
    country = models.CharField(max_length=2, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "page_view_events"
        indexes = [
            models.Index(fields=["portfolio", "created_at"]),
        ]


class UsageMonthlyRollup(models.Model):
    """Monthly aggregated usage stats per portfolio."""
    portfolio = models.ForeignKey(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="usage_rollups"
    )
    year_month = models.CharField(max_length=7, help_text="e.g. 2026-08")
    page_views = models.PositiveIntegerField(default=0)
    unique_visitors = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "usage_monthly_rollups"
        unique_together = ("portfolio", "year_month")
