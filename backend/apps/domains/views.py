"""Domain views — subdomain check, claim, custom domain setup."""
import secrets

from django.conf import settings
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.portfolios.models import Portfolio
from .models import Domain
from .serializers import (
    SubdomainCheckSerializer,
    SubdomainClaimSerializer,
    CustomDomainSerializer,
    DomainSerializer,
)


class SubdomainCheckView(APIView):
    """Check if a subdomain is available."""

    def get(self, request):
        serializer = SubdomainCheckSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        subdomain = serializer.validated_data["subdomain"].lower()

        # Check reserved list
        if subdomain in settings.RESERVED_SUBDOMAINS:
            return Response({
                "available": False,
                "reason": "This subdomain is reserved.",
                "suggestions": self._suggest(subdomain),
            })

        # Check database
        exists = Domain.objects.filter(subdomain=subdomain).exists()
        if exists:
            return Response({
                "available": False,
                "reason": "This subdomain is already taken.",
                "suggestions": self._suggest(subdomain),
            })

        return Response({"available": True, "subdomain": subdomain})

    def _suggest(self, subdomain):
        """Generate alternative subdomain suggestions."""
        suffixes = ["-dev", "-portfolio", "-2", "-site", "-pro"]
        suggestions = []
        for suffix in suffixes:
            candidate = f"{subdomain}{suffix}"
            if len(candidate) <= 30 and not Domain.objects.filter(subdomain=candidate).exists():
                suggestions.append(candidate)
            if len(suggestions) >= 3:
                break
        return suggestions


class SubdomainClaimView(APIView):
    """Atomically claim a subdomain for a portfolio."""

    def post(self, request):
        serializer = SubdomainClaimSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        subdomain = serializer.validated_data["subdomain"].lower()
        portfolio_id = serializer.validated_data["portfolio_id"]

        # Verify ownership
        try:
            portfolio = Portfolio.objects.get(pk=portfolio_id, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Portfolio not found."}, status=404)

        # Check reserved
        if subdomain in settings.RESERVED_SUBDOMAINS:
            return Response({"error": "This subdomain is reserved."}, status=400)

        # Check if portfolio already has a domain
        if hasattr(portfolio, "domain"):
            return Response(
                {"error": "Portfolio already has a subdomain. Delete it first to claim a new one."},
                status=400,
            )

        try:
            domain = Domain.objects.create(
                portfolio=portfolio,
                subdomain=subdomain,
            )
        except IntegrityError:
            return Response({"error": "Subdomain already taken."}, status=409)

        return Response({
            "success": True,
            "domain": DomainSerializer(domain).data,
        }, status=status.HTTP_201_CREATED)


class CustomDomainSetupView(APIView):
    """Set up a custom domain for a portfolio (paid plans only)."""

    def post(self, request):
        serializer = CustomDomainSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        portfolio_id = serializer.validated_data["portfolio_id"]
        custom_domain = serializer.validated_data["custom_domain"].lower().strip()

        try:
            portfolio = Portfolio.objects.get(pk=portfolio_id, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Portfolio not found."}, status=404)

        # Check plan allows custom domain
        from apps.billing.models import Subscription
        try:
            sub = Subscription.objects.select_related("plan").get(user=request.user)
            if not sub.plan.allows_custom_domain:
                return Response(
                    {"error": "Custom domains require a Growth or Pro plan."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        except Subscription.DoesNotExist:
            return Response({"error": "No active subscription."}, status=403)

        # Generate verification token
        token = secrets.token_hex(16)

        try:
            domain = portfolio.domain
            domain.custom_domain = custom_domain
            domain.custom_domain_status = Domain.CustomDomainStatus.PENDING_DNS
            domain.dns_verification_token = token
            domain.save()
        except Domain.DoesNotExist:
            return Response({"error": "Claim a subdomain first."}, status=400)

        return Response({
            "success": True,
            "verification_token": token,
            "dns_records": [
                {
                    "type": "TXT",
                    "name": f"_proudpresents-verify.{custom_domain}",
                    "value": token,
                },
                {
                    "type": "CNAME",
                    "name": custom_domain,
                    "value": "cname.proudlypresents.in",
                },
            ],
        })


class CustomDomainStatusView(APIView):
    """Check custom domain verification status."""

    def get(self, request, pk):
        try:
            domain = Domain.objects.get(pk=pk, portfolio__owner=request.user)
        except Domain.DoesNotExist:
            return Response({"error": "Domain not found."}, status=404)

        return Response(DomainSerializer(domain).data)


class CustomDomainDeleteView(APIView):
    """Remove custom domain from a portfolio."""

    def delete(self, request, pk):
        try:
            domain = Domain.objects.get(pk=pk, portfolio__owner=request.user)
        except Domain.DoesNotExist:
            return Response({"error": "Domain not found."}, status=404)

        domain.custom_domain = None
        domain.custom_domain_status = Domain.CustomDomainStatus.NONE
        domain.dns_verification_token = None
        domain.ssl_cert_ref = None
        domain.save()

        return Response({"success": True, "message": "Custom domain removed."})
