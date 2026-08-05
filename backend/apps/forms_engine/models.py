"""Form and FormSubmission models."""
import uuid
from django.db import models


class Form(models.Model):
    """User-defined or AI-generated form embedded in a portfolio."""

    class Purpose(models.TextChoices):
        CONTACT = "contact", "Contact"
        HIRE_ME = "hire_me", "Hire Me"
        NEWSLETTER = "newsletter", "Newsletter"
        CUSTOM = "custom", "Custom"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    portfolio = models.ForeignKey(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="forms"
    )
    name = models.CharField(max_length=100)
    purpose = models.CharField(max_length=12, choices=Purpose.choices, default=Purpose.CONTACT)
    fields_schema = models.JSONField(
        default=list,
        help_text='[{key, label, type, required, options?}]',
    )
    notify_email = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "forms"

    def __str__(self):
        return f"{self.name} ({self.portfolio.name})"


class FormSubmission(models.Model):
    """A submission to a portfolio form."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="submissions")
    portfolio = models.ForeignKey(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="form_submissions"
    )
    data = models.JSONField(help_text="{field_key: value}")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    is_spam = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "form_submissions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["form", "-created_at"]),
        ]
