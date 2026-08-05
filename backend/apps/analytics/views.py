"""Analytics views — public beacon, stats endpoint."""
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count
from django.db.models.functions import TruncDate

from apps.portfolios.models import Portfolio
from .models import PageViewEvent, UsageMonthlyRollup


class PublicCollectView(APIView):
    """Lightweight analytics beacon endpoint — called by the renderer."""
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        portfolio_id = request.data.get("portfolio_id")
        path = request.data.get("path", "/")
        referrer = request.data.get("referrer", "")

        if not portfolio_id:
            return Response({"error": "portfolio_id required"}, status=400)

        try:
            PageViewEvent.objects.create(
                portfolio_id=portfolio_id,
                path=path,
                referrer=referrer,
            )
        except Exception:
            pass  # Never fail the beacon

        return Response({"ok": True}, status=status.HTTP_202_ACCEPTED)


class PortfolioAnalyticsView(APIView):
    """Get analytics stats for a portfolio (owner-only)."""

    def get(self, request, pk):
        try:
            portfolio = Portfolio.objects.get(pk=pk, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Not found"}, status=404)

        # Recent daily views (last 30 days)
        from django.utils import timezone
        from datetime import timedelta

        thirty_days_ago = timezone.now() - timedelta(days=30)
        daily_views = (
            PageViewEvent.objects.filter(
                portfolio=portfolio,
                created_at__gte=thirty_days_ago,
            )
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"))
            .order_by("date")
        )

        # Monthly rollups
        rollups = UsageMonthlyRollup.objects.filter(portfolio=portfolio).order_by("-year_month")[:12]

        # Total views
        total_views = PageViewEvent.objects.filter(portfolio=portfolio).count()

        return Response({
            "total_views": total_views,
            "daily_views": list(daily_views),
            "monthly_rollups": [
                {"year_month": r.year_month, "page_views": r.page_views, "unique_visitors": r.unique_visitors}
                for r in rollups
            ],
        })
