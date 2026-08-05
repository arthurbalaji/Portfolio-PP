"""Celery tasks for AI generation."""
import logging
from celery import shared_task
from django.utils import timezone
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task
def run_ai_generation(job_id):
    """Execute an AI portfolio generation job."""
    from .models import AIGenerationJob
    from .gemini_client import generate_portfolio_content
    from apps.portfolios.models import Portfolio, PortfolioVersion
    from apps.billing.models import TokenWallet

    try:
        job = AIGenerationJob.objects.select_related("portfolio", "portfolio__template", "user").get(pk=job_id)
    except AIGenerationJob.DoesNotExist:
        logger.error(f"AI Job {job_id} not found")
        return

    # Mark as running
    job.status = AIGenerationJob.Status.RUNNING
    job.started_at = timezone.now()
    job.save(update_fields=["status", "started_at"])

    portfolio = job.portfolio
    template = portfolio.template
    token_cost = settings.AI_TOKEN_COSTS.get(job.job_type, 20)

    try:
        # Generate content
        content, error = generate_portfolio_content(
            preferences=job.input_preferences,
            template=template,
            current_content=portfolio.content if job.job_type != "create" else None,
        )

        if error:
            raise Exception(error)

        if not content:
            raise Exception("Empty content returned from AI")

        # Save version
        last_version = portfolio.versions.order_by("-version_number").first()
        next_num = (last_version.version_number + 1) if last_version else 1

        PortfolioVersion.objects.create(
            portfolio=portfolio,
            version_number=next_num,
            content_snapshot=content,
            created_by="ai",
        )

        # Update portfolio
        portfolio.content = content
        if portfolio.status == Portfolio.Status.GENERATING:
            portfolio.status = Portfolio.Status.DRAFT
        portfolio.save(update_fields=["content", "status", "updated_at"])

        # Deduct tokens
        wallet = TokenWallet.objects.get(user=job.user)
        wallet.deduct(token_cost, reference_type="ai_job", reference_id=job.id)

        # Mark job succeeded
        job.status = AIGenerationJob.Status.SUCCEEDED
        job.tokens_charged = token_cost
        job.completed_at = timezone.now()
        job.save(update_fields=["status", "tokens_charged", "completed_at"])

        logger.info(f"AI Job {job_id} succeeded — charged {token_cost} tokens")

    except Exception as e:
        logger.exception(f"AI Job {job_id} failed: {e}")
        job.status = AIGenerationJob.Status.FAILED
        job.error_message = str(e)
        job.completed_at = timezone.now()
        job.save(update_fields=["status", "error_message", "completed_at"])

        # Restore portfolio status
        if portfolio.status == Portfolio.Status.GENERATING:
            portfolio.status = Portfolio.Status.DRAFT
            portfolio.save(update_fields=["status"])
