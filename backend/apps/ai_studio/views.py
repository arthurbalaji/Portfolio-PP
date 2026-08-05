"""AI Studio views — trigger generation, poll job status."""
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.portfolios.models import Portfolio
from apps.billing.models import TokenWallet
from .models import AIGenerationJob
from .serializers import AIGenerationJobSerializer, AIGenerateRequestSerializer
from .tasks import run_ai_generation


class AIGenerateView(APIView):
    """Trigger AI portfolio content generation."""

    def post(self, request, pk):
        serializer = AIGenerateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            portfolio = Portfolio.objects.get(pk=pk, owner=request.user)
        except Portfolio.DoesNotExist:
            return Response({"error": "Portfolio not found."}, status=404)

        mode = serializer.validated_data["mode"]
        token_cost = settings.AI_TOKEN_COSTS.get(mode, 20)

        # Check token balance
        try:
            wallet = TokenWallet.objects.get(user=request.user)
        except TokenWallet.DoesNotExist:
            return Response({"error": "No token wallet found."}, status=400)

        if wallet.balance < token_cost:
            return Response(
                {
                    "error": "Insufficient tokens.",
                    "required": token_cost,
                    "balance": wallet.balance,
                    "buy_tokens_url": "/billing/tokens",
                },
                status=status.HTTP_402_PAYMENT_REQUIRED,
            )

        # Create job
        job = AIGenerationJob.objects.create(
            portfolio=portfolio,
            user=request.user,
            job_type=mode,
            input_preferences=serializer.validated_data["preferences"],
        )

        # Mark portfolio as generating
        portfolio.status = Portfolio.Status.GENERATING
        portfolio.save(update_fields=["status"])

        # Dispatch to Celery
        run_ai_generation.delay(str(job.id))

        return Response({
            "success": True,
            "job": AIGenerationJobSerializer(job).data,
            "token_cost": token_cost,
        }, status=status.HTTP_202_ACCEPTED)


class AIJobStatusView(APIView):
    """Poll AI generation job status."""

    def get(self, request, job_id):
        try:
            job = AIGenerationJob.objects.get(pk=job_id, user=request.user)
        except AIGenerationJob.DoesNotExist:
            return Response({"error": "Job not found."}, status=404)

        return Response(AIGenerationJobSerializer(job).data)
