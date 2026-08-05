"""AI Generation Job model."""
import uuid
from django.conf import settings
from django.db import models


class AIGenerationJob(models.Model):
    """Tracks an AI portfolio generation job."""

    class JobType(models.TextChoices):
        CREATE = "create", "Create"
        UPDATE_SECTION = "update_section", "Update Section"
        REGENERATE_THEME = "regenerate_theme", "Regenerate Theme"
        FULL_REGENERATE = "full_regenerate", "Full Regenerate"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    portfolio = models.ForeignKey(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="ai_jobs"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ai_jobs"
    )
    job_type = models.CharField(max_length=20, choices=JobType.choices)
    input_preferences = models.JSONField(default=dict)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    model_used = models.CharField(max_length=50, blank=True, default="gemini-2.5-pro")
    tokens_charged = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_generation_jobs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"AI Job {self.id} ({self.job_type}) — {self.status}"
