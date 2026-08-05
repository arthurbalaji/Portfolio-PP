"""Domain model — subdomain and custom domain management."""
import uuid
from django.db import models


class Domain(models.Model):
    """Maps a portfolio to a subdomain (and optionally a custom domain)."""

    class CustomDomainStatus(models.TextChoices):
        NONE = "none", "None"
        PENDING_DNS = "pending_dns", "Pending DNS Verification"
        VERIFIED = "verified", "Verified"
        SSL_ISSUED = "ssl_issued", "SSL Issued"
        FAILED = "failed", "Failed"

    portfolio = models.OneToOneField(
        "portfolios.Portfolio", on_delete=models.CASCADE, related_name="domain"
    )
    subdomain = models.CharField(
        max_length=30, unique=True, db_index=True,
        help_text="e.g. 'riya-dev' → riya-dev.proudlypresents.in",
    )
    custom_domain = models.CharField(
        max_length=253, unique=True, null=True, blank=True, db_index=True,
        help_text="e.g. 'riya.dev'",
    )
    custom_domain_status = models.CharField(
        max_length=15, choices=CustomDomainStatus.choices, default=CustomDomainStatus.NONE,
    )
    dns_verification_token = models.CharField(max_length=64, blank=True, null=True)
    ssl_cert_ref = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "domains"

    def __str__(self):
        return f"{self.subdomain}.proudlypresents.in"
