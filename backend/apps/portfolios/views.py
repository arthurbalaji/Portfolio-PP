"""Portfolio views — CRUD, publish/unpublish, versioning, rollback."""
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsOwner
from .models import Portfolio, PortfolioVersion, Template
from .serializers import (
    PortfolioSerializer,
    PortfolioCreateSerializer,
    PortfolioUpdateSerializer,
    PortfolioVersionSerializer,
    TemplateSerializer,
)


class TemplateListView(generics.ListAPIView):
    """List available portfolio templates."""
    serializer_class = TemplateSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Template.objects.filter(is_active=True)
    pagination_class = None


class PortfolioListCreateView(generics.ListCreateAPIView):
    """List user's portfolios or create a new one."""

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PortfolioCreateSerializer
        return PortfolioSerializer

    def get_queryset(self):
        return Portfolio.objects.filter(owner=self.request.user).select_related("template")


class PortfolioDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete a portfolio."""
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return PortfolioUpdateSerializer
        return PortfolioSerializer

    def get_queryset(self):
        return Portfolio.objects.filter(owner=self.request.user)

    def perform_update(self, serializer):
        portfolio = serializer.save()
        # Auto-save version on content update
        if "content" in serializer.validated_data:
            last_version = portfolio.versions.order_by("-version_number").first()
            next_num = (last_version.version_number + 1) if last_version else 1
            PortfolioVersion.objects.create(
                portfolio=portfolio,
                version_number=next_num,
                content_snapshot=portfolio.content,
                created_by="user",
            )


class PortfolioPublishView(APIView):
    """Publish a portfolio — sets status to published."""

    def post(self, request, pk):
        try:
            portfolio = Portfolio.objects.get(pk=pk, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Not found"}, status=404)

        if not hasattr(portfolio, "domain"):
            return Response(
                {"error": "Claim a subdomain before publishing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        portfolio.status = Portfolio.Status.PUBLISHED
        portfolio.published_at = timezone.now()
        portfolio.save(update_fields=["status", "published_at", "updated_at"])

        return Response({"success": True, "message": "Portfolio published."})


class PortfolioUnpublishView(APIView):
    """Unpublish a portfolio — sets status to draft."""

    def post(self, request, pk):
        try:
            portfolio = Portfolio.objects.get(pk=pk, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Not found"}, status=404)

        portfolio.status = Portfolio.Status.DRAFT
        portfolio.published_at = None
        portfolio.save(update_fields=["status", "published_at", "updated_at"])

        return Response({"success": True, "message": "Portfolio unpublished."})


class PortfolioVersionListView(generics.ListAPIView):
    """List versions of a portfolio."""
    serializer_class = PortfolioVersionSerializer

    def get_queryset(self):
        return PortfolioVersion.objects.filter(
            portfolio_id=self.kwargs["pk"],
            portfolio__owner=self.request.user,
        )


class PortfolioRollbackView(APIView):
    """Rollback a portfolio to a previous version."""

    def post(self, request, pk, version_id):
        try:
            version = PortfolioVersion.objects.get(
                id=version_id,
                portfolio_id=pk,
                portfolio__owner=request.user,
            )
        except PortfolioVersion.DoesNotExist:
            return Response({"error": "Version not found"}, status=404)

        portfolio = version.portfolio
        portfolio.content = version.content_snapshot
        portfolio.save(update_fields=["content", "updated_at"])

        # Create a new version entry for the rollback
        last = portfolio.versions.order_by("-version_number").first()
        next_num = (last.version_number + 1) if last else 1
        PortfolioVersion.objects.create(
            portfolio=portfolio,
            version_number=next_num,
            content_snapshot=version.content_snapshot,
            created_by="user",
        )

        return Response({"success": True, "message": f"Rolled back to version {version.version_number}."})


class PublicPortfolioByHostView(APIView):
    """Public API: resolve a portfolio by Host header (used by the renderer)."""
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        host = request.query_params.get("host", "")

        # Strip port and trailing dots
        host = host.split(":")[0].rstrip(".")

        # Try subdomain match
        from apps.domains.models import Domain

        # Check if it's a subdomain of proudlypresents.in
        if host.endswith(".proudlypresents.in"):
            subdomain = host.replace(".proudlypresents.in", "")
            try:
                domain = Domain.objects.select_related("portfolio", "portfolio__template").get(
                    subdomain=subdomain
                )
                portfolio = domain.portfolio
            except Domain.DoesNotExist:
                return Response({"error": "Portfolio not found"}, status=404)
        else:
            # Custom domain lookup
            try:
                domain = Domain.objects.select_related("portfolio", "portfolio__template").get(
                    custom_domain=host, custom_domain_status="ssl_issued"
                )
                portfolio = domain.portfolio
            except Domain.DoesNotExist:
                return Response({"error": "Portfolio not found"}, status=404)

        if portfolio.status != Portfolio.Status.PUBLISHED:
            return Response({"error": "Portfolio not published"}, status=404)

        return Response({
            "id": str(portfolio.id),
            "name": portfolio.name,
            "content": portfolio.content,
            "theme_config": portfolio.theme_config,
            "seo": portfolio.seo,
            "template": TemplateSerializer(portfolio.template).data if portfolio.template else None,
            "subdomain": domain.subdomain,
            "custom_domain": domain.custom_domain,
        })
